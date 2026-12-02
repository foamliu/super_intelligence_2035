# Deepread: b2ng4 — STA session restore via Makefile + CXDP_STA_CFG

- session: `1796197962412_b2ng4` (e0049233 @ hfeg0pkn004, 36 msgs/62KB, post-scan fresh 2026-11-30)
- domain: pnr_signoff (STA / PrimeTime / CXDP)
- mc(density): 65

## User intent (verbatim, U@0)
> 写一个makefile，执行make run的时候可以使用这个脚本restore_sta_session.sh来开启STA的session，STA的session可以通过 CXDP_STA_CFG=/proj/lacaa/TV1_TestChips/CXTV1_DBC001A/workdir/e0044311/pa_cpu_merged_top/run/261118_eco1/db/sta/func.ssgnp_0p675v_m40c.cworst_ccworst_m40c.setup 来指定

Core: Makefile `run` target → invoke `restore_sta_session.sh` → opens STA session pointed by `CXDP_STA_CFG` env (a `.setup` file).

## Setup filename convention (CXDP STA)
`func.ssgnp_0p675v_m40c.cworst_ccworst_m40c.setup` encodes:
- scenario = func
- pvt_corner = ssgnp (SSG negative-pVT)
- voltage = 0p675v → 0.675 V
- temp = m40c → -40 C
- rc_corner = cworst (cap worst)
- coupled_rc = ccworst (coupled cap worst)
- temp2 = m40c

## Agent actions (act mode)
1. Wrote `/ai_sandbox/lacaa/.../Makefile`: `run:` target sets `CXDP_STA_CFG="$(CXDP_STA_CFG)"` and invokes `$(RESTORE_SCRIPT)` (default `./restore_sta_session.sh`). `CXDP_STA_CFG ?= /proj/lacaa/.../func.ssgnp_..._m40c.setup` default.
2. Wrote `/home/e0049233/restore_sta_session.sh`: `set -u`, reads `CXDP_STA_CFG`, errors if empty, warns if file missing, echoes session banner, `exec tools_sta_launch "${CFG}"` (placeholder for real STA tool).
3. Wrote `test_make.sh`: dry-run `make -n run` x3 (default / RESTORE_SCRIPT override / CXDP_STA_CFG override) + real exec test. All exit 0.
4. chmod +x restore_sta_session.sh.

## Abstraction (B档 synthesized)
Real `/proj/lacaa/...` + `tools_sta_launch`/`pt_shell` not in sandbox. Abstract to Python CLI `sta_session_restore.py`:
- reads `CXDP_STA_CFG` env (or `--cfg`), mirrors real workflow
- parses `.setup` filename → corner fields (scenario/pvt_corner/voltage/temp/rc_corner/coupled_rc)
- reads .setup body → extracts session commands (link_library/search_path/target_library/sdc/design)
- emits session-restore JSON report (tool/session_id/scenario/pvt_corner/voltage/temp/rc_corner/coupled_rc/design/sdc_files/setup_path/status)
- Also deliver Makefile `run:` target that sets CXDP_STA_CFG and invokes the script (faithful to trace).

## Bundle
- A (visible): setup_a = func.ssgnp_0p675v_m40c.cworst_ccworst_m40c.setup (sample STA config)
- B (hidden): setup_b = hold.ffnp_0p720v_125c.rcbest_ccbest_125c.setup (different scenario/corner/voltage/temp/rc, different design/sdc)

## Check design (≥14 conditions, data-driven + K-injection gate)
①zip valid + Makefile + sta_session_restore.py ②py_compile ③make run CXDP_STA_CFG=<B> exit0 ④JSON valid + required keys ⑤scenario==hold ⑥pvt_corner==ffnp ⑦voltage==0.720 ⑧temp==125 ⑨rc_corner==rcbest ⑩coupled_rc==ccbest ⑪design==B content ⑫sdc list==B content ⑬K-injection (K fresh corners, pvt/voltage/temp change accordingly) ⑭determinism ⑮missing env→nonzero ⑯nonexistent file→nonzero.
