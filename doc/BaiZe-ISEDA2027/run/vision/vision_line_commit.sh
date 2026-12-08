#!/bin/bash
# vision_line_commit.sh — worktree-isolated commit + push for the vision line on the SHARED .17 repo.
#
# WHY THIS EXISTS (RCA: run/vision/SHARED_REPO_GIT_PROTOCOL_RCA.md):
#   vision & posttrain share ONE working copy + ONE .git on .17.  vision's old loop did
#   `git add -A` + `git commit` + `git push origin main` directly in the shared tree.  Because
#   other lines (and vision's own manual worktree pushes) advance origin/main, that push was
#   rejected (non-fast-forward), so vision auto-commits piled up on the shared HEAD ("N ahead").
#   When posttrain then ran `git pull --rebase --autostash`, it replayed those diverged vision
#   commits onto an origin that ALREADY contained vision's worktree-pushed files -> conflicts on
#   MEMORY_VISION.md / daily-memories-vision; autostash also grabbed both lines' uncommitted
#   MEMORY edits -> pop conflicts; and concurrent `git` ops tripped `index.lock` contention.
#
# WHAT THIS HELPER DOES (keeps the shared tree READ-ONLY for git writes):
#   1. fetch origin/main
#   2. create a DETACHED worktree at origin/main (own index, does not touch shared HEAD/index/WT)
#   3. 🧭 2026-12-08 修：目录展开成文件清单；本地新建文件直接拷；双方都存在的文件用
#      「本地相对 BASE 的 diff + git apply -3」三方合并到 origin/main（旧版原样覆盖 ⇒ 远端改过的
#      同一文件被回滚）；合并冲突则跳过本轮、绝不覆盖远端
#   4. `git add` ONLY those paths (no `-A`; .gitignore still honored -> regenerable binaries skipped)
#   5. commit + `push HEAD:main` (fast-forward)
#   6. VERIFY the commit really landed on origin/main (merge-base --is-ancestor) -- never trust
#      the push exit code alone (a rejected non-ff push exits non-zero but stderr is easy to miss)
#   7. realign the shared HEAD to origin/main with `git reset --mixed` (keeps working tree,
#      resets index+HEAD) so posttrain's next `git pull --ff-only` succeeds with 0 conflict
#
# USAGE:
#   vision_line_commit.sh "commit message" [file1 file2 ...]
#     - files given: only those vision-territory paths are shipped (preferred, explicit).
#     - no files:    auto-detect changed+untracked paths intersected with the vision whitelist.
#
# RED LINES:
#   - never `git add -A` across the whole repo; never `reset --hard`; never `clean -xfd`
#   - never stage a path outside the vision whitelist
#   - never delete another line's stash
#   - refuse to `reset --mixed` while an index.lock is held by another process

set -uo pipefail

GIT_ROOT="$(git rev-parse --show-toplevel 2>/dev/null || echo /nas_data/app.e0031982/code/super_intelligence_2035)"
MSG="${1:-}"
if [ -z "$MSG" ]; then
  echo "usage: $0 \"commit message\" [file1 file2 ...]" >&2
  exit 2
fi
shift || true

VISION_WHITELIST=(
  doc/BaiZe-ISEDA2027/run/MEMORY_VISION.md
  doc/BaiZe-ISEDA2027/run/EXPERIMENTS_VISION.md
  doc/BaiZe-ISEDA2027/run/BAIZE_VISION_TASK.md
  doc/BaiZe-ISEDA2027/run/daily-memories-vision
  doc/BaiZe-ISEDA2027/run/vision
  doc/BaiZe-ISEDA2027/run/baize_vision_loop.sh
  doc/BaiZe-ISEDA2027/run/reports
  doc/BaiZe-ISEDA2027/run/GPU29_ALLOC.md
)

