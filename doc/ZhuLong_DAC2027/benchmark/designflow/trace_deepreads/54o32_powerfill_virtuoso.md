# 54o32 — PowerFill via Virtuoso SKILL bridge (cuij@hfhds201)

- **trace**: `1796199364006_54o32` · cuij @ hfhds201 · mc178 · 246 msgs / 651KB
- **domain**: pg_layout (power/ground rail fill via Virtuoso SKILL)
- **session_file**: `/home/cuij/.cline/data/sessions/1796199364006_54o32/1796199364006_54o32.messages.json`
- **claim**: r2153, 2026-12-06

## 用户真实意图

用 `/home/cuij/rules/skills/cxmt_cad_runPowerFill/` skill 对 `cuij_powerfill` 库下的 `test_20261202` cell 跑 PowerFill（自动电源/地 rail fill 生成），后端选 Virtuoso（已通过 run_code SKILL bridge 接到 IC6.1.7-64b.500.23 / SKILL35.00）。

## 关键工程坑（8 大坑，case 合成时必入 prompt/check）

1. **run_code SKILL 沙盒：每次 call 独立上下文** — `procedure`/`defun` 定义跨 call 不持久；同 call 内 `boundp` 查函数定义也返回 nil（`boundp` 只查变量，函数用 `getd`）。⇒ 全部逻辑必须塞进**单次 call**。

2. **runner 重命名 `procedure(...)` 顶层定义** — 定义成功但绑定的名字不是用户给的名字（前缀改写）。⇒ 不依赖顶层 `procedure` 名，用 `setq`+`lambda` 或直接内联。

3. **`let` 符号被 runner 全局破坏** — `let` 这个符号本身被改掉，`let`/lambda-IIFE 都不可用。⇒ **必须用 `prog((vars)) setq`** 替代 `let`。

4. **skill driver bug #1：`CXMTPF_setEnv` 用 `return(nil)`** — 在 `procedure`（非 `prog`）里 `return` 在 Virtuoso 6.1.7 非法，抛错被外层 `prog` 吞掉 → **静默中断**（日志停在 `POWERFILL_RUN_MODE` 之后）。修法：传 `0`/`1` 而非 `nil` 绕开 `return` 分支，或用 `prog` 重定义。

5. **skill driver bug #2：`CXMTPF_installShellHook` 里 `CXMTPF_origShell = shell`** — `shell` 是**函数不是变量**，直接读抛 `unbound variable - shell`。必须用 `getd('shell)` 取函数对象。

6. **`hiGetCurrentWindow()` 返回 nil** — bridge 会话当前无版图窗口，而 `CXMTPF_run`/`IMCutGenPowerFill` 依赖它。修法：`deOpen` 打开目标 cellview → `window:2`，`geGetEditCellView` 验证。窗口状态跨 call 保留。

7. **GUI 弹窗会断桥**（用户关键揭示）— 真引擎 `genPowerFill.py` L934 `window.mainloop()` 在 Virtuoso 进程子 shell 里弹 tkinter 窗口，**窗口关闭即断 bridge**（不是"卡死"，是断桥）。⇒ **绝不能调 `genPowerFill.py`**。

8. **no-GUI 正解**：调 `run_virtuoso_powerfill_nogui.py`（wrapper 在 `sys.modules` 层 fake tkinter，`Tk()` 返回 stub、`mainloop()` 立即返回）；用 `system()` 而非 `shell()` hook；加 `DISPLAY=` 环境变量清空双保险；加 guard 断言 wrapper 路径必须是 `run_virtuoso_powerfill_nogui.py` 否则 `error()` 拒绝。

## 真实参数（Q1-Q4，用户确认）

- Q1 目标库 = `cuij_powerfill`（在 `/proj/lagat/V0/workdir/cuij/cuij_powerfill`，同项目 `lagat/V0`）
- Q2 run mode = `1`
- Q3 power nets = `VCC! VSS!`
- Q4 turbo core button = `16`（非 drgqx 项目只能 8/12/16，16 合法）

## 预检产物（Step 0，只读）

