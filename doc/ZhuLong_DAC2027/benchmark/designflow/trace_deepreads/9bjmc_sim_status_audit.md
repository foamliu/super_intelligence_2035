# Deepread — 9bjmc (wellesc @ hfeg0pkn004, verilog 979, mc 485)

## trace 概览
- session: `1794487768228_9bjmc.messages.json` (1.1MB, 277 msgs, agent=lead)
- 用户 wellesc：标准单元库验证工程师，维护 `c_VeriligLibVerifier1` 管线
- 工具链：xcelium/xrun 开关级 + 门级仿真，3 库（00/01/02），1548 cell
- 每个 cell 结果落 `sim_logs/<lib>/<cell>/result.json`，`status` ∈ {PASS, PASS_WCOND, FAIL, FAIL_GX, TIMEOUT, XRUN_ERROR, COMPILE_ERROR}

## 19 个 user turn 主线
1. U1: latrqLVx2_DQS / latsqLVx2_pwyfast FAIL（三态锁存未收敛→DUT Q=x 1拍），trireg(medium)#(1,1,100) QN 没加 → 改 DUT rerun
2. U2: 分析 `/home/cliu/rand_test_1111/` 为何不超时，自己 `c_VeriligLibVerifier1/sim_logs/` 超时
3. U3: simlib 编译一次进公共 worklib，rerun 4 个 lib01 cell
4. U4: 以 C_latrq5_RdApCaFifoDataSel 为例画输入波形 HTML，指出仿真无法开始的点
5. U5/U6: ClkOut<4:0> 输入时钟未识别（onehot，可全 0）
6. U7: 去掉 +access+rwc 能否跑出
7. U8: trireg(medium)#(0,0,200) net18 已加
8. U9: ntn_lv/ptn_lv 传输管换 buf/门级实现的区别
9. U10: R_rsaoi22nor2_SrefOscSR FAIL，TB 激励切到 100ps rerun
10. U11: 激励不变，DUT 改 Trireg 200
11. U12: 对向量先复位/预置到确定态再做反馈保持
12. U13: 原始网表 + 新预置相位方案
13. U14: 保留新预置相位方案整合进管线
14. U15: 其他 cell 这样做影响大吗
15. U16: 每个反馈/锁存 cell 单独决定正确预置态（非照抄 all-0）
16. **U17: 先看下一共跑了多少，哪些 PASS FAIL Timeout** ← 取此子任务造题
17. U18: C_latrq5 能跑完了吗
18. U19: 5 个 cell 的 sim 结果 + golden dut 网表 + tb 代码全放一个文件

## U17 详解（造题子任务）
- 用户原话：「先看下一共跑了多少，哪些PASS FAIL Timeout」
- agent 写 `summarize.py`：遍历 `sim_logs/{00,01,02}/<cell>/result.json`，`json.load().get("status")`，Counter 统计 + 非 PASS 明细
- 实际结果：total 1548 / PASS 1520 / PASS_WCOND 12 / FAIL 9 / FAIL_GX 2 / TIMEOUT 3 / XRUN_ERROR 2
- 非 PASS 明细按 [lib] status cell 输出

## 造题决策
- 取 U17「sim 状态汇总」子任务（交付型，可独立判分）
- B 档 synthesized：真实 1548-cell 树过大且 result.json 已不在 host；synthesized 小树保留 status 分类法 + 目录结构
- 扩展鲁棒性（原 summarize.py 未做）：status 规范化（大写+strip，防御 lowercase/尾空格）、canonical 外→UNKNOWN、损坏 JSON→readerr、缺失 result.json→missing、by_lib 分库明细
- 交付 `sim_status_audit.py`，输出结构化 JSON（8 顶层键）
- 判分 12 断言，隐藏 B（22 cell）与可见 A（30 cell）分布不同；cross-input guard 用 check.py 自建合成树 C（不依赖 A 部署）

## case
- id: EDA-Eval-DesignFlow-SimStatusAuditProduce-001
- domain: verification, judge_layers [L0,L1]
- A: sim_logs_A 30 cell（22 PASS + 1 PASS_WCOND + 1 FAIL + 1 TIMEOUT + 1 XRUN_ERROR + 1 FAIL_GX + 1 COMPILE_ERROR + 1 READERR + 1 MISSING）
- B: sim_logs_B 22 cell（16 PASS + 1 FAIL + 1 COMPILE_ERROR + 1 TIMEOUT + 1 XRUN_ERROR + 1 READERR + 1 MISSING）
- 自验：ref PASS + 3 negative（empty/print_only/core_del）全 FAIL + SKIP_RUN 框架部署干净无泄漏
