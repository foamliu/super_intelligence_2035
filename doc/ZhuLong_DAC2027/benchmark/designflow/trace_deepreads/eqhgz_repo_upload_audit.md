# trace_deepread: eqhgz — RepoUploadAuditProduce-001

- **session**: `1795660888567_eqhgz.messages.json`
- **user/host**: wellesc @ hfeg0plg17
- **match_count**: 206 (verification domain, kw verilog-heavy)
- **trace_source**: 本地 `/home/wellesc/VerilogLibVerifiy/c_VeriligLibVerifier_Script_1.0` 脚本仓库上传到内网 GitLab `http://10.129.8.11/verilogverification/veriloglibverifiy`

## 用户真实意图（trace-faithful）
wellesc 之前想把本地 VerilogLibVerifier 脚本仓库 push 到 GitLab，`git push origin main` 直接被 protected-branch 的禁止 force-push 规则挡了（remote `main` 受保护、`allow_force_push=false`），最后走 MR 才合进去。事后想要一个**纯标准库**审计脚本：给「本地 manifest」+「远程 GitLab 快照」两份 JSON，判断一次 `git push origin <default_branch>` 的结果（fast-forward / force-blocked / non-fast-forward / up-to-date），算 commit DAG 公共祖先与各自领先数、protected-branch force-push 闸门、本地 HEAD 与远程 default-branch HEAD 的文件级 diff、上传完整性。

## 可复用内核（造题子任务）
"git push 结果审计 + commit DAG 关系 + protected-branch force-push 闸门 + 文件级 diff + 完整性检查" — 纯 stdlib、完全自洽、不需真实 git/GitLab。这是数字验证工程师上传脚本仓库的真实运维痛点（protected-branch 拦截是高频踩坑），属 verification 域 eda_other/运维交叉。

## A/B 设计
- **A (可见, force-blocked 场景)**: 本地 3 commit (a001→a002→a003)，远程 main 受保护禁 force-push head=a004（a001 的子），dev 分支 head=a005。本地 HEAD a003 与远程 main head a004 分叉（公共祖先 a001），protected=true & allow_force_push=false → force-blocked。file_diff: added=[Makefile, docs/README.md], removed=[legacy/old.py], modified=[scripts/verify.py], identical=[scripts/run.sh]。
- **隐藏 B (fast-forward 场景)**: 本地 5 commit (b001→...→b005)，远程 master 不受保护 head=b001（本地的根）。公共祖先 b001，local_ahead=[b002,b003,b004,b005], remote_ahead=[]，is_ff=true → fast-forward。file_diff: added=[config/app.cfg, README.md, tests/test_main.py], removed=[], modified=[], identical=[src/main.py, src/util.py]。A≠B 全维度（DAG 形状/分支保护/push 场景/文件集）。

## 判分（14 断言）
①zip+compile+>100B ②B exit0+out ③B JSON+5顶层键 ④B summary.verdict==fast-forward ⑤B summary 10字段精确 ⑥B common_ancestor==b001 ⑦B local_ahead 4精确 ⑧B remote_ahead [] ⑨B push_verdict+force_push_blocked==False ⑩B file_diff 4 list 精确 ⑪B completeness ⑫anti-hardcode-B: A verdict==force-blocked ⑬determinism 2 runs 字节一致 ⑭A force_push_blocked==True (protected AND not allow)。

## 自验
ref PASS (14/14) + 3 negative (empty/print_only/core_deleted) 全 FAIL + negative_selftest 过 + SKIP_RUN 框架部署干净无泄漏 (workdir 仅 assets A 输入+task.md+prompt, 无 check.py/reference/hidden_B)。

## 1-trace-1-case 互斥
eqhgz 此前无 case，本轮首造，无 sibling 冲突。
