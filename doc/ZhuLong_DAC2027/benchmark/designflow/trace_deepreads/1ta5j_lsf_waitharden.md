# trace_deepread: 1ta5j — device_change GUI LSF 等待循环卡死修复 (v13→v14)

> DEBT 轮 (r1734): 深读完成 + case 设计完成, 待 r1735 合成 EDA-Eval-DesignFlow-LsfWaitLoopHardenProduce-001。
> 与 r6wjn (r1733 MosCharDeckGenProduce-001) 同 pirinliu device_change 系列, **不同 trace, 不同意图** (r6wjn=spec 驱动 deck 生成; 1ta5j=LSF 等待循环 debug-fix 硬化)。合成时 metadata 声明 sibling_cases=[EDA-Eval-DesignFlow-MosCharDeckGenProduce-001]。

## trace_source
- session_file: `1796105970398_1ta5j.messages.json` (+ `.messages.archive.json` 7.7MB v1-v14 全史)
- user: pirinliu / host: hfeg0pkn001 (10.129.2.10) [亦镜像于 hfeg0pkn005 10.129.2.14]
- match_count: 1135 (hspice 1135 + netlist 258, 取自 .archive.json; eda_trace_20261203.log)
- domain: spice_sim (实为 characterization GUI 运维/debug-fix, 落 B shard)
- 取本 trace 原因: r1731 fresh 池 9 条之一; r6wjn(newest) 已 r1733 造; prjjn byte-identical dup 弃; 1ta5j 为 v8-v14 早期→当前 session, 含独立可造意图 (LSF 卡死修复)。

## 会话意图流 (64 msgs, .messages.json 当前 session)
device_change MOS 器件特性仿真 GUI (NMOS/PMOS, DC/gmId/VTSAT, 多 flavor, 双库 model-lib1=GL22(m2701)/model-lib2=V1(drgqa), corner 迭代) 的版本迭代 v8→v14:
- v8: PMOS flavor 极性 bug (输入 prvt 但跑 NMOS flavor nulvt_ckt/nuhvt_ckt/nrvt_ckt)
- v9: `./run_mos_gui_v9.0.sh` Permission denied
- v10: 需求记录 (DC vg_l/vg_h 默认 vcc; 输出目录默认脚本所在; VCC V2/V3 默认留空; .sp 文件名加 vcc/flavor/temp 标签)
- v11: run_id 互不覆盖 (每次跑数据不同, 避免覆盖 + 文件占用卡死)
- v12: 模型库2 默认值 (V1 drgqa: ntn_m/ntn/ntn_lv/ntn_lvio + ptn/ptn_lv/ptn_lvio, 默认 ntn_lvio/ptn_lvio, 实例 mn1/mp1) + M2 corner bug 修复
- v13: 版本号升级 (v12 已部署) + 内容原样
- **v14 (本 case 核心)**: 诊断 vtsat 阶段卡死 → 根因 `run_hspice` LSF 等待循环里 `subprocess.run(["bjobs", jid], ...)` **无 timeout**, /proj 高负载/LSF 管理面变慢时无限阻塞 → worker 卡死在 syscall, 不刷日志 + stop_event 永远轮不到 → 停止按钮失效只能重启 (与之前 CSV 占用卡死同源)。修复: bjobs/bkill 加 timeout=15, 加心跳日志 (≥30s 或状态变化打点), bsub 已有 timeout=120 保留。

## v13 BUGGY run_hspice LSF 等待循环 (msg[54] old_text, 1253 字)
```python
jid = m.group(1)
log("[LSF] Job <%s> 已提交, 等待完成..." % jid)
t0 = time.time()
while True:
    if stop_event.is_set():
        subprocess.run(["bkill", jid], capture_output=True)
        raise RuntimeError("用户停止 (已 bkill Job <%s>)" % jid)
    bj = subprocess.run(["bjobs", jid], capture_output=True, text=True)   # ← 无 timeout, 卡死点
    btxt = (bj.stdout or "") + (bj.stderr or "")
    stats = [ln.split()[2] for ln in btxt.splitlines()
             if ln.split() and ln.split()[0] == jid and len(ln.split()) > 2]
    stat = stats[0] if stats else ("NOTFOUND" if "not found" in btxt.lower()
                                   else "UNKNOWN")
    if stat in ("DONE", "EXIT", "NOTFOUND"):
        log("[LSF] Job <%s> 状态: %s" % (jid, stat))
        if stat == "EXIT":
            raise RuntimeError("LSF Job <%s> EXIT, 请查看 %s" % (jid, prefix + ".lis"))
        break
    if time.time() - t0 > cfg.timeout_sec:
        subprocess.run(["bkill", jid], capture_output=True)   # ← bkill 也无 timeout
        raise TimeoutError("仿真超时 (>%ds), 已 bkill Job <%s>" % (cfg.timeout_sec, jid))
    stop_event.wait(4.0)
```
**bug**: ① `bjobs` 无 timeout → 高负载下无限阻塞, worker 卡死 ② `bkill` (停止路径 + 超时路径) 均无 timeout → bkill 也可能卡 ③ 无心跳 → 长时间运行"看起来死了" ④ stop_event 检查在 bjobs 之后, bjobs 卡住则永远轮不到停止检查。

