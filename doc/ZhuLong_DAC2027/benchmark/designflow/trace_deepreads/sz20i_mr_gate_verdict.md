# sz20i — MR 门禁 verdict 引擎 (will1xu@hfeg0pkn004)

## 元信息
- session: `1796102055679_sz20i.messages.json` (will1xu@hfeg0pkn004, 316 msgs / 160 user / 156 assist / 641KB)
- match_count: 112 (post-scan fresh from r1862 probe pool on pkn004)
- domain: verification (CI/sim 门禁)
- agent: lead (Act mode)

## 任务背景与意图演进
will1xu 在做一个 **GDDR7 Testbench** 的 CI 门禁：Jenkins Declarative Pipeline 在 GitLab MR 上跑 `vsim -sr gddr7_smoke_test --tool xrun` 做编译+仿真 smoke check。仓库 `git@10.129.8.11:ddvp/git_flow_playground/gddr7_tb_test.git`，工作目录 `/proj/iejoad/V0/workdir/wwxu/gddr7_tb_auto_compile_check`，已有 `.gitlab-ci.yml`（lint-temp / lint-wave / lint-branch 三 stage）+ Jenkinsfile（vsim smoke）。

用户意图链（10 条 user message）：
- U#1: 「这次 pass 了，现在收到 mr trigger 在本地怎么检查这次 mr 的正确性呢？不引入 warning 和 err」→ 想本地复现 MR trigger 的正确性检查
- U#29: 「pipeline 需要通过 mr trigger 带来的信息分析出 source branch / target branch，然后本地测试下这个 merge 行为会不会有 *E *W，仿真是不是 fail，一个 warning 不能有，仿真 fail 也要给 gitlab 这个 project 的 pipeline 一个 x，让这个 mr 不能 merge」→ 明确 MR 强门禁：解析分支 → 模拟 merge → 查 *E/*W + 仿真 → 零警告 → 回写 GitLab 阻止 merge
- U#93: 「应该是 *E *W UVM_ERROR UVM_FATAL UVM_WARNING 都不能有」→ 严格五零口径最终敲定
- U#124/188/198/218/296: 更新分支到 gitlab、e2e 测试、token 在 jenkins、开 e2e、更新 mrgate-e2e-test 分支

