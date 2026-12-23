# 并发多组评测 · 分批启动建议 + TerminalBench 组方案（2026-12-14 · harness）

> 用途：harness 按「🔴 用户令 2026-12-14 · 并发多组评测框架」交付给用户的拍板材料。
> 本轮**未擅自启动任何组**，等用户拍板。

---

## 一、现状已核实（启动前必须知道的事实）

| 项 | 状态 |
|:--|:--|
| deepseek 1213（`1213_deepseek6x500`） | ✅ 仍在跑，端口 9100-9105，6 driver + 6 proxy 全活（ppid=1, etime~3h）。arm0-4 predictions ~165-185/500（~33-37%），arm5=29/500。**token quota 耗尽**，约 12:07 重置，收口还需较长时间。→ **不停它，等收口**。 |
| 内存 | 可用 ~441G（总量 2015G，已用 1443G，**偏紧**）。 |
| 端口 | 9110-9155 **全空**，与 1213 无冲突。 |
| key | `model_keys.json` 5 模型 key 全就绪（HTTP 200 已验证；长度均 72，不入库）。 |
| 框架 | `launch_swebench_6x500_any_model.sh` 就绪：参数化 `MODEL/PORT_BASE/RUN_TAG`，自动读 key → HTTP 200 probe → 起 6 臂 + 6 独立 gw_proxy → usage log 按 run_tag 隔离。子命令 `status/stop/preflight`。 |

## 二、SWE-bench 4 组 · 分批启动建议

内存紧 + deepseek 1213 未收口 ⇒ **不建议 5 组全开，分 2 批，每批 2 组**（用户口径一致）。

| 批次 | 组（模型） | 端口 | run_tag | 理由 |
|:--|:--|:--|:--|:--|
| **Batch 1**（先跑） | glm-5.2 | 9130 | `1214_glm526x500` | `/cloud` upstream，相对稳 |
| | kimi-k2.6-cloud | 9120 | `1214_kimik266x500` | `/cloud` upstream，相对稳 |
| **Batch 2**（错峰） | qwen3.8-27b | 9110 | `1214_qwen3827b6x500` | `/v1` upstream |
| | deepseek-v4-flash | 9140 | `1214_deepseekv4flash6x500` | **429 历史最重，放最后**，`PREDICT_WORKERS=4` 试水 |

补充说明：
- predict 阶段内存占用极小（driver ~30MB / proxy ~35MB / bun 进程，单组 6 臂合计 <2GB），主要内存压力来自后续 eval 阶段 docker 容器（mem128g 护栏）⇒ **应避免多组同时进入 eval 阶段**，错峰排 eval。
- deepseek-v4-flash 与 deepseek 1213 不同 key 不同 upstream，但共享 gateway 带宽，仍建议最后/单独错峰。
- 每批启动后先 canary 观察（每臂 1 题）确认无回退/无 429 放量。

## 三、TerminalBench 2.1 组（6×82）· 启动方案 + 阻塞

TerminalBench **不走 `run_verified_full.py`**，是 **docker/trial 评测框架**：每题在 docker 内跑，trial 产出 `result.json`（`verifier_result.rewards.reward`）判分；任务形态 `task_name__suffix`（如 `atrx-vep-crispr__YmQdap5`）。

### 已核实
- 旧 7×89 流程：jobs 落 `/tmp/tb_7x89`，agent 适配器 `harness/terminalbench/agents/*.py`（cline/codex/opencode/pi/hermes/claude-code/dsh），模型接 agi-gateway。
- `run/harness/terminalbench/` 现有内容 = 10-11 月旧 jobs（`jobs_*`，多为 trial.log），**无** TB 2.1 当前可用的 launch/eval 脚本。

### 🔴 三个阻塞（拍板前必须先解决）

1. **82 题清单未定位**：`terminalbench/` 下没有「TerminalBench 2.1 82 题」的任务清单文件；README 口径是 **89 题**、registry 写 **82 题**，两者不一致。需确认 82 题的确切清单与落盘位置。
2. **「6 臂」定义未定**：TB 用的是 7 个 coding-agent harness（cline/codex/opencode/pi/hermes/claude-code/dsh），**不是** SWE-bench 的 zhulong/policy/qiming 6 臂。`6×82` 的「6 臂」是哪 6 个 harness + 是否都用 doubao-pro，需用户明确。
3. **launch/eval 脚本未落地**：当前 repo 没有 TB 2.1 的 launch/eval 脚本（旧 `/tmp/tb_7x89` + harbor 框架不在 repo）。

### 建议下一步（等用户拍板后执行）
1. 用户确认：82 题清单位置 + 6 臂定义（哪 6 个 harness）。
2. harness 据此写 `launch_terminalbench_6x82.sh`（复用 launch_swebench 的 key 读取 + gw_proxy 模式，driver 换成 TB docker trial 框架）+ 对应 eval 脚本。
3. 端口 9150-9155 已预留，run_tag `1214_doubao_tb6x82`。

## 四、本轮动作（已完成）

- ✅ 读框架：`experiment_registry.json` + `launch_swebench_6x500_any_model.sh` + `model_keys.json`。
- ✅ 确认 deepseek 1213 在跑，**未停**。
- ✅ 评估 terminalbench 流程，识别 3 个阻塞。
- ✅ 本轮**未擅自启动任何组**（避免内存/端口冲突）。

> 待用户拍板：①SWE-bench 分批是否按上述 Batch1/2；②TB 三阻塞的答案。拍板后 harness 再实际启动。
