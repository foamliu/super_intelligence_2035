# deepread: 1796202466012_e7rah (xxchen @ hfeg0plg96, mc776)

- **session**: `/home/xxchen/.cline/data/sessions/1796202466012_e7rah/1796202466012_e7rah.messages.json` (1.1MB, 577 msgs)
- **keywords**: drc:2520; schematic:83; .gds:32; calibre:28; pdk:20; synopsys:15; techfile:14; hspice:4
- **claimed**: 2026-12-04 r1945 (shard C, physical_verify) → **parked off-domain**

## 用户真实意图

xxchen 在开发一个 **DRC pattern tool** (`/home/xxchen/workspace/DRC_pattern_tool/0.7/drcpv_develop/`) —— 一个基于 HTML/JS 的 web workflow 表单，用于辅助创建 DRC 规则 function。整条 577-msg session 是迭代式 **软件开发**，不是 EDA physical_verify 操作：

1. 读 AGENTS.md / PROJECT.md，更新版本号/根目录名
2. 构建 workguide HTML workflow 表单（新建 function 功能），简化 rep.sh 到 10 行以内
3. LDR 规则 value 格式化提示（`Min - NCH space ... value >= 1.428um`），框选层自动填 4002;52
4. 给保存/复制给Agent 弹出的 JSON 数据框加关闭 X 按钮
5. 修复下载路径展示与实际不一致

## 判定：off-domain

- `drc:2520` 高命中来自工具**领域文本**（DRC 规则原文/LDR 规则），**不是**跑 calibre/DRC 产生的命中
- 用户实际活动 = 编辑 HTML/JS/Python/rep.sh/PROJECT.md，纯软件前端开发
- 若造题：deliverable = 更新后的 HTML/JS 工具，check() 验 HTML 结构 → 这是 web-dev 题，不是 physical_verify 题
- 风险：正是 AUDIT S1 警告的 "EDA 环境任务退化成纯 Python" 类（只是这里是纯 HTML/JS）
- 结论：parked，不作 C-domain case

## 备注

- 这是 mc≥5 rescan 找到的最强 fresh C-domain 候选（drc dominant），但仍 off-domain
- 说明 C-domain fresh 池在 mc≥5 也趋于饱和：高 mc C-domain trace 已全 case/parked，剩余 fresh 候选多为 D-shard verification（wellesc lvs/verilog）或此类 DRC-themed 软件开发
