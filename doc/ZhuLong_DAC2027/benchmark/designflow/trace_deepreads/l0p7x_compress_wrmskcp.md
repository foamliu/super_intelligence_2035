# Deepread: l0p7x (gracew@hfeg0pkn004, mc114, verification)

## Session
- 17 msgs (9 user / 8 assistant), 135KB messages.json
- Continuation session (msg0 = cline context summary of prior 16 requests a-p)
- LPDDR5 compress test mode (TM_Comp) verification IP modification

## User Intent (this session segment)
- U#1: "一共36cp ecc对应cp32/33 red对应34/35，前者为upiece，后者为v piece" — clarifies ECC=CP32/33, Red=CP34/35
- U#3: "1 是" — confirms 方案Y (direct cp_fail force, not compdq_mskcp DQ masking)

## Hardware Rule (from prior context)
- cm0_ts_CompWrMskCP<3>=1 → ECC(CP32/33) also fails
- cm0_ts_CompWrMskCP<4>=1 → Red(CP34/35) also fails

## compress_dq function (TM_Comp_Exp_function_new.v:97-152)
- Inputs: dqin[255:0], evendis, odddis, ecc_access, ecc_disable, bg_comp[1:0], force_errcp, compdata_ext[7:0], bypass_ccr, bl6
- gen_seed_data → seed_data[7:0] + cp_fail_data[35:0]
- cp_fail_code[36] = {'h07,'h0B,'h0D,'h0E, 'h13,'h15,'h16,'h19, 'h1A,'h1C,'h23,'h25, 'h26,'h29,'h2A,'h2C, 'h07,'h0B,'h0D,'h0E, 'h13,'h15,'h16,'h19, 'h1A,'h1C,'h23,'h25, 'h26,'h29,'h2A,'h2C, 'h31,'h31,'h40,'h40}
- fail_nums = count cp_fail[0..33]; red_cp_fail = cp_fail[34]||cp_fail[35]
- compress_dq output: bl6→0; fail>=2+red→0x78; fail>=2+!red→0x38; fail==0+red→0x40; fail==1+!red→cp_fail_code[fail_cp]; fail==1+red→{2'b01,cp_fail_code[fail_cp][5:0]}

## Agent Modification (方案Y)
1. Added `input [15:0] wrmskcp=16'h0` to compress_dq (backwards compatible)
2. Before fail counting loop:
   - if wrmskcp[3]: cp_fail_data[32]=1; cp_fail_data[33]=1  (ECC force-fail)
   - if wrmskcp[4]: cp_fail_data[34]=1; cp_fail_data[35]=1  (Red force-fail)
3. Created patch_wrmskcp.py: string-replace TM_CompWrMskCp.v autocheck calls:
   - j<2 call: add .wrmskcp(16'h0)
   - j>=2 call: add .wrmskcp((16'h1<<((j-2+16)&4'hF)))
   - op_mskcp[3:0]=word index; wrmskcp bit3=ECC, bit4=Red

## Testbench autocheck structure (TM_CompWrMskCp.v)
- for(j=0..17): if j<2 op_mskcp=j+1; else op_mskcp=j-2+16
- j<2: mask even/odd CP (no word mask, wrmskcp=0)
- j>=2: mask word (j-2), wrmskcp=1<<(j-2) → bit3→ECC, bit4→Red

## Case Design (B档 synthesized, A档 trace-faithful prompt)
- task_id: EDA-Eval-DesignFlow-CompWrmskcpAdd-001
- domain: verification, L1, judge_layers [L0,L1]
- 形态: fix-bug-task (modify compress_model.py + write patch_calls.py)
- A=compress_model_sample.py (36CP, ECC_BIT=3/RED_BIT=4, ECC_CP=[32,33]/RED_CP=[34,35])
- B=compress_model_hidden.py (28CP, ECC_BIT=5/RED_BIT=6, ECC_CP=[24,25]/RED_CP=[26,27], different fail_code)
- check: import modified model, run wrmskcp variants on B, verify cp_fail + fail_nums + output
- 14 assertions: backwards compat / ECC force / Red force / both / fail_nums affected / red_cp_fail affected / output change / patch j<2 / patch j>=2 / patch no-op on clean / etc.
