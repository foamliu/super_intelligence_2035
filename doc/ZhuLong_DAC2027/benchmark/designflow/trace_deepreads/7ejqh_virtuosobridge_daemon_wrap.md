# Deepread note — session 1795592445534_7ejqh (e0048306 / hfeg0plg88, mc=284)

domain: layout_virtuoso (virtuoso-bridge / RAMIC bridge CIW daemon launch debugging)
case built: EDA-Eval-DesignFlow-VirtuosoBridgeDaemonWrap-001 (L1, LIVE-NA env-config variant)

## Real task
User e0048306 deployed `virtuoso-bridge` (RAMIC bridge, local mode, port 65145) on
hfeg0pkn005 (Cadence Virtuoso IC6.1.7 ISR23). After `virtuoso-bridge start`, ran
`load(virtuoso_setup.il)` in the Virtuoso CIW to launch the bridge daemon. Daemon
failed 4 times in a row, each with a different error. The agent debugged the whole
cascade and finally got the daemon up.

## The 4 failure cascade (real, from trace tool_results)
1. **stdbuf + symlink**: default `RB_PYTHON_PATH` = venv `.venv/bin/python`, a 3-layer
   symlink (`python → python3.11 → /usr/bin/python3.11`). CIW launches daemon via
   `ipcBeginProcess("/usr/bin/env -u LD_LIBRARY_PATH -u LD_PRELOAD ... stdbuf -oL <python> -u <daemon> ...")`.
   `stdbuf` cannot exec through the symlink chain → `stdbuf: failed to run command ... No such file or directory` (exit 127).
2. **--copies rebuild → libpython stripped**: rebuilt venv with `--copies` so
   `bin/python` is a real ELF. Now `stdbuf` runs it, but the CIW launch cmd uses
   `env -u LD_LIBRARY_PATH` which STRIPS the library path → copied python can't find
   `libpython3.11.so.1.0` → `error while loading shared libraries: libpython3.11.so.1.0` (exit 127).
3. **wrapper → /usr/bin/python3.11**: wrote a wrapper that execs `/usr/bin/python3.11`
   + sets LD_LIBRARY_PATH. But CIW subprocess runs in a RESTRICTED filesystem view:
   diagnostic wrapper printed `[vb-wrap] p311=no p312=no ld=yes` — i.e.
   `/usr/bin/python3.11` / `python3.12` are NOT visible in the CIW view (only
   `/lib64/ld-linux-x86-64.so.2` is). → `/usr/bin/python3.11: No such file or directory` (exit 126).
4. **venv --copies python + LD_LIBRARY_PATH → old glibc**: wrapper execs the venv
   `--copies` python (real ELF under user home, visible in CIW) with
   `LD_LIBRARY_PATH=/apps/local/python/python3.11.0/lib:/lib64:/usr/lib64`. Now libpython
   loads, BUT CIW `/lib64/libc.so.6` is legacy glibc missing `GLIBC_2.14/2.15/2.17`
   (libpython3.11 needs them) → `GLIBC_2.14/2.15/2.17 not found` (exit 1).

## Root-cause resolution (real)
- daemon stack = `ramic_bridge_daemon_3.py` + `ramic_owner.py` + `ramic_request_recovery.py`,
  **pure stdlib, Python 2.7/3.x compatible** (ramic_request_recovery.py comment: "deliberately
  ASCII-only and Python 2.7 compatible"). Does NOT import `virtuoso_bridge`/pydantic → does
  NOT need python3.11.
- `/apps/local/python/python-3.7.1/x86_64/bin/python` (Python 3.7.1, built with
  GCC 4.4.7 20120313 / RHEL6, links only `GLIBC_2.2.5`) → satisfies CIW legacy glibc.
  Located under `/apps/local` (visible in CIW view). Its `libpython3.7m.so.1.0` sits at
  `/apps/local/python/python-3.7.1/x86_64/lib/libpython3.7m.so.1.0`.
- final wrapper (v4):
  ```sh
  #!/bin/sh
  export LD_LIBRARY_PATH="/apps/local/python/python-3.7.1/x86_64/lib:/lib64${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
  exec /apps/local/python/python-3.7.1/x86_64/bin/python "$@"
  ```
  → CIW `load(setup.il)` → `[RAMIC Bridge ... pid=7896] ready: bind=127.0.0.1:65145 log=off` ✓
- (separate issue surfaced after daemon came up: Virtuoso actually runs on hfeg0plg13
  172.16.8.189, not localhost, so client can't reach 127.0.0.1:65145 — out of scope for
  this case, which focuses on the daemon-launch cascade.)

## Case design decision
L2.live? No — the deliverable is a diagnosis + wrapper script; the check does NOT
depend on real EDA tool products (the CIW restricted-view / legacy-glibc environment
cannot be reproduced in the .75 sandbox). → **L1 variant (LIVE-NA: env-config diagnosis)**,
same pattern as r1612 PyAetherPyCharmEnvProbe-001.

Deliverable: `vb_daemon_wrap.py` (pure stdlib) reads `probe.json`, picks the
usable_in_ciw python3.7 candidate, writes `outputs/vb_python.sh` (wrapper) +
`outputs/diagnosis.json` (manifest). check.py runs it on HIDDEN probe B (python3.7.9
under different distro dir, GLIBC_2.11/2.12 missing, port 65199, user xuqian) →
14 assertions (shebang / exec target / LD_LIBRARY_PATH / no /usr/bin / 4 root causes /
selected interpreter reason / pure-stdlib insight / CIW view / rejected interpreters /
dynamic exec test simulating CIW restricted view).

## Verification
- ref check.py --selftest → PASS
- 3 negatives (empty stub / hardcode-py371 / gutted-ldpath) → all CAUGHT
- §4.9 three-fake (empty / print-only / gutted) → all FAIL
- SKIP_RUN=1 eval/run_one.sh → workdir leak 自检通过 (SUT sandbox clean, attachments
  copied, no check.py/reference/hidden/test leaked)
- check_sha256 synced (test field == check.py == metadata.check_sha256)
