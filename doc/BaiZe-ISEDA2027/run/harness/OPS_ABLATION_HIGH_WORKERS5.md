# OPS · ablation thinking=high 提速到 5 并发（repo 轮转补丁）

> 决策来源：2026-12-03 用户「harness 可以支持最多 8 并发，high 可以开 5 并发以加快评测速度」→ 方案 A。
> 适用：5 臂 thinking 消融（`launch_ablation_v3_fixed.sh` 起的那一轮），**只动 high 一臂**。
> 目标收益：high 臂剩余 ~322 题从 ≈34h 压到 ≈8–10h。

---

## 0. 为什么不是「改个 `--workers 5` 就完事」

`run_verified_full.py` 的两条硬事实：

1. **workdir 是 per-repo**（`WORKDIRS/harness/<owner>_<repo>`，L471），`_worker` 把 **整个 `predict_one`（含最长 1800s agent 跑 + 重试）** 包在 `_get_repo_lock(repo)` 里（L469）。
2. **pending 顺序 = ids 文件原序**（`load_ids` 直接 `read_text().split()`），而 SWE-bench 的 `instance_id` 形如 `owner__repo-1234`，**按 repo 聚簇**。

⇒ 5 个线程同时抓相邻的 5 条题 = **同一个 repo**，4 个堵在 repo 锁上。**实测等价并发 ≈ 1**。
补丁 `interleave_by_repo()` 把 pending 按 repo **轮转打散**（同一 repo 内相对顺序不变，大 repo 优先），让 5 线程落在 5 个不同 repo 上。

理论加速（单题时长视为相等）：
```
makespan ≈ max( max_repo_剩余题数 , ceil(总剩余/5) )        speedup ≈ 总剩余 / makespan
```
（尾部不可避免会退化到 1 并发：只剩一个 repo 时无法并行。）

---

## 1. 前置验证（5 分钟，不做完不许切）

### 1.1 确认执行副本就是这份代码

```bash
# 在跑 harness 的机器上
ls -l /proc/$(pgrep -f "run_verified_full.py predict" | head -1)/cwd
# 记录 VF_DIR：脚本里 VF_DIR=$HERE/swebench_verified_full，HERE=launch 脚本所在目录
sha256sum "$VF_DIR/run_verified_full.py"
```
与本地/仓库版本对比：**sha256 不一致 ⇒ 先确认哪一份在执行**，补丁要打在**实际执行的那一份**上。

### 1.2 gw_proxy（9096）是否为线程化（否则 5 并发只是排队）

```bash
# 两个并发请求；看第二个的 wall 是否≈单个，而不是≈2 倍
time curl -s -o /dev/null -X POST http://127.0.0.1:9096/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{"model":"doubao-seed-2.0-pro-cloud","max_tokens":64,"messages":[{"role":"user","content":"count 1..20"}]}' &
time curl -s -o /dev/null -X POST http://127.0.0.1:9096/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{"model":"doubao-seed-2.0-pro-cloud","max_tokens":64,"messages":[{"role":"user","content":"count 21..40"}]}' &
wait
```
- 两请求 wall ≈ 单请求 wall ⇒ 线程化（可以开 5）。
- 第二个 wall ≈ 2× 第一个 ⇒ **单线程 proxy**，开了也没用，**到此停止**，报 infra。

### 1.3 确认 high 臂当前 PID 与进度

```bash
for p in $(pgrep -f "run_verified_full.py predict"); do
  echo "$p  $(tr '\0' '\n' < /proc/$p/environ | grep -m1 '^WORKDIR_TAG=')"
done
# 期望：high 臂 = WORKDIR_TAG=_ablate_high_run1
```

---

## 2. 打补丁

补丁：`run/harness/patch_workers5_repo_interleave.diff`（36 行，只加 `interleave_by_repo()` + `phase_predict` 里 `parallel` 分支调用一次）。
自测：`run/harness/test_interleave_by_repo.py`。