- cwd = `/proj/lagat/V0/workdir/cuij`（项目 `lagat/V0`）
- process = `hl22`（HL22 工艺，`Process.set(14)`，precision=1000，prohibit `{1200 1002}` 系列）
- layerMap = `.../HL22/.../hlmc22ull.layermap`，存在
- cellview = `cuij_powerfill/test_20261202/layout`，bbox `((-8.93 -94.975) (28.04 4.17))`，**104 shapes**
- `test_20261202_auto_pgfill` 不存在（不覆盖）
- 引擎 `IMCutGenPowerFill.il` 在磁盘可 load；config 写出格式逐字正确

## 真实产物文件

- 助手最终脚本：`/home/cuij/PF_run_test_20261202.il`（201 行，括号 177/177 平衡，no-GUI 三重保险）
- 残留 config：`/proj/lagat/V0/workdir/cuij/.test_20261202_powerfill.config_*`（流程走到引擎调用前一刻）
- runDir **未创建**（卡在 `shell()`/`system()` 调引擎那一步前 bridge 断了）

## 结局

**PowerFill 未跑成**。流程执行到「调引擎前一刻」（config 已写出），bridge 因 GUI 弹窗关闭而断开，无法继续。但 agent 完成了：preflight、Q1-Q4 确认、window 打开、config 写出、2 个 driver bug 定位、no-GUI 脚本编写 + 静态校验（括号平衡 / 无 genPowerFill.py / 无 shell hook / 无模态弹窗 / guard 断言）。

## case 合成方向（next round）

- **case_id 建议**：`EDA-Eval-DesignFlow-PowerFillNoGuiDriver-001`
- **domain**：pg_layout
- **deliverable**：一个 SKILL 驱动脚本 `run_powerfill_nogui.il`，给定 skill 目录 + lib/cell + Q1-Q4，产出 no-GUI PowerFill 驱动（`prog` not `let` / 单 call / `system()` not `shell()` / `run_virtuoso_powerfill_nogui.py` not `genPowerFill.py` / `DISPLAY=` guard / `deOpen` window / `getd('shell)` for function obj / 传 0 不传 nil 绕 return）
- **A 输入**：真实 skill 片段 + cellview 元数据（hl22 / cuij_powerfill / test_20261202 / 104 shapes / VCC! VSS! / turbo 16）
- **B 输入（hidden）**：合成 cellview（不同 process/lib/cell/shape 数/power nets），反硬编码
- **check 维度（≥8 断言）**：① 用 `prog` 不用 `let` ② 单 call 结构（无跨 call 持久化依赖）③ 用 `system()` 不 hook `shell` ④ 调 `run_virtuoso_powerfill_nogui.py` 不调 `genPowerFill.py` ⑤ `DISPLAY=` 清空 ⑥ wrapper 路径 guard 断言 ⑦ `deOpen` 打开目标 cellview ⑧ `getd('shell)` 取函数对象（不当变量读）⑨ 传 `0`/`1` 不传 `nil` 绕 `return` ⑩ B 输入参数正确注入（lib/cell/nets/turbo 全不同）
- **L2.live 可选**：在 .75 真 Virtuoso 跑候选脚本验 config 写出 + 不弹窗（但 cuij 专属 skill/cellview 不在 .75，需 mock 或仅静态判）→ 多半 L1 静态
- **trace_source**：user=cuij, host=hfhds201, session_file=1796199364006_54o32, match_count=178, real_task_summary=用 runPowerFill skill 对 cuij_powerfill/test_20261202 跑 PowerFill，后端 Virtuoso，遇到沙盒 let 破坏 / driver return bug / shell 函数误用变量 / GUI 断桥，最终写 no-GUI 脚本但 bridge 断未跑成

## 备注

- trace 246 msgs 但后段大量是 bridge 断后的重试/诊断，核心知识在前 105 msg + 105-245 的 bug 定位段
- 真实用户名/路径/工具版本全保留（不脱敏，只 mask key/token）
- 该 trace 是 fresh（4-shard ledger 均无），已 claim 到 C 台账