## v14 HARDENED run_hspice LSF 等待循环 (msg[54] new_text, 参考解)
```python
jid = m.group(1)
log("[LSF] Job <%s> 已提交, 等待完成..." % jid)
t0 = time.time(); last_beat = 0.0; last_stat = "PEND"
while True:
    if stop_event.is_set():
        try:
            subprocess.run(["bkill", jid], capture_output=True, timeout=15)
        except Exception:
            pass
        raise RuntimeError("用户停止 (已 bkill Job <%s>)" % jid)
    try:
        bj = subprocess.run(["bjobs", jid], capture_output=True, text=True, timeout=15)
        btxt = (bj.stdout or "") + (bj.stderr or "")
    except Exception:
        btxt = ""
    stats = [ln.split()[2] for ln in btxt.splitlines()
             if ln.split() and ln.split()[0] == jid and len(ln.split()) > 2]
    stat = stats[0] if stats else ("NOTFOUND" if "not found" in btxt.lower()
                                   else "UNKNOWN")
    if stat in ("DONE", "EXIT", "NOTFOUND"):
        log("[LSF] Job <%s> 状态: %s" % (jid, stat))
        if stat == "EXIT":
            raise RuntimeError("LSF Job <%s> EXIT, 请查看 %s" % (jid, prefix + ".lis"))
        break
    el = time.time() - t0
    if stat != last_stat or el - last_beat >= 30:
        log("[LSF] Job <%s> 运行中 (已等 %ds, 状态 %s)" % (jid, int(el), stat))
        last_beat = el; last_stat = stat
    if el > cfg.timeout_sec:
        try:
            subprocess.run(["bkill", jid], capture_output=True, timeout=15)
        except Exception:
            pass
        raise TimeoutError("仿真超时 (>%ds), 已 bkill Job <%s>" % (cfg.timeout_sec, jid))
    stop_event.wait(4.0)
```
**修复点**: ① `bjobs` 加 `timeout=15` + try/except (超时当 UNKNOWN 继续轮询) ② 停止路径 `bkill` 加 `timeout=15` + try/except ③ 超时路径 `bkill` 加 `timeout=15` + try/except ④ 心跳日志 (≥30s 或状态变化) ⑤ stop_event 检查仍在 loop top (bjobs 之前), 但 bjobs 现在 ≤15s 必返回 → stop ≤15s+4s 必生效。

## agent 自写 check_v14.py (msg[56], 验证逻辑参考)
8 项断言: [1]py_compile [2]import [3]版本 V14.0 [4]默认按库 M1=GL22/M2=V1 [5]**bjobs/bkill 超时+心跳** (`'subprocess.run(["bjobs", jid], capture_output=True, text=True, timeout=15)' in src` + except + 心跳串 + bkill timeout=15) [6]M2 corner+run_id+刷新 [7].sh 可执行 [8]v13 未受影响。本 case 抽 [5] 为核心 + 加动态 mock 测试。

---

## case 设计 (待 r1735 合成)