## assistant 关键产出
**两条 CI 的门禁体系梳理（msg 4）：**
| Pipeline | 作用 | 检查内容 |
|---|---|---|
| GitLab CI (`.gitlab-ci.yml`) | 代码质量 lint | ① temp 文件(.swp/.log/.bak...) ② waveform 文件(.fsdb/.vcd...) ③ branch 命名(release/* hotfix/* 才能进 main) |
| Jenkins (Jenkinsfile) | 编译+仿真 | `./vsim -sr gddr7_smoke_test --tool xrun` → UVM_ERROR=0 & UVM_FATAL=0 |

**交付 1：`local_mr_check.sh`（msg 8/10，5371 字节）** — 一键本地 MR 正确性检查脚本：
1. 输入：MR 源分支 + 目标分支（默认 developing）
2. git lint：`git merge-base` + `git diff --name-only --diff-filter=ACMRT` 取变更文件，正则查 temp(`\.(swp|swo|swn|swm|swvf|bak|tmp|log|orig|rej)$|(^|/)core$`)+waveform(`\.(fsdb|vcd|shm|dsn|wlf|trn|simvision)$`)
3. branch 命名：仅当 tgt==main 时强制 src 匹配 `^(release|hotfix)/`
4. vsim smoke：`./vsim -sr gddr7_smoke_test --tool xrun --wait -q vqueue3`，等 `work/gddr7_smoke_test/gddr7_smoke_test.log`，grep `UVM_ERROR *: *N` / `UVM_FATAL *: *N` / `UVM_WARNING *: *N`（取 tail -1 最后一次）+ `grep -c 'Simulation complete'`
5. warning 基线：默认允许 baseline 2 个 UVM_WARNING；`--strict-warn` 任何新增都失败
6. 退出码：0=PASS / 1=有 error / 2=新增 warning(strict)

**交付 2：`Jenkinsfile`（msg 34，272 行 MR-gate pipeline）**：
- Stage「MR info」：用 Jenkins GitLab Plugin 注入的 `gitlabSourceBranch`/`gitlabTargetBranch`/`gitlabMergeRequestSourceSha`（manual 回退 params）
- Stage「Simulate merge」：fetch → checkout 目标 → reset --hard origin/目标 → 设 git identity → `git merge --no-commit --no-ff origin/源` → 检测冲突（CONFLICT 有未合并路径 → 直接 FAIL 跳过 vsim / MERGED_OK）
- Stage「vsim smoke (gate)」：在合并后工作树跑 vsim
- 严格五零 verdict（msg 94/96 确认）：`UVM_ERROR==0 && UVM_FATAL==0 && UVM_WARNING==0 && *E==0 && *W==0 && Simulation complete` 全满足才 PASS，任一非 0 → FAIL
- `post.always`：`curl POST /projects/35/statuses/<source_sha>` state=success/failed 回写 GitLab 阻止 merge

**关键发现（msg 85/89）**：真实 PASS log 自带 172 个 `*W`（RNDCNSTW 随机化噪音 134 + FUNTSK 14 + 其它 ~24）+ 2 个 UVM_WARNING（num_channels 未设）。xrun `*E`=0。按严格五零口径当前 MR 会被拦住直到警告清零——正是用户要的效果。

**merge 测试（msg 45-119）**：用真实分支验证：`mrgate-smokefail→developing`=MERGED_OK；`mrgate-conflict-feature→developing`=CONFLICT（正确拦下）；`mrgate-compilefail→developing`=MERGED_OK 但 vsim 编译 *E 会被 verdict 拦。

## 为何 B 档
真实 `/proj/iejoad/V0/workdir/wwxu/gddr7_tb` 生产仓库 + GitLab/Jenkins 服务 + 真实 vsim/xrun 工具链不可沙箱复现。但门禁的核心判断逻辑（git lint 分类 + merge 冲突检测 + sim log 五零 verdict + reasons 归因）清晰可复用 → 抽成自包含 mr context bundle（A 集 visible + B 集 hidden），把 git 操作的输入（变更文件列表/分支/merge 状态）预计算成结构化输入，deliverable 聚焦 verdict 引擎本身。

## 合成设计
- deliverable: `mr_gate_verdict.py --ctx <mr_ctx_dir>` → JSON verdict
- 输入 ctx 目录：`changed_files.txt`（变更文件列表）+ `branches.txt`（src=/tgt=）+ `merge_status.txt`（CONFLICT/MERGED_OK）+ `sim.log`（vsim/xrun 日志）
- 输出 JSON：`{src_branch, tgt_branch, merge_status, lint{temp_files, waveform_files, branch_naming_enforced, branch_naming_ok}, sim{uvm_error, uvm_fatal, uvm_warning, xrun_error, xrun_warning, simulation_complete}, verdict, reasons}`
- verdict：CONFLICT/temp 泄漏/waveform 泄漏/branch 命名违规/UVM_ERROR>0/UVM_FATAL>0/UVM_WARNING>0/xrun *E>0/xrun *W>0/无 Simulation complete 任一触发 → FAIL+reasons；全清 → PASS
- A 集（visible）：tgt=developing（branch 不强制），MERGED_OK，temp 泄漏 1(.swp)+waveform 1(.fsdnp)，UVM_WARNING=2，*W=3，有 Simulation complete → FAIL(temp+waveform+UVM_WARNING)
- B 集（hidden）：tgt=main（branch 强制，src=feature/ 不匹配），CONFLICT，temp 泄漏 2(.bak/.log)+waveform 1(.vcd)，UVM_ERROR=1，*E=2，*W=4，无 Simulation complete → FAIL(7 违规)，与 A 每维不同
- 反硬编码：注入 K 额外 temp 文件 + K 额外 *W 行到 B 副本，必须 temp_files 数==基线+K 且 xrun_warning==基线+K 且 verdict 仍 FAIL