```bash
cd <执行副本的 run/harness 目录>
git apply --check patch_workers5_repo_interleave.diff   # dry-run
git apply         patch_workers5_repo_interleave.diff
python3 -c "import ast;ast.parse(open('swebench_verified_full/run_verified_full.py').read());print('SYNTAX OK')"
python3 test_interleave_by_repo.py                       # 期望 ALL GREEN
```

> 执行副本不是 git 仓库时：`patch -p1 < patch_workers5_repo_interleave.diff`（仓库根执行），再跑上面两条自检。

---

## 3. 算一下这一轮的真实加速比（切换前）

```bash
VF_DIR=<swebench_verified_full 绝对路径>
python3 - "$VF_DIR" <<'PY'
import json, sys, collections, math, pathlib
vf = pathlib.Path(sys.argv[1])
prog = vf/"reports/progress_eval_zhulong_thinking_high_run1_zhulong.json"
d = json.loads(prog.read_text())
done = {r["instance_id"] for r in d["results"]}
ids = (vf/"verified_500_ids.txt").read_text().split()
inst = {r["instance_id"]: r for r in json.loads((vf/"enriched_500.json").read_text())}
rem = [i for i in ids if i not in done]
c = collections.Counter(inst[i]["repo"] for i in rem)
W = 5
mk = max([c.most_common(1)[0][1]] if c else [0], math.ceil(len(rem)/W))
print(f"remaining={len(rem)} repos={len(c)}")
print("top repos:", c.most_common(6))
print(f"W={W} makespan≈{mk} 题次  speedup≈{round(len(rem)/mk,2)}x")
PY
```

经验值：SWE-bench Verified 最大 repo（django）≈114 题 ⇒ 500 题时 `max(114,100)=114` ⇒ **≈4.4×**；
high 臂 322 题剩余若 django 还剩 70 上下 ⇒ `max(70,65)=70` ⇒ **≈4.6×**。


---

## 4. 切换（只停 high，不动其他 4 臂、不重启任何 proxy）

> 🚫 **不要重跑 `launch_ablation_v3_fixed.sh`**：它会把 5 臂**再起一遍**（重复进程抢同一 workdir）。
> 🚫 **不要 pkill 整个进程组**：5 臂同在一个 shell 的 PGID 里，会连坐。
> 🚫 **不要碰 9093/9094/9095/9097 四个 proxy**。

### 4.1 精确停掉 high 臂

```bash
HIGH_PIDS=$(for p in $(pgrep -f "run_verified_full.py predict"); do
  tr '\0' '\n' < /proc/$p/environ | grep -q '^WORKDIR_TAG=_ablate_high_run1$' && echo $p
done)
echo "high orchestrator pid(s): $HIGH_PIDS"
kill $HIGH_PIDS; sleep 10
ps -p $HIGH_PIDS >/dev/null 2>&1 && kill -9 $HIGH_PIDS
```

### 4.2 清掉 high 臂残留的 cline 子进程（否则新进程与老 agent 抢同一 workdir）

```bash
for p in $(pgrep -f 'cline'); do
  tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -q '_ablate_high_run1' && echo "stale $p" && kill $p
done
sleep 3
# 复核：应无输出
for p in $(pgrep -f 'cline'); do
  tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -q '_ablate_high_run1' && echo "STILL ALIVE $p"
done
```

### 4.3 以 `--workers 5` 重启 high（env 复刻 v3 清单，只改 `PREDICT_WORKERS`）

```bash
cd <run/harness 目录>
VF_DIR=$(pwd)/swebench_verified_full
LOGDIR=$(pwd)/logs_doubao_pro
env \
  ZHULONG_THINKING="high" \
  ZHULONG_RUN="1" \
  GW_PROXY_PORT="9096" \
  GW_USAGE_LOG="/tmp/gw_proxy_usage_high_run1.jsonl" \
  WORKDIR_TAG="_ablate_high_run1" \
  RUN_ID_PREFIX="verified_full_zhulong_thinking_high_run1" \
  PRED_SUBDIR="predictions_zhulong_thinking_high_run1" \
  EVAL_TAG="eval_zhulong_thinking_high_run1_" \
  HARNESS_MODEL="doubao-seed-2.0-pro-cloud" \
  MODEL_SUFFIX="doubao-seed-2.0-pro-cloud" \
  PREDICT_WORKERS="5" \
  PYTHONUNBUFFERED=1 \
  no_proxy="127.0.0.1,localhost,agi-gateway.cxmt.com" \
  NO_PROXY="127.0.0.1,localhost,agi-gateway.cxmt.com" \
  OPENAI_API_KEY="dummy-key-for-proxy" \
  PATH="$HOME/.bun/bin:$PATH" \
  nice -n 19 setsid nohup python3 "$VF_DIR/run_verified_full.py" predict \
    --harness zhulong --workers 5 \
    >> "$LOGDIR/zhulong_thinking_high_run1.log" 2>&1 &
echo "new high PID=$!"
```