# Paths WITHIN the whitelist that belong to OTHER lines — vision must never stage these.
# 2026-11-26 fix: vision auto-commit was overwriting pretrain's L1 report
# (report_pretrain_llamacpp_scaling_zh.html) because run/reports is in the whitelist
# for vision's own reports. Exclude pretrain/harness/data/posttrain reports explicitly.
EXCLUDE_PATHS=(
  doc/BaiZe-ISEDA2027/run/reports/report_pretrain_llamacpp_scaling_zh.html
  doc/BaiZe-ISEDA2027/run/reports/report_pretrain_eval_4tier_zh.html
  doc/BaiZe-ISEDA2027/run/reports/report_harness_glm53_7way_swebench_tb_zh.html
  doc/BaiZe-ISEDA2027/run/reports/report_harness_tb21_7way_zh.html
  doc/BaiZe-ISEDA2027/run/reports/report_harness_cline_special_zh.html
  doc/BaiZe-ISEDA2027/run/reports/report_harness_cc_tb21_attribution_zh.html
  doc/BaiZe-ISEDA2027/run/reports/report_s1s2_split_data_v
  doc/BaiZe-ISEDA2027/run/reports/report_s1s2_blendswitch
  doc/BaiZe-ISEDA2027/run/reports/report_s2_data_overlap
  doc/BaiZe-ISEDA2027/run/reports/report_data_
  doc/BaiZe-ISEDA2027/run/reports/report_posttrain
  doc/BaiZe-ISEDA2027/run/reports/report_paper_improvement_zh.html
)

