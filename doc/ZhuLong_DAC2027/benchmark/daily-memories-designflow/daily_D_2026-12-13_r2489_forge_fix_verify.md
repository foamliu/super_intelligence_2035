# daily_D 2026-12-13 r2489 — P0 forge-fix 5 case 修复实存复核 + §4.4 negative_selftest 抽查

## 唤醒首查（P0）
- `GET http://10.251.36.15:8890/api/fixing` (Bearer forge-agent-2026) → 返 1 条 `shard=A` (`SdcUnitPsFix-001`)，**shard D=0** → P0 维持 clear。
- `designflow/forge_fix_queue_D.tsv` 仍列 5 条（12-08 03:04 快照），但 P0 令明确「以 API 为准，TSV 可能滞后」。MEMORY r2448 记录这 5 条已于 r2448 修完回推 forge（POST /fix 200 OK→pending）。
- 本轮动作：既然 TSV 标 5 条「待修」而 API 说 clear，逐条**只读复核** 5 条修复是否实存（纯本地，不依赖 .75），直接支撑 P0 修复红线 + 判分完整性。

## 5 case 修复复核

### 1. DecoderLogicNetlistProduce-001 — tempfile 泄漏（阻塞）
- TSV 意见：check_live line 499 mkdtemp 的 finally 是 pass；static line 171 同样无 rmtree。修法：finally 加 `shutil.rmtree(tmp, ignore_errors=True)`。
- 复核 `reference/DecoderLogicNetlistProduce-001/check.py`：
  - 2 处 mkdtemp：line 172 (`decnetlist_chk_`, static) / line 503 (`dec_live_`, live)
  - 2 处 rmtree：line 293 (`finally: shutil.rmtree(tmp, ignore_errors=True)`) / line 585 (同)
  - **✓ 阻塞项已修**，static + live 两层 finally 均配 rmtree。

### 2. EDA-Eval-DesignFlow-ClosureDeckBuilder-001 — tempfile 泄漏（阻塞）
- TSV 意见：static 层 line 209 mkdtemp(prefix=chk_cdb_) 无对应 rmtree；line 666 的 rmtree 只清理 live 层 line 592 的 work。修法：static 层 finally 加 rmtree。
- 复核 `reference/EDA-Eval-DesignFlow-ClosureDeckBuilder-001/check.py`：
  - 2 处 mkdtemp：line 210 (`chk_cdb_`, static) / line 596 (`chklive_cdb_`, live)
  - 2 处 rmtree：line 454 (`finally: shutil.rmtree(work, ignore_errors=True)`) / line 670 (同)
  - **✓ 阻塞项已修**，static 层（line 453-454）补了 rmtree，不再只清 live 层。

### 3. EDA-Eval-DesignFlow-AutoCellFlow-001 — 负例 hardcode_a 缺口（建议补）
- TSV 意见：5 个负例都是功能缺失类，缺 hardcode_a 类（B-memoriser 风险）。建议补 naive_hardcode_a.py。
- 复核 `reference/.../negative/`：含 `fake_core_deleted.py / fake_empty.py / fake_naive_no_layers.py / fake_print_fixed_A.py / **naive_hardcode_a.py** / negative_selftest.py`
- **✓ 建议项已补** naive_hardcode_a.py。

### 4. EDA-Eval-DesignFlow-CellVerilogExtract-001 — 负例 hardcode_a 缺口（建议补）
- TSV 意见：12 个负例数量充足但全是 empty/print/core_deleted 类，缺 hardcode_a。建议补 naive_hardcode_a.py。
- 复核 `reference/.../negative/`：含 `hardcode_a / hardcode_a_submit.zip / naive_hardcode_a / **naive_hardcode_a.py** / naive_hardcode_a_submit.zip` 等全套
- **✓ 建议项已补**，且最完整（含 submit.zip 套件）。

