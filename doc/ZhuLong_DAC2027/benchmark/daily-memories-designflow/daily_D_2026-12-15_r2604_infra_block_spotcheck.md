# daily D 2026-12-15 r2604 — infra-block 心跳轮 + §4.4 spot-check IddMeasPostProcess-001

## 环境
- .75 infra-block r143: eda_flow open_session timeout(600s) talking to sandbox @ :8670, EDA sandbox 后端 wedge. 铁律 2 记 infra, 非能力结论. 自 r2462 起持续.
- P0 forge-fix: GET /api/fixing HTTP 200 返 cases=[], shard D=0 P0 维持 clear(自 r2449 起持续).

## 本轮产出 (infra-block 下纯本地 offline)
§4.4 offline spot-check + metadata-fix: **IddMeasPostProcess-001** (waveform, judge_layers=[L1])

### spot-check ROBUST
- **negative_selftest GREEN**: 4 neg 全 FAIL distinct
  - empty_shell.py  -> fail c,d,e,f,g,h,i,j,k,l  (§4.9a empty shell)
  - print_only.py   -> fail c,d,e,f,g,h,i,j,k,l  (§4.9b print expected)
  - hardcode_a.py   -> fail d,e,f,h,i,j          (anti-hardcode, A hit keys 错 B)
  - all_rest.py     -> fail d,e,f,h,i,j          (§4.9c core filtering removed)
- **REF check() PASS True**: reference idd_post_process_ref.py 跑 check() 12/12 全 PASS, return True
- **§4.9 三假全 FAIL** (均非 return True): empty_shell=§4.9a / print_only=§4.9b / all_rest=§4.9c
- **anti-hardcode A∩B 结构性不相交**: A=assets/inputs_A wv_idd_meas_result_A.csv (visible) vs B=hidden embedded literal in check.py (SUT-invisible), 不同数据集; hardcode_a 硬编码 A hit keys 被 cond d/e/f 击穿(B hit set 0≠expected 5)

### metadata-fix (只增不减, check.py 零改)
- k_check: None -> 12  (check.py 12 个 @cond: a..l)
- k_rationale: None -> 12  (test_rationale 12 markers ①..⑫)
- k_check==k_rationale==12 对齐
- check_sha256: None -> b77fd519dc53ef64002bd78b0ebc271ae76f27585bbc7b2b087f797d5bb4e857
- check_size: None -> 19679
- test_sha256: None -> b77fd519...  (test field == check.py, 无 drift)
- judge_layers=[L1] (已存, 未改)
- test_rationale 12 markers 已存对齐 check.py cond a-l, 未改

### 框架自验
- SKIP_RUN=1 run_one.sh IddMeasPostProcess-001 --shard D: case 找到(case 用短 task_id 约定, id/case_id/task_id_full 均全名, 非 defect), workdir clean (no check.py/reference/hidden), leak 自检通过. verdict=FAIL 仅因 SKIP_RUN=1 cline 未产出 submit.zip, 非判分失败.

## 纪律
- check.py 断言零改 (只填 metadata, 不改返回值/断言/阈值)
- test field / test_rationale 未改
- 不碰别 shard 文件, 不 git add -A, 不碰 jsonl

## 闭环
- WAITING: 0 (infra-block, 无外部阻塞)
- 详见 git r2604
