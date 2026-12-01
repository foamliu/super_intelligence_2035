# eqhgz — RepoUploadAuditProduce-001 deepread

- trace: `1795660888567_eqhgz.messages.json` (wellesc@hfeg0plg17, mc=206, 93% A-domain: verilog:554/netlist:106/lvs:41)
- 路径坑: 该 session 文件在子目录 `/home/wellesc/.cline/data/sessions/1795660888567_eqhgz/1795660888567_eqhgz.messages.json`，不是扁平放在 sessions/ 下。fetch: `ssh hfeg0plg17 'cat /home/wellesc/.cline/data/sessions/1795660888567_eqhgz/1795660888567_eqhgz.messages.json'`。344KB / 177 msgs。
- shard A · domain verification · L1 · B档 synthesized · case_id `RepoUploadAuditProduce-001`。

## 真实任务脉络
wellesc 让 agent 把本地脚本仓库 `/home/wellesc/VerilogLibVerifiy/c_VeriligLibVerifier_Script_1.0` 上传到内网 GitLab `http://10.129.8.11/verilogverification/veriloglibverifiy`。

agent 流水线:
1. `git init` + add 14 个脚本文件并提交（commit）。
2. `git push origin main` → 被 **protected-branch + 禁止 force-push** 规则拦截（remote `main` 受保护、`allow_force_push=false`，本地与远程分叉、非快进，需要 force 但被禁）。
3. 改用 GitLab API 查远程分支 / 保护标志 / commit DAG，走 MR 把本地 14 文件合入 main。
4. 再用 GitLab API 审计本地与远程的 commit DAG 关系（公共祖先 / 领先数）、14/14 文件完整性校验、写权限验证。

## 可复用内核（合成任务）
给定「本地仓库 manifest」+「远程 GitLab 快照」两份 JSON，结构化审计一次 `git push origin <default_branch>` 的结果：
- commit DAG 公共祖先、local_ahead / remote_ahead；
- push verdict: `up-to-date` / `fast-forward` / `force-blocked` / `non-fast-forward`；
- protected-branch force-push 闸门: `force_push_blocked = protected AND not allow_force_push`；
- 本地 HEAD 与远程 default-branch HEAD 的文件级 diff（added/removed/modified/identical）；
- 上传完整性（本地文件是否都已在远程、内容是否一致）。

纯标准库、完全自洽、不需真实 git/GitLab。

## 双输入设计（A 可见 / B 隐藏，全维度不同）
| 维度 | A (force-blocked) | B (fast-forward) |
|---|---|---|
| default_branch | main | master |
| protected | true | false |
| allow_force_push | false | true |
| push_verdict | force-blocked | fast-forward |
| local commit_count | 3 | 5 |
| local_ahead_count | 2 | 4 |
| remote_ahead_count | 1 | 0 |
| added / removed / modified / identical | 2/1/1/1 | 3/0/0/2 |
| local file_count | 4 | 5 |
| remote_branches | 2 (main+dev) | 1 (master) |
| head_branch | main | master |
| common_ancestor | a1...001 (= c0，分叉点) | b2...001 (= remote head，ff 基点) |

A/B 在所有维度均不同 → 反硬编码 B：候选脚本在 A 上必须出 force-blocked（≠ B 的 fast-forward），证明真读输入。

## 判分（check.py，14 条断言 a–n）
独立重算 audit（与 reference repo_audit.py 风格不同）作 ground truth，逐字段比对 B 输出；额外：
- (l) 反硬编码 B：A 上 verdict 必须是 force-blocked；
- (m) 确定性：两次 B 跑字节一致；
- (n) protected 闸门在 A 成立：A 的 force_push_blocked == true。
5 个 negative（empty_zip / print_only / hardcode_b / core_deleted / wrong_verdict）全部 FAIL。

## 交付
- case: `cases/A/RepoUploadAuditProduce-001.json`
- assets: `assets/EDA-Eval-DesignFlow-RepoUploadAuditProduce-001/{local_manifest_A,remote_snapshot_A}.json + task.md + prompt.txt`，hidden: `{local_manifest_B,remote_snapshot_B}.json`
- reference: `reference/EDA-Eval-DesignFlow-RepoUploadAuditProduce-001/{repo_audit.py,check.py,gen.py,oracle_A,oracle_B,negative_selftest,reference_submit.zip}`

covered A: 631 → 632。
