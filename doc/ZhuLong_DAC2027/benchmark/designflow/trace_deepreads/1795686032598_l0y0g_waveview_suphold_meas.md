# Deepread: l0y0g — WaveView Tcl setup/hold measurement (chengk, mc177, D-pure waveview:595)

## Trace
- session: 1795686032598_l0y0g.messages.json (chengk @ hfeg0plg103, 255 msgs, FRESH as of r1910)
- source scan: ssh_eda_search_20261130_041358/summary.tsv (mc=177, waveview:595;synopsys:44;netlist:35;hspice:10;analog:4;pyaether:2)
- domain: waveform (D-pure)

## User intent (verbatim first msg)
> /home/chengk/work/code/wv_require/1_sigGroupEyeSetHold/code/eye_suphold.tcl, 参考目录下的代码，完成以下任务，波形位置为：/home/chengk/work/code/wv_require/1_sigGroupEyeSetHold/test/input/tt25.fsdb，希望测量信号 xi76.xi68.xi_rweccut_w.v(po1<*>) 组，参照信号为 xi76.xi68.v(rdecctoctrli)，参考代码和 waveview 的功能，测量相对与参照信号的 setup 和 hold time

= 用 WaveView Tcl 写脚本，对 fsdb 中某信号组（bus pattern po1<*>）相对参考信号测 setup/hold time。参考实现 eye_suphold.tcl（config-driven sx_* eye diagram ACE）。

## Reference impl (eye_suphold.tcl, on .75)
- Config-driven: eye_suphold.cfg (FsdbPath/SigFile/params) + eye_sigs.cfg ([case] data=.../ref=... pairs)
- Flow: parse config → open fsdb → per case: resolveSignals(data) + resolveSignals(ref) → sx_create_eye → sx_query_eye(setup/hold) → emit CSV row
- Key WaveView sx_* APIs: sx_open_file, sx_signal (pattern resolve, returns signal objs), sx_create_eye, sx_query_eye (meas: setup/hold), sx_get_name
- Bus expansion: v(po1<*>) → multiple bit signals via sx_signal pattern
- Output: one CSV row per case (case, data, ref, setup_ns, hold_ns)

## Case design plan (for future round with full budget)
**L1 offline w/ mocked sx_* env** (preferred, tractable, no fsdb dependency):
- A (visible): config A + signal file A (data=scope.v(busA<*>), ref=scope.v(refA)) + mocked sx_* that returns canned waveform/eye results
- B (hidden): config B + signal file B (different scope/bus/ref names, different bit widths, different canned measurements) — same script must work
- check.py:
  1. source candidate's .tcl in a Tcl interpreter w/ mocked sx_* procs (provide mock that records call sequence + returns canned data per B)
  2. Assert script opens fsdb (sx_open_file called w/ B fsdb path)
  3. Assert script resolves data signal group (sx_signal called w/ B data pattern, bus expanded to N bits)
  4. Assert script resolves ref signal (sx_signal called w/ B ref)
  5. Assert script creates eye (sx_create_eye)
  6. Assert script queries setup time (sx_query_eye w/ setup meas)
  7. Assert script queries hold time (sx_query_eye w/ hold meas)
  8. Assert CSV output has correct columns + one row per bit + values match canned B
  9. Assert bus expansion handled (po1<*> → po1<0>,po1<1>,... not literal)
  ≥8 independent assertions. 3 fakes (empty/print-expected/core-deleted) all FAIL.
**L2.live w/ real fsdb** (stretch): requires real fsdb for B — blocker (binary format, cannot fabricate). Could use real tt25.fsdb for A + a different real fsdb for B if accessible on .75. check_live runs candidate .tcl via eda_flow run_code lang=tcl host=waveview.

## Status
- r1910: claimed + parked (FSDB hidden-B blocker for L2.live; L1-mock path clear but needs full budget). Strong candidate for next round.
