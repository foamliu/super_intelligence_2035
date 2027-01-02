#!/usr/bin/env bash
# DeepSWE image pre-pull: buildkit cannot pull public.ecr.aws directly, but the docker
# daemon has a proxy configured (see /etc/docker/daemon.json "proxies"), so pre-pull each
# unique task image via `docker pull` before pier runs the task (pier uses the prebuilt
# image without a build phase).
#
# 用法: bash launch_deepswe_prepull.sh [TASKS_ROOT] [MAX_PARALLEL]
#   默认 TASKS_ROOT=~/deep-swe/tasks，MAX_PARALLEL=4
set -uo pipefail

TASKS_ROOT="${1:-$HOME/deep-swe/tasks}"
MAX_PARALLEL="${2:-4}"
LOGFILE="/tmp/deepswe_prepull_$(date +%Y%m%d_%H%M%S).log"

if [ ! -d "$TASKS_ROOT" ]; then
  echo "ERROR: tasks root not found: $TASKS_ROOT" >&2
  exit 1
fi

echo "== DeepSWE image pre-pull == tasks_root=$TASKS_ROOT parallel=$MAX_PARALLEL log=$LOGFILE"

# 1) Collect unique images from TWO sources:
#    (a) task.toml `docker_image = "..."`  (docker-image-based environments)
#    (b) Dockerfile `FROM public.ecr.aws/...`  (Dockerfile-based environments;
#        buildkit cannot reach public.ecr.aws directly, so the base image must be
#        pre-pulled via `docker pull` which uses the daemon proxy).
mapfile -t IMAGES < <(
  {
    find "$TASKS_ROOT" -mindepth 2 -maxdepth 2 -name task.toml -print0 2>/dev/null \
      | xargs -0 grep -h '^docker_image = ' 2>/dev/null \
      | sed -E 's/^docker_image = "([^"]+)".*/\1/'
    find "$TASKS_ROOT" -name Dockerfile -print0 2>/dev/null \
      | xargs -0 grep -h '^FROM public.ecr.aws' 2>/dev/null \
      | awk '{print $2}'
  } | sort -u
)

TOTAL="${#IMAGES[@]}"
echo "== unique images: $TOTAL"

# 2) Filter out already-pulled images.
pull() {
  local img="$1"
  if docker image inspect "$img" >/dev/null 2>&1; then
    echo "[skip] already present: $img"
    return 0
  fi
  echo "[pull] $img"
  if timeout 1800 docker pull "$img" >>"$LOGFILE" 2>&1; then
    echo "[ok]   $img"
  else
    echo "[FAIL] $img (see $LOGFILE)"
    return 1
  fi
}
export -f pull
export LOGFILE

# 3) Pull in parallel, resumable (skip already-pulled).
FAILED=0
printf '%s\n' "${IMAGES[@]}" | xargs -P "$MAX_PARALLEL" -I {} bash -c 'pull "$@"' _ {} \
  || FAILED=$?

DONE=$(docker images --format '{{.Repository}}:{{.Tag}}' 2>/dev/null | grep -c 'public.ecr.aws/d3j8x8q7' || true)
echo "== done. pulled/total(public.ecr.aws/d3j8x8q7)=$DONE/$TOTAL failed=$FAILED log=$LOGFILE"