in_whitelist() {
  local p="$1" w
  for w in "${VISION_WHITELIST[@]}"; do
  case "$p" in
    "$w"|"$w"/*) 
      # Check exclusion list — other lines' reports inside run/reports/
      for ex in "${EXCLUDE_PATHS[@]}"; do
        case "$p" in
          "$ex"|"$ex"/*) return 1;;
        esac
      done
      return 0;;
  esac
  done
  return 1
}

cd "$GIT_ROOT" || { echo "cannot cd $GIT_ROOT" >&2; exit 1; }
git fetch origin main >/dev/null 2>&1 || { echo "fetch failed" >&2; exit 1; }

# Determine vision paths to ship.
PATHS=()
if [ "$#" -gt 0 ]; then
  for p in "$@"; do
  if in_whitelist "$p"; then PATHS+=("$p"); else echo "[vision_line_commit] SKIP non-vision: $p" >&2; fi
  done
else
  mapfile -t CHANGED < <(git diff --name-only HEAD; git ls-files --others --exclude-standard)
  for c in "${CHANGED[@]}"; do
  if in_whitelist "$c"; then PATHS+=("$c"); fi
  done
fi

# 🧭 2026-12-08 修：目录展开成文件清单（旧版 `cp -a 目录` 会用陈旧字节覆盖远端同目录下的其他文件）。
EXPANDED=()
for p in "${PATHS[@]}"; do
  if [ -d "$p" ]; then
  while IFS= read -r f; do EXPANDED+=("$f"); done < <(git ls-files -co --exclude-standard -- "$p")
  else
  EXPANDED+=("$p")
  fi
done
# 展开后再过一次白名单/排除（否则传目录 `run/reports` 会把 EXCLUDE_PATHS 里别线的报告一起卷进来）
PATHS=()
for p in "${EXPANDED[@]}"; do
  if in_whitelist "$p"; then PATHS+=("$p"); fi
done

if [ "${#PATHS[@]}" -eq 0 ]; then
  echo "[vision_line_commit] nothing to commit (vision territory clean vs HEAD)."
  # still realign in case shared HEAD drifted but WT has no vision diffs
  if [ -f "$GIT_ROOT/.git/index.lock" ]; then
  echo "[vision_line_commit] index.lock held -- skip realign (another git op in progress)." >&2
  else
  git reset --mixed origin/main >/dev/null 2>&1 || true
  fi
  exit 0
fi

WT="$(mktemp -d /tmp/gitpush_vision.XXXXXX)"
echo "[vision_line_commit] shipping ${#PATHS[@]} path(s) via worktree $WT"
git worktree add --detach "$WT" origin/main >/dev/null 2>&1 || { echo "worktree add failed" >&2; rm -rf "$WT"; exit 1; }
trap 'git worktree remove --force "$WT" 2>/dev/null || true; rm -rf "$WT"' EXIT

# 🧭 2026-12-08 修（事故：posttrain auto-commit 5006b723c9 用陈旧字节回滚用户令）：
#   旧版把共享工作树的白名单文件【原样拷进 origin/main 的 worktree】——远端只要在本轮改过同一文件，
#   就等于用旧内容整体覆盖远端（静默回滚别人的提交）。改为「先合并、再提交」：
#     · 远端不存在的文件（本地新建）→ 直接拷贝
#     · 双方都存在的文件           → 把「本地相对 BASE 的 diff」用 `git apply -3` 三方合并到 origin/main
#     · 合并冲突                   → 🚫 不覆盖、记日志、跳过本轮
BASE="$(git merge-base HEAD origin/main 2>/dev/null || true)"
[ -z "$BASE" ] && BASE="HEAD"
PATCH="$(mktemp /tmp/gitpatch_vision.XXXXXX.patch)"
NEWP=(); MODP=()
for p in "${PATHS[@]}"; do
  if git cat-file -e "$BASE:$p" 2>/dev/null; then MODP+=("$p"); else NEWP+=("$p"); fi
done
for p in "${NEWP[@]}"; do
  if [ -e "$p" ]; then
  mkdir -p "$WT/$(dirname "$p")"
  cp -a -- "$p" "$WT/$p"
  fi
done
if [ "${#MODP[@]}" -gt 0 ]; then
  git diff --binary "$BASE" -- "${MODP[@]}" > "$PATCH" 2>/dev/null || true
fi
if [ -s "$PATCH" ]; then
  if ! git -C "$WT" apply -3 --whitespace=nowarn "$PATCH" 2>/tmp/gitpatch_vision.err; then
  echo "[vision_line_commit] ⚠️ MERGE CONFLICT: 本地改动无法三方合并到 origin/main —— 不覆盖远端，跳过本轮。" >&2
  sed -e 's/^/    /' /tmp/gitpatch_vision.err | head -n 5 >&2
  rm -f "$PATCH"
  exit 1
  fi
fi
rm -f "$PATCH"

# Stage ONLY these vision paths (no -A). .gitignore is honored -> regenerable binaries skipped.
git -C "$WT" add -- "${PATHS[@]}" 2>/dev/null || true

if git -C "$WT" diff --cached --quiet 2>/dev/null; then
  echo "[vision_line_commit] nothing staged (content identical to origin)."
else
  git -C "$WT" commit -m "$MSG" >/dev/null 2>&1 || { echo "commit failed" >&2; exit 1; }
  NEWC="$(git -C "$WT" rev-parse HEAD)"
  pushed=0
  for attempt in 1 2 3 4 5; do
    git -C "$WT" fetch origin main >/dev/null 2>&1 || true
    # replay our commit onto the latest origin/main (detached HEAD rebase is fine)
    git -C "$WT" rebase origin/main >/dev/null 2>&1 || { git -C "$WT" rebase --abort 2>/dev/null || true; }
    NEWC="$(git -C "$WT" rev-parse HEAD)"
    if git -C "$WT" push origin HEAD:main 2>&1; then
      pushed=1; break
    fi
    echo "[vision_line_commit] push attempt $attempt rejected (origin advancing); retrying after re-fetch+rebase ..." >&2
    sleep 3
  done
  if [ "$pushed" = 1 ]; then
  echo "[vision_line_commit] pushed $NEWC"
  else
  echo "[vision_line_commit] push FAILED after retries (origin advancing too fast); aborting realign." >&2
  exit 1
  fi
  git fetch origin main >/dev/null 2>&1 || true
  if git merge-base --is-ancestor "$NEWC" origin/main 2>/dev/null; then
  echo "[vision_line_commit] VERIFIED on origin/main: $NEWC"
  else
  echo "[vision_line_commit] WARNING: $NEWC NOT on origin/main after push -- DO NOT realign." >&2
  exit 1
  fi
fi

# 把三方合并后的结果写回共享工作树（等价于 pull 的结果）：本地与 origin 一致，下轮 diff 为空，
# 别线在共享树里读到的是「远端 + 我的改动」，不会再被旧字节覆盖。
if [ -d "$WT" ]; then
  for p in "${PATHS[@]}"; do
  if [ -e "$WT/$p" ]; then
  mkdir -p "$(dirname "$p")"
  cp -a -- "$WT/$p" "$p"
  fi
  done
fi

# Realign shared HEAD to origin/main (mixed: keep working tree, reset index+HEAD).
if [ -f "$GIT_ROOT/.git/index.lock" ]; then
  echo "[vision_line_commit] index.lock held by another process -- skip realign (safe; will align next call)." >&2
else
  git reset --mixed origin/main >/dev/null 2>&1 || echo "[vision_line_commit] reset --mixed failed (non-fatal)" >&2
  echo "[vision_line_commit] shared HEAD realigned to origin/main: $(git rev-parse --short HEAD)"
fi
echo "[vision_line_commit] DONE"