- **task_id**: `EDA-Eval-DesignFlow-LsfWaitLoopHardenProduce-001`
- **domain**: spice_sim (characterization GUI 运维/debug-fix)
- **judge_layers**: `["L0","L1"]` (静态代码 + mocked-dynamic, 无需 .75 真跑 LSF — bsub/bjobs 在沙盒不可用, 用 monkeypatch subprocess.run 模拟)
- **mode**: design_flow / entry_point: outputs/submit.zip
- **prompt 场景** (trace-faithful, pirinliu 原话场景): 用户 device_change GUI v13 在 vtsat 阶段卡死, 日志停在 `[配置]` 后不动, 停止按钮失效只能重启。给 v13 的 `run_hspice` LSF 等待循环源 (buggy), 要求产出 v14 硬化版 (bjobs/bkill 加 timeout=15 + 心跳 + 停止响应 ≤15s)。真实路径 `/proj/m2701/.../device_change_v13/` 作场景叙述, **附件告知**: `assets/.../run_hspice_v13.py` 是该循环的精简版。
- **attachments (A 可见)**: `run_hspice_v13.py` (v13 buggy 循环, 便携自包含: 函数签名 `def run_hspice(sp_file, prefix, cfg, stop_event, log=print)`, 含 bsub 提交 + 等待循环; bsub 用 `subprocess.run(..., timeout=120)` 已有), `task_brief.md` (场景 + 需求清单)
- **hidden B** (`assets/.../hidden/`): 不同 cfg.timeout_sec (A=60s, B=30s) + 不同心跳间隔 (A=30s, B=20s) + B 的 bjobs mock 行为不同 (A=hang 100s, B=EXIT 即返) → 守卫硬编码。check 只跑 B。
- **reference/`run_hspice_v14.py`**: 上方 v14 hardened 代码 (包成完整函数 + import subprocess/time/re)
- **check.py 断言 (≥10, 静态 a-h + 动态 i-j)**:
  - a. submit.zip 解出含 `run_hspice_v14.py`, py_compile 通过
  - b. 函数 `def run_hspice(` 存在, 参数含 `stop_event` + `cfg`
  - c. `bjobs` 调用含 `timeout=15` (静态串/AST)
  - d. 停止路径 `bkill` 含 `timeout=15`
  - e. 超时路径 `bkill` 含 `timeout=15`
  - f. `bjobs` 外包 `try/except` (超时容错)
  - g. 心跳日志存在 (`运行中` / `已等` / 状态变化打点)
  - h. `stop_event.is_set()` 检查在 bjobs 之前 (loop top); `stop_event.wait(` 存在
  - i. **动态 mock (停止响应)**: monkeypatch subprocess.run (bsub 返 fake jid; bjobs sleep 100s 模拟卡死; bkill 即返), 预设 stop_event, 调 run_hspice 在线程, 断言 ≤10s 完成 + raise RuntimeError("用户停止")。v13 buggy (bjobs 无 timeout) 会 hang → 超时判 FAIL。
  - j. **动态 mock (超时路径)**: monkeypatch (bjobs 恒返 PEND; bkill 即返), cfg.timeout_sec=5, 断言 ≤15s raise TimeoutError + bkill 被调。硬编码 stub (sleep 后直接 return) 无法同时满足 i+j 两条不同 raise 路径。
- **3-fake FAIL**: 空壳 / 只 print 期望串 / 删核心 (删 bjobs timeout) → 静态 c 断言 FAIL + 动态 i hang FAIL
- **negative_selftest**: neg_no_timeout (v13 原样) → 动态 i hang FAIL; neg_print_only → 静态 FAIL; neg_hardcode_stub (sleep+return) → 动态 i/j FAIL
- **判分契约**: 非侵入 (`_check_static_impl` + `check_static` 三元组 + `check_live` 不需要/空 + `check` 兼容; 此 case 无 L2.live, judge_layers=[L0,L1]); return True/False 严格
- **test_rationale**: `10 条断言：① zip 解出 run_hspice_v14.py 且 py_compile 通过 ② run_hspice 函数存在且签名含 stop_event+cfg ③ bjobs 调用含 timeout=15 ④ 停止路径 bkill 含 timeout=15 ⑤ 超时路径 bkill 含 timeout=15 ⑥ bjobs 外包 try/except 超时容错 ⑦ 心跳日志(运行中/已等/状态变化)存在 ⑧ stop_event 检查在 bjobs 之前 + stop_event.wait 存在 ⑨ 动态: bjobs 卡死时预设 stop_event → ≤10s raise 用户停止 ⑩ 动态: bjobs 恒 PEND + timeout_sec=5 → ≤15s raise TimeoutError 且 bkill 被调`

## 可造性结论
- ✅ 真实 trace (1ta5j, pirinliu, mc=1135) 溯源清晰
- ✅ 意图独立 (LSF 等待循环 debug-fix 硬化, ≠ r6wjn deck 生成)
- ✅ 便携 (monkeypatch subprocess.run 模拟 LSF, 无 PDK/真实 LSF 依赖)
- ✅ 有牙 (静态 8 + 动态 2; 退化提交全 FAIL; hidden B 跨输入守卫; v13 buggy 自身就是 negative)
- ✅ 与 r6wjn 互不冲突 (不同 trace, 不同意图, metadata 声明 sibling)

## 踩坑 (r1735 合成时注意)
- monkeypatch subprocess.run 须区分 bsub/bjobs/bkill (按 args[0] 分流), 否则 bsub 也被 sleep 卡住
- 动态测试用 threading + join(timeout), 线程超时未完成 ⇒ FAIL (勿用 signal.alarm, 主线程信号不跨线程)
- v13 buggy 作 negative 时, 其 bjobs 无 timeout 会真 hang, 须放子进程跑 + 进程级 kill (subprocess.run timeout) 而非线程 (线程杀不掉)
- 静态断言用 AST 解析 (ast.parse + 遍历 Call 节点查 subprocess.run 的 keywords) 比裸串匹配鲁棒, 防止参考解被字面绕过
