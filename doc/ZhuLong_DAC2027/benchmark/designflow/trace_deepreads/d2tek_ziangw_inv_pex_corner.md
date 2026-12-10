# deepread: d2tek (ziangw@hfeg0plg79, session 1796607295490_d2tek, mc293)

**STATUS**: DUP-AVERT, parked. Sibling of ls2n2 (already cased as CornerCharSimProduce-001).

## trace arc (231 msgs, 1.0MB, hspice:927+virtuoso:753+pex:430+waveview:110)

User ziangw has PEX DSPF inverter cell `INVD1DBCP51H180L6W25T5LVT.dspf.CMAX_ccworst_0` (port order `I VDD VSS ZN`, CMAX_ccworst_0 corner), wants to **directly simulate with HSPICE** (NOT via SiliconSmart — user explicitly objected to assistant referencing SiliconSmart: "我不希望你参照siliconsmart 我就是想通过hspice直接看仿真的结果").

### assistant produced (key artifacts, captured from editor tool_use)

1. **inv_tb.sp** (try_1/, tt corner):
   - `.option post=3 probe accurate=1 runlvl=6 gmindc=1e-15 parhier=local`
   - `.temp 25`
   - `.lib '/apps/imctf/models/35H/model_local/35H_DBCFS_Model_PF_v0d1_Rev05/hspice/model.lib' tt_mos_varactor_dbc`
   - `.include 'INVD1DBCP51H180L6W25T5LVT.dspf.CMAX_ccworst_0'`
   - testbench: `.param vdd=0.75`, `VDD vdd 0 'vdd'`, `VIN i 0 PULSE(0 'vdd' 2n 100p 100p 4n 8n)`, `Xdut i vdd 0 zn INVD1DBCP51H180L6W25T5LVT`, `CL zn 0 1f`
   - `.tran 1p 20n`, `.probe tran v(i) v(zn)`
   - **key insight**: VSS must tie to node 0 (DSPF parasitic caps all reference node 0)

2. **run.sh**: `hspice inv_tb.sp -o inv_tb`

3. **corner sweep** (setup_corners.sh): 7 corners (ssgnp/ffgnp/ss/ff/ssg/ffg/ttg) + tt = 8 dirs, each `try_<corner>/inv_tb.sp` only differs in `.lib` section name (`sed s/tt_mos_varactor_dbc/<corner>_mos_varactor_dbc/`). Copy DSPF + run.sh per dir.

4. **.measure transition** (regenerated decks): 
   - `.measure tran rise_10_90 trig v(zn) val='0.075' rise=1 targ v(zn) val='0.675' rise=1` (10%/90% of vdd=0.75)
   - `.measure tran fall_90_10 trig v(zn) val='0.675' fall=1 targ v(zn) val='0.075' fall=1`

5. **batch runner** (run_corners.sh): per-corner `hspice inv_tb.sp -o inv_tb`, parse `inv_tb.lis` (job concluded / **error** count) + `inv_tb.mt0` (measure values) → summary.

6. **WaveView launch** (launch_wv.sh): `wv try_*/inv_tb.tr0` with `LD_PRELOAD=/lib64/libfreetype.so.6.16.1` (fix for wv bundled old freetype breaking system libfontconfig).

### why parked (dedup)
`EDA-Eval-DesignFlow-CornerCharSimProduce-001` (cases/B/, ziangw session ls2n2 mc677, characterization L1+L2.live) covers the **identical task**: same user, same DSPF cell, same 8-corner sweep (tt/ss/ff/ssg/ffg/ssgnp/ffgnp/ttg), same .measure rise/fall 10%-90% vdd, same per-dir .lib corner substitution, same .mt0 parse → comparison table. d2tek is a sibling session (different session_file, same user task). Per 1-trace-1-case rule, parked as duplicate.

### fresh candidates identified this round (for next-round synthesis)
- **yj1xz** (zhililu@hfeg0plg11, mc279, spectre:921+maestro:686+virtuoso:835): opamp stb sim, "高温低压corner增益太低34dB tt下74dB", 348 msgs/183 user msgs. Production path /proj/lacaa/TV1_FS_Virtuoso. Portable core = stb gain diagnosis + corner comparison (reframe: synthetic opamp netlist + corner stb sweep).
- **syoh2** (ymhuang@hfeg0plg11, mc244, spectre:1685+maestro:827+virtuoso:1006): VCO IBIAS pre/post-sim (DSPF) comparison, "后仿内部节点电压都在振荡 IBIAS1_10u应输出10u", 318 msgs/170 user msgs. Production path /proj/lacaa/TV1_DBC_Virtuoso. Portable core = pre vs post-sim current/oscillation comparison (reframe: synthetic IBIAS netlist + pre/post .dspf).
- 2x3fn/otoyc (ziangw@plg79, hspice+virtuoso+pex): ziangw PEX-family siblings — high dedup risk with CornerCharSimProduce, avoid.

Both yj1xz/syoh2 traces fetched to .75 workdir (re-fetchable next round: scp hfeg0plg11:/home/<user>/.cline/data/sessions/<sf-dir>/<sf> ).
