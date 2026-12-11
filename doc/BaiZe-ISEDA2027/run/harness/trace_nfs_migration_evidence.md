# trace 落盘迁出 /dev/shm → NFS 持久盘 · 证据

> 用户令 2026-12-11：「以后不要把 trace 放在 /dev/shm，可以放在 /nas_inference/app.e0031982 下」
> 本文件 = 机器证据（不进 `reports/`）。结论编号 [E1]…[En]。

## 一、根因（为何会丢 trace）

- qiming 的 `QIMING_HOME_ROOT`（transcript.json / session.log / meta.json 所在）默认指向
  `/dev/shm/qiming_arm9_sessions`（tmpfs，重启/回收即丢）。
- 更致命：`run_qiming_predict.py` 的 `predict_one` 在读完 meta 后执行 `shutil.rmtree(qiming_home)`，
  把本 case 的 session trace **主动删除**。二者叠加 ⇒ 10×100 的 qiming trace 丢 99/100。
- cline/zhulong 的 per-instance session data（`--data-dir`，含 `*.messages.json`）默认落在
  `DATA_DIRS = /dev/shm/harness_verified_full{tag}/cline_data`，同样 tmpfs，易丢。

## 二、改动（file:line → commit 见 git log）

| 文件 | 行 | 前 | 后 |
|:--|:--|:--|:--|
| `run_qiming_predict.py` | 33 | `QIMING_HOME_ROOT=/dev/shm/qiming_arm9_sessions` | `/nas_inference/app.e0031982/harness_traces/qiming_arm9_sessions` |
| `run_qiming_predict.py` | 110-114 | `saved=Path("/dev/shm")/qiming_cfg_*.json` | `QIMING_HOME_ROOT.parent/"tmp"/qiming_cfg_*.json`（NFS） |
| `run_qiming_predict.py` | 313-317 | `shutil.rmtree(qiming_home)` | **删除**（保留 trace，落 NFS） |
| `swebench_verified_full/run_verified_full.py` | 66-67 | `DATA_DIRS=/dev/shm/.../cline_data` | `/nas_inference/app.e0031982/harness_traces/cline_data{tag}` |

**口径（对齐用户令第 4 条）**：git workdir（`WORKDIRS` / `QIMING_WORKDIRS`）**仍留在 /dev/shm**
（tmpfs 快、避免 NFS+git 问题，且可 re-clone）；**只有 trace/session/中间产物迁 NFS**。

## 三、验证（每条可复现）

**[E1] qiming 真实 case（canary）**：`django__django-11099`，model=doubao-seed-2.0-pro-cloud，
gw_proxy:9100，wall=38.6s rc=0 patch=901B tok_in=22873。复现命令：
```bash
cd doc/BaiZe-ISEDA2027/run/harness
HARNESS_MODEL=doubao-seed-2.0-pro-cloud GW_PROXY_PORT=9100 \
  nice -n 19 python3 run_qiming_predict.py --canary django__django-11099 \
  --out-dir /tmp/opencode/qiming_verify_out --timeout 600
```
trace 落盘（NFS）：
```
/nas_inference/app.e0031982/harness_traces/qiming_arm9_sessions/django__django-11099/sessions/20261211-092746-7ee401/
  ├─ transcript.json   ✓
  ├─ meta.json         ✓
  └─ session.log       ✓
```
workdir（`/dev/shm/.../workdirs/django_django`）内**无 transcript/session.log/meta.json 残留**
（仅 git checkout + 一个 qiming.json 配置，非 trace）。

**[E2] DATA_DIRS 解析到 NFS**：
```bash
python3 -c "import sys; sys.path.insert(0,'swebench_verified_full'); import run_verified_full as rv; print(rv.DATA_DIRS)"
# → /nas_inference/app.e0031982/harness_traces/cline_data
```

**[E3] cline/zhulong data-dir 可播种到 NFS**（`_seed_cline_data_dir` 复制 globalState/secrets/settings）：
```bash
python3 -c "import run_single as rs; rs._seed_cline_data_dir('/nas_inference/app.e0031982/harness_traces/cline_data/_seedtest'); print(...)"
# globalState.json=True secrets.json=True settings dir=True
```

## 四、遗留观察（非本令范围，供参考）

- policy audit 证据 `policy_audit.ndjson` 仍写在 `/tmp/cline_policy_*/`（`run_single.py:156`），
  非 /dev/shm，但 `/tmp` 亦非持久盘；若需长期留档可后续一并迁 NFS（本令未点名，未改）。
- 历史脚本 `run_pilot_batch.py:25` / `run_serial_kimi.py:18` 的 `WORKDIRS=/dev/shm/harness_work/workdirs`
  是 git workdir（非 session），按用户令第 4 条可留 /dev/shm；二者不在当前 doubao 10×100 管线，未改。
