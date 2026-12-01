# trace_deepread: uwdwt — netlist discovery in deploy_async_checker.py

- **session**: `1795681195481_uwdwt.messages.json`
- **user / host**: max7c @ hfeg0pkn004
- **agent**: lead (cline)
- **match_count**: 17 (netlist:261; verilog:179; lib.defs:10; systemverilog:1)
- **domain**: eda_other (digital netlist/deploy-script audit)
- **size**: 72KB, 10 msgs
- **trace_source path on host**: `/home/max7c/.cline/data/sessions/1795681195481_uwdwt/1795681195481_uwdwt.messages.json` (cline v3 stores session as a directory)

## 用户意图（原话）
> `/rundata/decqa/V0/simdir/verilog/max7c/verilog.lpddr6.decqa.Nov09/async_scripts/deploy_async_checker.py 的 step3 是怎么获取 netlist 的`

用户在 LPDDR6 decqa verilog 仿真部署流程中维护一个 `deploy_async_checker.py` 一键部署 async checker 脚本，想搞清楚 step3（部署三步里的第三步）到底怎么拿到 netlist 的。

## agent 工具链
1. `get_agent_policy_status` → 确认 policy 引擎 enforcing（writableRoots 限制 /rundata，走 sanctioned 通道）
2. `read_files` 读 `deploy_async_checker.py` 全文
3. `list_allowed_files` 列 `async_scripts/` 与 `netlist/` 目录
4. `search_codebase` 搜 `find_net\(` 与 `find_netlist_paths`（50 文件范围，均 No results — 因函数定义在被搜范围外/同文件内）

## 关键产物 / 结论
agent 结论：**step3 本身不找 netlist**，netlist 的发现发生在 `main()` 里：

```python
# deploy_async_checker.py L632-636 (main)
if not a.netlist:
    nls = find_netlist_paths(pd)      # pd = 项目根目录
    if nls:
        a.netlist = nls[0]            # 取第一个
```

`find_netlist_paths(pd)` 发现规则（从源码逐字摘录）：
```python
def find_netlist_paths(pd):
    nd = Path(pd)/"netlist"; paths = []
    if nd.is_dir():
        for sub in sorted(nd.iterdir()):
            if sub.is_file(): paths.append(str(sub)); continue
            if sub.is_dir():
                for f2 in sorted(sub.iterdir()):
                    if f2.is_file() and f2.name.endswith("netlist"): paths.append(str(f2))
    return paths
```
即：遍历 `<pd>/netlist/`（sorted），**直接文件全收（任意名）**；**子目录内的文件仅当 name endswith "netlist" 才收**（子目录内也 sorted）。

另有 `find_net(pd)` 单选 helper（legacy first-match）：
```python
def find_net(pd):
    nd = Path(pd)/"netlist"
    if nd.is_dir():
        for sub in sorted(nd.iterdir()):
            if sub.is_dir():
                for f2 in sub.iterdir():
                    if f2.is_file() and f2.name == "netlist": return str(f2)
            elif sub.is_file(): return str(sub)
    return None
```
关键差异：`find_net` 子目录内用 **EXACT `== "netlist"`**（且内层 iterdir 未 sorted，但单文件目录无影响），遇到直接文件即返回；`find_netlist_paths` 用 **endswith** 收全部。两者在同一 project 上可指向不同文件。

## 造题取舍（B 档 synthesized）
trace 本身是 Q&A（用户问、agent 答），无交付件。取其**结构化子任务**造题：复刻 netlist 发现规则，产出审计 JSON（netlist_paths / auto_selected / first_match / counts）。隐藏 B 与可见 A 在 direct/subdir 计数、auto_selected vs first_match 上均不同，反硬编码；3 个随机 project 跑独立 oracle 守卫泛化。

- task_id: `NetlistDiscoverAuditProduce-001`
- domain: eda_other
- judge_layers: [L0, L1]（纯 stdlib 离线 python，subprocess 跑候选脚本，非真 EDA 工具）
- 12 断言；3 negative（empty_stub / print_only / hardcode_a）全 FAIL；negative_selftest 过

## 注意（事故记录）
本轮造题过程中，共享 git 工作区被并发 shard 会话的 `git add benchmarks/...` 把本 case 的 assets/check.py/ref 一并扫入其 commit 并 push 到 origin，随后该会话本地 `git reset HEAD~1` 一度把工作区文件抹掉。经 `git pull` fast-forward 后文件已回到 origin（HEAD 含正确内容），negatives + case JSON 由本 shard 单独提交。下轮提醒：**新建文件后尽早 `git add` + commit，避免被别线 `git add benchmarks/...` 误扫后又被其 reset 抹掉。**
