# mcoka — SRAM presim .vec RT-scan 分析 (deepread)

- session: 1795499927457_mcoka.messages.json
- user: t0002607 (HuQinyu, qinyu.hu@cxmt.com), host hfeg0plg94
- mc=83, keywords: waveview:166;hspice:128;netlist:81;synopsys:69;analog:41;.def:40;mosfet:36;rtl:10
- domain: spice_sim (FineSim SRAM presim 验证)

## 用户真实意图
用户有 SRAM presim 仿真产物 `presim.fsdb` + 测试向量 `array.vec`（Synopsys .vec 格式），
在 `/rundata/lacaa/TV1_FS/simdir/finesim/workdir/t0002607/simulation/Mentor_modification/`。
逐步提问：
1. 如何读波形、怎么知道功能是否正常（只读不改）
2. 结合 .vec 和波形逐个功能检查
3. "听说读 1 有问题" → 按 bit 统计写1读1/写0读0
4. 是某一个 bank 都有问题吗 → 按地址高位分组
5. .vec 里的 RT 是不是设小了，改到多少

## 助手关键产物 (analyze_sram_wave.py)
- 用 Verdi fscript 从 presim.fsdb 提取 SRAM 向量信号（lowercase: v(clk)/v(ceb)/v(web)/v(a[0..9])/v(d[0..7])/v(q[0..7])/v(rt[0..4])）
- 踩坑：fscript 是 Tcl，`[0]` 被当命令替换 → 需转义 `\[0\]`；时间/值带后缀(`n`/`m`)需 parse_time/parse_value
- 解析 array.vec（18 列信号，tab 分隔，radix/io/vname 头 + `*` 注释段 + 向量行）
  - 列序：A[9:0] CEB CLK CRSLA[6:0] CRSLE CRSRA[6:0] CRSRE RT[4:0] TEST WEB WT[3:0] RA[1:0] WA WAT[1:0] WAV[1:0] BWEB[7:0] D[7:0] BYP
  - 索引：toks[0]=A(hex) [1]=CEB [2]=CLK [7]=RT(hex) [9]=WEB [10]=WT [11]=RA [12]=WA [15]=BWEB [16]=D(hex) [17]=BYP
- 建 write/read 内存模型：WEB=0→write D to A；WEB=1→read，期望=mem[A]
- 发现：Q[7:4] 高 4 位写1读1 大量失败（13 bad / 11 ok），低 4 位正常
- RT 扫描段（vec 114-121 行，"mux & RT & WT check"）：3f0→RT=0(FAIL), 3f1→RT=8(OK), 3f2→RT=0x10(OK), 3f3→RT=0x18(OK)；余地址 RT=0
- WT 扫描段（vec 80-111 行，"WT check"，写）：WT 按 0,2,8,c (0,2,8,12) 每 4 地址一组扫
- 结论：增大 RT 对读有益，建议从 RT=0x08 起步逐档上

## .vec 格式要点（portable 子任务基础）
- radix 行：每信号一组或多组（如 A[9:0]=244 → 2+4+4=10 bit 3 hex 位；RT[4:0]=14 → 1+4=5 bit 2 hex 位；D[7:0]=44 → 8 bit 2 hex 位）
- io 行：i=input o=output iii=bus
- vname 行：信号名用 `[[9:0]]` 双括号
- tunit ns / period 'per/2' / trise 0.05 / tfall 0.05 / vih pwr / vil 0 / voh voh / vol vol
- `*` 开头为注释/段标题；每个测试段前有 `*** 段名 ***` + 列名重述行
- 向量行：每地址 2 行（CLK=0 then CLK=1，一个 period）；WEB=0 写 / WEB=1 读

## portable GOLD 子任务
"WT check" 段（写 3f0-3ff，WT 扫 0,2,8,c）+ "mux & RT & WT check" 段（读 3f0-3ff，RT 扫 00,08,10,18 仅前 4 地址）。
整体非便携部分（presim.fsdb 波形相关）舍弃；静态 .vec 解析 + 内存模型 + RT/WT 扫描识别 + 调参建议 = 便携 produce。
reframe: SUT 写 vec_analyzer.py(array.vec → report.json)，hidden B 用不同地址范围/不同 RT-WT 扫描值/不同数据模式。