- **`WORKDIR_TAG` / `PRED_SUBDIR` / `GW_PROXY_PORT` 必须与原命令逐字相同**：换 workdir ⇒ 12 个 repo 重克隆（吃 /dev/shm）；换 PRED_SUBDIR ⇒ 丢断点、178 题重跑。
- 续跑安全：`is_predicted()` 要求 `zhulong__<iid>.json` 可 `json.loads` 且 patch 非空（L327-336），**半写文件判无效并重跑**。

---

## 5. 切换后 15 分钟判据（任一不过就回滚）

```bash
LOG="$LOGDIR/zhulong_thinking_high_run1.log"
grep -m3 'resume: loaded' "$LOG"      # 断点已加载（应 ≈178）
grep -m6 'interleave:' "$LOG"         # repo 分布行
tail -n 80 "$LOG" | grep -E 'workers=5|-> (patch-produced|no-patch|quota-blocked|infra|timeout)'
```

| 判据 | 阈值 | 说明 |
|:--|:--|:--|
| `workers=5 pending=NNN (parallel)` | 出现 | 并发生效 |
| `interleave: ... over M repos` | M ≥ 5 | repo 摊开 |
| 同时在跑的 `cline` 进程数 | 3–5 | =1 说明锁没解开；>5 说明串了别的臂 |
| `429 / quota` 行 | 0（出现也只降档不致命） | 出现即 AdaptiveConcurrency 自动降 5→2，盯住即可 |
| 单题 wall 中位数 | ≈6 min（与单并发同量级） | 明显变长 ⇒ 上游限流 |
| 其他 3 臂 orchestrator | 各 1 个仍在 | 总并发 ≈ 8，正好顶到 8 上限 |

---

## 6. 回滚（1 分钟）

用第 4.3 的同一条命令，把 `PREDICT_WORKERS` 与 `--workers` 都改回 `1` 即可；进度不丢
（`progress_eval_zhulong_thinking_high_run1_zhulong.json` + `predictions_zhulong_thinking_high_run1/` 都在）。

补丁本身**不需回滚**：`interleave_by_repo()` 只在 `workers > 1` 时触发，`workers=1` 时行为与打补丁前逐字一致。

---

## 7. 收口时必须登记的「口径变更」

写进 `run/MEMORY_HARNESS.md` 与本轮报告，否则跨臂不可比：

1. **high 臂 predict 并发 = 5，其余 4 臂 = 1**；原因 = 收敛提速；补丁 = 按 repo 轮转打散 pending；
2. **eval 不受影响**：`watch_ablation_eval.sh` 仍逐臂串行、`EVAL_MAX_WORKERS=8` + `OMP_NUM_THREADS=8`；
3. ⚠️ **分母口径先定死**：`phase_eval` 只把「有非空 patch」的题送 eval（L507-508），空 patch **静默出局**——
   现在 low 臂是 `310/495=62.6%`（分母 **495 不是 500**）。5 并发一旦打出 429/quota 空 patch，
   分母继续缩水、Pass@1 被系统性抬高。**收口统一 `resolved/500`，`no_patch / quota_blocked / infra` 单列成表。**
4. 若收口前想做「空 patch 修复趟」：predict 结束后对 `quota_blocked / rate_limited / no-patch` 的题用 `--ids-file` 串行重跑一遍，再 eval。