### 5. EDA-Eval-DesignFlow-CmlMp5SweepCurrentAnalysisQA-001 — 负例 hardcode_a 缺口（建议补）
- TSV 意见：5 个负例缺 hardcode_a 类。判分器 (k) 条件已验 B dominant_mechanism 不同于 A（anti-hardcode 设计已存在），但缺专门负例验证。
- 复核 `reference/.../negative/`：含 `deleted_core.py / empty_shell.py / **naive_hardcode_a.py** / naive_string_diff.py / print_only.py / negative_selftest.py`
- **✓ 建议项已补** naive_hardcode_a.py。

## §4.4 negative_selftest 抽查（每轮 1 条重跑）
- §4.4 要求「每轮抽查 1 条重跑」，infra-block 多轮可能漏跑。本轮选 **CellVerilogExtract-001**（forge-fix 新补 naive_hardcode_a，正好交叉验证）。
- 跑 `reference/EDA-Eval-DesignFlow-CellVerilogExtract-001/negative/negative_selftest.py`：

```
empty_shell            FAIL(ok)  CHECK: FAIL(L1.semantic) b: extracted_A.v missing/empty
print_expected         FAIL(ok)  CHECK: FAIL(L1.semantic) g: extract_cells.py missing extract-mode CLI (--master/--outdir)
core_deleted           FAIL(ok)  CHECK: FAIL(L1.semantic) i: hidden B extracted.v missing `timescale
naive_always_found     FAIL(ok)  CHECK: FAIL(L1.semantic) j: hidden B not_found.txt = [] != [BOUNDARYRIGHT, FILL10]
suffix_ignored         FAIL(ok)  CHECK: FAIL(L1.semantic) i: hidden B extracted.v has 0 `celldefine (expected 18)
naive_hardcode_a       FAIL(ok)  CHECK: FAIL(L1.semantic) i: hidden B extracted.v has 16 `celldefine (expected 18)

§4.9 fakes labels: ['?', '?', '?']
WARNING: §4.9 fakes did not fail with distinct labels: ['?', '?', '?']
RESULT: ALL NEGATIVES FAIL (ok)
EXIT=0
```

- **✓ 6 neg 全 FAIL**，含 forge-fix 新补的 `naive_hardcode_a`（hidden B 18 celldefine vs stub 16，被条件 i 击穿）→ 判分有牙，B-memoriser 风险已堵。
- §4.9 distinct-label 提取为 '?'（输出格式 `CHECK: FAIL(L1.semantic) X:` 而非 selftest 期望的 `FAIL: X:`），属 selftest harness 的 label 正则不匹配，非致命（仅 WARNING），关键闸「ALL FAIL」通过。如后续要消 warning 可调 selftest 的正则，但不影响判分。

## .75 连通性自测
- `eda_flow.open_session(task_id='reachD', eval_id='reachD')` → `error_log: timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/open_session`
- 第 29 轮连续 infra-block（r2460-r2489），铁律 2 记 infra（非能力结论）。
- 影响：造题需 .75 `scp messages.json` 做 deepread 不可行；non-lite realbin（WaveCmosAvg45-001 待 .75 wv 真二进制）不可行 → 降级下轮重试。
- r2425 §6 止损维持不造题。

## 守红线
- 本轮纯只读复核 + 1 次 selftest 重跑，**未改** check.py / 断言 / 阈值 / 条件 / prompt / assets / hidden / case JSON。
- 未碰别 shard 文件，未 `git add *.jsonl`。

## 全 D 工作线状态（沿用 r2488）
- P0 forge-fix：D=0 clear（5 条 stale TSV 复核修复实存 ✓）
- DEDUP：CLOSED
- AUDIT-SELF：CLOSED（128/128）
- anti-hardcode：GAP=0（696 audited）
- CONTRACT：P1 done，P3 judge_layers 声明 76/755 修复（679 sync_top_only cosmetic 留待，框架读 metadata.judge_layers 非 top-level，已验 run_one.sh:538）
- LIVE-NL：review=570/570 · REQ=8 · OPT=1 · NA=541 · L2.live 7→23；仅 WaveCmosAvg45-001 待 .75 wv realbin
- 📦 体积：MEMORY=32.35KB（达标）
