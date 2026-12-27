#!/usr/bin/env python3
"""Per-harness SWE-bench driver — turn an SWE-bench instance into a model_patch.

Step 3 of the batch-5 plan (the "harness adaptation layer").  The official
`predictions.json` is only the *evaluated* object; it says nothing about how
the patch was produced.  Each agent harness has its own headless
(non-interactive) way to be asked "solve this issue in this repo".

This file is that adaptation layer: one driver per harness.  Each driver
  1. receives an instance (`problem_statement` + repo @ `base_commit`),
  2. runs the harness headlessly in the repo workdir with a unified model,
  3. returns the resulting `model_patch` (git diff), which the caller writes
     into a predictions.json for `r1_eval.py` (already delivered) to grade.

Unified buyline (frozen 2026-10-03, per batch-5):
    model  = deepseek-v4-flash
    gateway= http://agi-gateway.cxmt.com/v1   (HTTP 200 verified)

Honesty: only `cline` is *runnable today* (it is the installed, configured CL
that the loop itself launches — v4.1.21, already pointed at the gateway with
`deepseek-v4-flash` in act mode).  codex / opencode / claude-code /
deepseek-harness are all source-only on this host (not built); their drivers
are written to the correct invocation surface (path:line cited) but are marked
`available() == False` until a build step completes.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

# 2026-10-14: default changed from /cloud/v1 to /v1 per operator directive
# (glm-5.3-flash key only works on /v1; /cloud/v1 returns 403).
# Note: this variable is a fallback default — all drivers route through local
# gw_proxy or cline's own globalState.json, so it is not directly used in the
# active flow. Updated for correctness/future-proofing.
GATEWAY = os.environ.get("OPENAI_API_URL", "http://agi-gateway.cxmt.com/v1")
# 2026-11-07 audit: default changed kimi-k2.6-cloud → glm-5.3-flash.
# Launch scripts set HARNESS_MODEL=glm-5.3-flash; this default follows suit
# so a bare `python run_harness.py` no longer silently targets the old model.
UNIFIED_MODEL = os.environ.get("HARNESS_MODEL", "glm-5.3-flash")
OPENCODE_MODEL = f"gw/{UNIFIED_MODEL}"  # provider/model per ~/.config/opencode/opencode.json
# Dummy key handed to harnesses that route through the local gw_proxy (the proxy
# injects the real gateway key upstream).  See harness_work/gw_proxy.py.
DUMMY_KEY = "dummy-key-for-proxy"
# Configurable gw_proxy ports (2026-10-14: for glm53 parallel run on separate ports)
GW_PROXY_PORT = os.environ.get("GW_PROXY_PORT", "9090")
GW_DSH_PORT = os.environ.get("GW_DSH_PORT", "9091")
# Fix #1 (2026-11-04 per trace analysis): prefer the TypeScript source cline
# (`.bun/bin/cline` → @cline/cli/src/index.ts) over the compiled
# `cline-checkpoint-off` ELF binary (`.local/bin/cline`).  The compiled
# binary has a bug where it silently exits (rc=0, ~2s, 0 bytes stdout) on
# certain prompts — consistently reproduced 3/3 with django__django-12262's
# problem_statement.  The TypeScript version works correctly.  This was the
# root cause of 36/500 silent-exit failures in the cline predict run.
CLINE_BIN = shutil.which("cline") or "/home/app.e0031982/.bun/bin/cline"
if CLINE_BIN == "/home/app.e0031982/.local/bin/cline" and os.path.exists("/home/app.e0031982/.bun/bin/cline"):
    CLINE_BIN = "/home/app.e0031982/.bun/bin/cline"
CLINE_SECRETS = Path.home() / ".cline" / "data" / "secrets.json"


def resolve_cline_key() -> str:
    """Resolve the cline API key: `$OPENAI_API_KEY` first, else cline's own secrets.json.

    2026-10-04 ops: `.29`'s `~/.bashrc` exported a **revoked** key under
    `OPENAI_API_KEY`, which **shadowed** the valid one in
    `~/.cline/data/secrets.json` -> every cline call answered `Forbidden` while
    still exiting 0, so the loop span **silently for ~9h**.  That export has been
    commented out at the source (ops, RUN_ID 29); this fallback makes the driver
    read the **single source of truth** (secrets.json) instead of depending on
    whatever the launching shell happened to export.
    """
    k = (os.environ.get("OPENAI_API_KEY") or "").strip()
    if k:
        return k
    try:
        return str(json.loads(CLINE_SECRETS.read_text())["openAiApiKey"]).strip()
    except Exception:
        return ""


@dataclass
class DriverResult:
    harness: str = ""
    model_patch: str = ""
    stdout: str = ""
    stderr: str = ""
    returncode: int = 0
    timed_out: bool = False
    wall_s: float = 0.0


def _run(cmd: list[str], cwd: Path, timeout: int, env: dict | None = None) -> DriverResult:
    """Run a harness subprocess; capture stdout/stderr; return wall + code.

    If ``env`` maps a key to ``None``, that key is *removed* from the inherited
    environment (used to strip a poisoning ``PYTHONPATH`` — e.g. the deepseek
    SDK's stale ``pydantic_core`` at ``/tmp/dsh_sdk`` shadowing the hermes-venv,
    causing ``cannot import name 'ArgsKwargs'``; root-caused R548 2026-10-28).
    """
    import time
    t0 = time.time()
    e = dict(os.environ)
    # CPU guardrail (2026-11-03 R1409): limit OpenMP/BLAS/joblib threads to 8
    # to prevent sklearn HistGradientBoosting n_jobs失控 grabbing all 224 cores
    # (incident: pytest test_gradient_boosting.py hit 18557% CPU = 186 cores,
    #  load 233/224, threatening S1 training).  Only set if not already
    #  explicitly in env (don't override caller's deliberate settings).
    #
    # ⚠️ Fix #2 (2026-11-04 per trace analysis): SKIP thread limits for
    # bun/node-based harnesses (cline, opencode, codex, claude-code).
    # OMP_NUM_THREADS=8 causes the bun runtime to silently exit (rc=0, ~2s,
    # 0 bytes stdout) — root cause of 36/500 cline silent-exit failures.
    # These harnesses don't use OpenMP/BLAS, so thread limits are unnecessary.
    _is_node_harness = any(
        str(cmd[0]).endswith(x) for x in ("cline", "opencode", "codex", "claude")
    ) if cmd else False
    if not _is_node_harness:
        for _tk in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                    "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
                    "JOBLIB_CPU_COUNT"):
            if _tk not in e:
                e[_tk] = "8"
    if env:
        for k, v in env.items():
            if v is None:
                e.pop(k, None)
            else:
                e[k] = v
    try:
        p = subprocess.run(
            cmd, cwd=str(cwd), capture_output=True, text=True, timeout=timeout, env=e
        )
        return DriverResult(
            stdout=p.stdout, stderr=p.stderr, returncode=p.returncode,
            wall_s=time.time() - t0,
        )
    except subprocess.TimeoutExpired as ex:
        return DriverResult(
            stdout=ex.stdout or "", stderr=ex.stderr or "",
            returncode=-1, timed_out=True, wall_s=time.time() - t0,
        )


def git_patch(workdir: Path) -> str:
    """Capture edits as a patch (tracked diff + new untracked files).

    `git add -N .` stages intent-to-add for untracked files so they appear in
    `git diff` without committing — mirrors how SWE-bench model_patch is
    expected to include newly created files.
    """
    _run(["git", "add", "-N", "."], workdir, timeout=60)
    r = _run(["git", "--no-pager", "diff", "HEAD"], workdir, timeout=120)
    return r.stdout


# ---------------------------------------------------------------------------
# Harness drivers
# ---------------------------------------------------------------------------

class ClineDriver:
    """cline headless CLI.

    Invocation (verified `cline --help` 2026-10-03 + smoke run 2026-10-03):
        cline -c <cwd> -m <model> -k <key> --auto-approve true --json <prompt>
    Provider/base-url come from ~/.cline/data/globalState.json (already
    openai@http://agi-gateway.cxmt.com/v1).

    GOTCHA (corrected 2026-10-04 by ops — the 2026-10-03 note had it backwards):
    on `.29` the **shell environment** exported a REVOKED key via `OPENAI_API_KEY`
    (from `~/.bashrc`), which **SHADOWED** the valid key in
    `~/.cline/data/secrets.json` -> the gateway answered `Forbidden` on the first
    model call, **while cline still exited 0** (the loop therefore span silently
    for ~9h).  Empirically, on `.29` ONLY an explicit `-k <valid key>` works
    (env matrix: V0 原样 / V1 剥OPENAI_* / V2 剥proxy+OPENAI_* all `Forbidden`;
    V3 = V2 + `-k` -> OK).  Hence we ALWAYS pass `-k`, resolved at runtime via
    `resolve_cline_key()` (env first, else secrets.json) — it never appears here.
    """

    name = "cline"

    def __init__(self):
        self.api_key = resolve_cline_key()

    def available(self) -> bool:
        return Path(CLINE_BIN).exists() and bool(self.api_key)

    def run(self, instance: dict, workdir: Path, timeout: int = 3600) -> DriverResult:
        cmd = [
            CLINE_BIN, "-c", str(workdir),
            "-m", UNIFIED_MODEL,
            "-k", self.api_key,
            "--auto-approve", "true",
            "--compaction", "basic",
            "--thinking", "low",
            "--json",
            instance["problem_statement"],
        ]
        # Fix #1 (2026-11-04 per trace analysis): route through local gw_proxy
        # (127.0.0.1:9090) like opencode/codex, instead of directly hitting
        # agi-gateway.  gw_proxy injects the real gateway key and can add retry.
        # The env OPENAI_BASE_URL overrides globalState.json's openAiBaseUrl.
        r = _run(cmd, workdir, timeout, env={
            "OPENAI_API_KEY": DUMMY_KEY,
            "OPENAI_BASE_URL": f"http://127.0.0.1:{GW_PROXY_PORT}/v1",
        })
        r.harness = self.name
        r.model_patch = git_patch(workdir)  # R1744 fix: always extract patch; rc!=0 may still have real edits
        return r


class CodexDriver:
    """codex CLI (`codex exec`) — @openai/codex@0.172.0 (upgraded 2026-11-26).

    2026-11-26: Upgraded from 0.94.0 to 0.172.0 per user order 令 F.  The new
    version still supports `codex exec --cd <dir> --model <model> --sandbox
    workspace-write --skip-git-repo-check --json <prompt>`.  Provider routing
    through local gw_proxy (127.0.0.1:9090) unchanged.

    Historical note (2026-10-04): codex >=0.95 dropped `wire_api="chat"`
    (Responses API only), and the gateway only speaks /v1/chat/completions.
    The gw_proxy handles the translation.  `--sandbox workspace-write` lets the
    agent edit the repo without interactive approvals.
    """

    name = "codex"
    _CODEX_JS = Path.home() / ".npm-global" / "lib" / "node_modules" / "@openai" / "codex" / "bin" / "codex.js"
    _BUN = shutil.which("bun") or "/home/app.e0031982/.bun/bin/bun"

    def available(self) -> bool:
        # 2026-12-27 fix: codex 0.172.0 needs top-level-await / node:module (Node >=22).
        # The `codex` npm bin shebang is `#!/usr/bin/env node`, but this host's node is
        # v12.22.9 → silent exit (rc=0, wall~0.5s, 0 patch). Run the .js entry via bun
        # (mirrors PiDriver), which supports the required ESM syntax.
        return Path(self._BUN).exists() and self._CODEX_JS.exists()

    def run(self, instance: dict, workdir: Path, timeout: int = 3600) -> DriverResult:
        cmd = [
            self._BUN, str(self._CODEX_JS), "exec", "--cd", str(workdir),
            # 2026-12-27 fix: codex 0.172.0 reads provider base_url from
            # ~/.codex/config.toml (hardcoded 9090), NOT the OPENAI_BASE_URL env.
            # Override the gateway provider's base_url per-arm via -c so each arm
            # routes through its own gw_proxy port (per-arm usage log / 429 isolation).
            "-c", f"model_providers.deepseek-gateway.base_url=http://127.0.0.1:{GW_PROXY_PORT}/v1",
            "--model", UNIFIED_MODEL,
            "--sandbox", "workspace-write",
            "--skip-git-repo-check",
            "--json",
            instance["problem_statement"],
        ]
        # codex reads OPENAI_API_KEY for its provider; gw_proxy overrides the real
        # key upstream, so a dummy non-empty value here is sufficient.
        # OPENAI_BASE_URL redirects codex's API calls to the local gateway.
        r = _run(cmd, workdir, timeout, env={
            "OPENAI_API_KEY": DUMMY_KEY,
            "OPENAI_BASE_URL": f"http://127.0.0.1:{GW_PROXY_PORT}/v1",
        })
        r.harness = self.name
        r.model_patch = git_patch(workdir)  # R1744 fix: always extract patch; rc!=0 may still have real edits
        return r


class OpencodeDriver:
    """opencode — v1.19.6 (npm-installed binary, downgraded from v2.4.1 on
    2026-11-27 per operator directive; v2.4 has tools.edit() no-write bug).

    Headless via `opencode run --dir <workdir> --model <model> --auto <prompt>`.
    v1.19.6 REQUIRES `--dir` to set the project directory (unlike v2.x which
    uses process cwd).  Provider/model come from `~/.config/opencode/opencode.json`
    (`gw/doubao-seed-2.0-pro-cloud` -> @ai-sdk/openai-compatible @ gw_proxy).
    `--auto` approves the agent's tool calls non-interactively.
    """

    name = "opencode"

    def available(self) -> bool:
        return shutil.which("opencode") is not None

    def run(self, instance: dict, workdir: Path, timeout: int = 3600) -> DriverResult:
        # Strip GitHub URLs from problem statement — doubao-pro sees the URL
        # and wastes turns trying to fetch it via opencode's built-in web tool
        # instead of reading/editing local files.  (2026-11-28 fix)
        # Also add explicit instruction to EDIT existing files (not create new
        # ones in /tmp/) — the model tends to write fix scripts to /tmp/ which
        # are outside the git workdir and not captured as patches.
        import re
        ps = re.sub(r'https?://github\.com/\S+',
                    '[URL removed - use local files]',
                    instance["problem_statement"])
        ps = ("IMPORTANT INSTRUCTIONS FOR THE AGENT:\n"
              "1. Do NOT fetch any URLs. All code is already available as local files.\n"
              "2. You MUST edit the EXISTING source files in the current directory to apply your fix.\n"
              "3. Do NOT create new files in /tmp/ or any location outside the current directory.\n"
              "4. Use the write/edit tool to modify existing files directly.\n"
              "5. Your changes will be captured via git diff, so only edit files in this directory.\n\n"
              + ps)
        cmd = [
            "opencode", "run",
            "--dir", str(workdir),
            "--model", OPENCODE_MODEL,
            "--auto",
            ps,
        ]
        r = _run(cmd, workdir, timeout)
        r.harness = self.name
        r.model_patch = git_patch(workdir)  # R1744 fix: always extract patch; rc!=0 may still have real edits
        return r


class ClaudeCodeDriver:
    """claude-code — official npm package (@anthropic-ai/claude-code@2.1.332).

    Installed via ``npm install -g @anthropic-ai/claude-code@2.1.332``.
    Upgraded 2026-11-26 from source build (2.1.197 leaked source) to official
    npm release per user order 令 F.

    Non-interactive mode: ``claude -p <prompt> --model <model> --bare
    --dangerously-skip-permissions``.
    API base URL from ``ANTHROPIC_BASE_URL`` env, routed through local gw_proxy
    (port 9090) which injects the real gateway key.
    """

    name = "claude-code"
    _CLAUDE_BIN = shutil.which("claude") or str(Path.home() / ".npm-global" / "bin" / "claude")

    def available(self) -> bool:
        return Path(self._CLAUDE_BIN).exists()

    def run(self, instance: dict, workdir: Path, timeout: int = 3600) -> DriverResult:
        cmd = [
            self._CLAUDE_BIN, "-p", instance["problem_statement"],
            "--model", UNIFIED_MODEL,
            "--bare",
            "--dangerously-skip-permissions",
        ]
        env = {
            "ANTHROPIC_BASE_URL": f"http://127.0.0.1:{GW_PROXY_PORT}",  # local gw_proxy
            "ANTHROPIC_API_KEY": DUMMY_KEY,
            "ANTHROPIC_MODEL": UNIFIED_MODEL,
            "NO_PROXY": "127.0.0.1,localhost",
            "no_proxy": "127.0.0.1,localhost",
            # --- Telemetry shutdown (2026-10-05, operator directive) ---
            # CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC is the umbrella switch
            # (equiv to DISABLE_AUTOUPDATER+DISABLE_BUG_COMMAND+DISABLE_ERROR_REPORTING+DISABLE_TELEMETRY).
            # Individual vars kept as belt-and-suspenders.
            "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
            "DISABLE_TELEMETRY": "1",
            "DISABLE_ERROR_REPORTING": "1",
            "DISABLE_AUTOUPDATER": "1",
            "DISABLE_BUG_COMMAND": "1",
            "DISABLE_NON_ESSENTIAL_MODEL_CALLS": "1",
            "DO_NOT_TRACK": "1",
            "CLAUDE_CODE_ENABLE_TELEMETRY": "0",
            "OTEL_METRICS_EXPORTER": "none",
            "OTEL_LOGS_EXPORTER": "none",
        }
        r = _run(cmd, workdir, timeout, env=env)
        r.harness = self.name
        r.model_patch = git_patch(workdir)  # R1744 fix: always extract patch; rc!=0 may still have real edits
        return r


class DeepseekHarnessDriver:
    """deepseek-harness — Python SDK `deepseek_harness.DeepSeekHarness`.

    Upgraded 2026-11-26 from 0.1.5rc1 to 0.2.2rc2 per user order 令 F.

    Installed via ``pip install --target /nas_train/app.e0031982/harness_work/dsh_sdk
    deepseek-harness-sdk==0.2.2rc2`` (avoids touching the shared py310 env).
    The SDK launches a bundled native runtime (``dsh``) as a subprocess over
    JSON-RPC stdio.

    Provider/base_url point at the local gw_proxy (port 9090) which injects the
    real gateway key and rewrites ``developer``→``system`` roles.
    """

    name = "deepseek-harness"
    _SDK_PATH = "/nas_train/app.e0031982/harness_work/dsh_sdk"
    _DSH_HOME = "/tmp/dsh_home"

    def available(self) -> bool:
        try:
            import importlib.util
            import sys
            if self._SDK_PATH not in sys.path:
                sys.path.insert(0, self._SDK_PATH)
            return importlib.util.find_spec("deepseek_harness") is not None
        except Exception:
            return False

    def run(self, instance: dict, workdir: Path, timeout: int = 3600) -> DriverResult:
        import sys
        import time
        import tempfile

        if self._SDK_PATH not in sys.path:
            sys.path.insert(0, self._SDK_PATH)

        r = DriverResult()
        r.harness = self.name
        t0 = time.time()

        try:
            from deepseek_harness import DeepSeekHarness
        except ImportError as ex:
            r.returncode = 1
            r.stderr = f"deepseek_harness import failed: {ex}"
            r.wall_s = time.time() - t0
            return r

        # Ensure DSH_HOME exists (SDK requires an explicit, non-empty path).
        Path(self._DSH_HOME).mkdir(parents=True, exist_ok=True)

        problem_statement = instance.get("problem_statement", "")
        instance_id = instance.get("instance_id", "unknown")

        # Clean any existing session for this instance_id to avoid "session
        # already exists" errors on retry/resume (R1739 fix, 2026-11-07).
        # The SDK stores sessions under dsh_home/sessions/<sanitized-cwd>/<id>/
        import shutil
        sessions_root = Path(self._DSH_HOME) / "sessions"
        if sessions_root.exists():
            for sess_dir in sessions_root.rglob(instance_id):
                if sess_dir.is_dir():
                    try:
                        shutil.rmtree(sess_dir, ignore_errors=True)
                    except OSError:
                        pass

        try:
            harness = DeepSeekHarness(
                provider="deepseek-official",
                model=UNIFIED_MODEL,
                base_url=f"http://127.0.0.1:{GW_DSH_PORT}/v1",  # DSH proxy strips DeepSeek-specific params
                api_key=DUMMY_KEY,
                cwd=str(workdir),
                dsh_home=self._DSH_HOME,
                profile="sdk-minimal",
                request_timeout_seconds=float(timeout),
                initialize_timeout_seconds=60.0,
            )
            with harness:
                result = harness.run(problem_statement, session_id=instance_id)
            r.stdout = getattr(result, "final_response", "") or ""
            r.returncode = 0
        except Exception as ex:
            r.returncode = 1
            r.stderr = f"deepseek-harness run error: {ex}"
            r.timed_out = "timeout" in str(ex).lower() or "timed out" in str(ex).lower()

        r.wall_s = time.time() - t0
        # Always extract the git diff as model_patch, even on timeout/error.
        # The agent may have produced a valid (partial) patch before timing out;
        # discarding it on non-zero returncode loses real agent output.  The
        # official SWE-bench docker eval will judge the patch honestly.
        r.model_patch = git_patch(workdir)
        return r


class PiDriver:
    """pi — @earendil-works/pi-coding-agent CLI (v1.6.1), run via bun.

    Upgraded 2026-11-26 from @fleetagent/pi-coding-agent v0.2.15 to
    @earendil-works/pi-coding-agent v1.6.1 per user order 令 F.  The package
    was renamed from @fleetagent to @earendil-works.

    Installed via ``npm install -g @earendil-works/pi-coding-agent@1.6.1``
    (npm warns about Node >=22 requirement but bun 1.4.5 runs the dist/cli.js
    entry point without issue — verified 2026-11-26).

    Non-interactive mode: ``pi -p`` (print mode — process prompt and exit).

    Provider/model come from ``~/.pi/agent/models.json`` where we registered a
    custom provider ``gw`` pointing at the local gw_proxy (127.0.0.1:9090/v1)
    with ``api: "openai-completions"`` and ``compat.supportsDeveloperRole: false``
    (the gateway only accepts system/user/assistant roles).
    """

    name = "pi"
    _PI_CLI = Path.home() / ".npm-global" / "lib" / "node_modules" / "@earendil-works" / "pi-coding-agent" / "dist" / "cli.js"
    _BUN = shutil.which("bun") or "/home/app.e0031982/.bun/bin/bun"

    def available(self) -> bool:
        return Path(self._BUN).exists() and self._PI_CLI.exists()

    def run(self, instance: dict, workdir: Path, timeout: int = 3600) -> DriverResult:
        cmd = [
            self._BUN, str(self._PI_CLI),
            "-p",                          # print mode (non-interactive)
            "--provider", "gw",            # custom provider from models.json
            "--model", UNIFIED_MODEL,      # kimi-k2.6-cloud
            "--api-key", DUMMY_KEY,        # gw_proxy injects real key upstream
            instance["problem_statement"],
        ]
        env = {
            "PI_OFFLINE": "1",             # disable startup network ops
            "PI_SKIP_VERSION_CHECK": "1",  # skip npm metadata request
            "no_proxy": "127.0.0.1,localhost",
            "NO_PROXY": "127.0.0.1,localhost",
        }
        r = _run(cmd, workdir, timeout, env=env)
        r.harness = self.name
        r.model_patch = git_patch(workdir)  # R1744 fix: always extract patch; rc!=0 may still have real edits
        return r


class HermesDriver:
    """hermes — NousResearch/hermes-agent (commit e0dcc39fb8, 2026-11-26 re-sync).

    Upgraded 2026-11-26: re-synced source from harness/hermes-agent (latest
    commit e0dcc39fb8) and reinstalled via ``uv pip install -e .`` in the
    Python 3.14.6 venv at ``/nas_train/app.e0031982/harness_work/hermes-venv``
    (linked from ``hermes-agent-src/.venv``).  The CLI entry point is symlinked
    to ``~/.hermes/bin/hermes``.

    Non-interactive mode: ``hermes -z "<prompt>"`` (oneshot — prints ONLY the
    final response text to stdout, no banner/spinner/session_id line).

    Provider config: custom provider ``kimi-proxy`` in ``~/.hermes/config.yaml``
    pointing at the local gw_proxy (127.0.0.1:9090/v1) with
    ``api_mode: chat_completions``.  ``agent.max_turns: 50`` limits tool rounds.
    """

    name = "hermes"
    _HERMES_SRC = Path("/nas_train/app.e0031982/harness_work/hermes-agent-src")
    _HERMES_BIN = Path.home() / ".hermes" / "bin" / "hermes"

    def available(self) -> bool:
        return self._HERMES_BIN.exists()

    def run(self, instance: dict, workdir: Path, timeout: int = 3600) -> DriverResult:
        # NOTE: -z must be immediately followed by the prompt (no space form
        # "-z<prompt>") so argparse doesn't swallow subsequent --flags as the
        # prompt value.  Using "-z" + prompt as separate list elements also
        # works UNLESS the prompt itself starts with "-" — the prefix form
        # is robust against that too.
        prompt = instance["problem_statement"]
        cmd = [
            str(self._HERMES_BIN),
            f"-z{prompt}",                 # oneshot: -z immediately followed by prompt
            "--provider", "kimi-proxy",    # custom provider from config.yaml
            "--model", UNIFIED_MODEL,      # kimi-k2.6-cloud
            "--yolo",                      # skip dangerous command approval
        ]
        env = {
            "no_proxy": "127.0.0.1,localhost",
            "NO_PROXY": "127.0.0.1,localhost",
            "PYTHONPATH": None,   # R548 2026-10-28: strip stray dsh_sdk path that
                                  # shadows the hermes-venv pydantic_core (ArgsKwargs)
        }
        r = _run(cmd, workdir, timeout, env=env)
        r.harness = self.name
        r.model_patch = git_patch(workdir)  # R1744 fix: always extract patch; rc!=0 may still have real edits
        return r


DRIVERS = {
    d.name: d
    for d in [
        ClineDriver(),
        CodexDriver(),
        OpencodeDriver(),
        ClaudeCodeDriver(),
        DeepseekHarnessDriver(),
        PiDriver(),
        HermesDriver(),
    ]
}


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
def main() -> int:
    import sys
    import argparse
    from datasets import load_dataset

    ap = argparse.ArgumentParser(description="harness -> model_patch driver (step 3)")
    ap.add_argument("--harness", required=True, choices=list(DRIVERS))
    ap.add_argument("--instance", required=True)
    ap.add_argument("--workdir", required=True, help="repo workdir @ base_commit")
    ap.add_argument("--dataset", default="SWE-bench/SWE-bench_Lite")
    ap.add_argument("--split", default="test")
    ap.add_argument("--model", default=UNIFIED_MODEL)
    ap.add_argument("--timeout", type=int, default=3600)
    ap.add_argument("--out", default=None, help="write patch to this file (else stdout)")
    args = ap.parse_args()

    driver = DRIVERS[args.harness]
    if not driver.available():
        print(f"[{driver.name}] NOT AVAILABLE on this host", file=sys.stderr)
        return 2

    ds = load_dataset(args.dataset, split=args.split)
    inst = next(x for x in ds if x["instance_id"] == args.instance)

    res = driver.run(inst, Path(args.workdir), timeout=args.timeout)
    print(f"== harness={res.harness} rc={res.returncode} "
          f"timed_out={res.timed_out} wall={res.wall_s:.1f}s ==")
    if args.out:
        Path(args.out).write_text(res.model_patch)
        print(f"wrote model_patch ({len(res.model_patch)} bytes) -> {args.out}")
    else:
        print(res.model_patch)
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())