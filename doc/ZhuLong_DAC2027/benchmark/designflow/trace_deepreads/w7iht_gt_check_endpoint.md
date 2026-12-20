# trace_deepreads — 1794902730841_w7iht (eric9zhu GT_CHECK endpoint coord)

- **trace**: 1794902730841_w7iht.messages.json, eric9zhu@hfeg0plg52, mc188 (virtuoso:257;skipper:235;cellview:232;techfile:118), 271 msgs / 1.28MB
- **domain**: layout_virtuoso (C shard)
- **mode**: act (produce-task)

## 用户意图
两条 user_input：
1. (msg0) 「我的工艺库是 /apps/imctf/cad/techlib/als/lacaa/0.2.9/fs_vir/35HFS，我的 layout 是 /proj/lacaa/TV1_FS_Virtuoso/workdir/eric9zhu/ownlib_deck_evaluation/test/layout，我想要实现一个功能，首先我要获取没有和 AA overlap 的 GT，然后用这个 GT NOT MGC，得到 GT_CHECK，我要获取 GT_CHECK 首尾两点之间的电阻，建议调用 skipper 的 P2P 功能。」
2. (msg96, 精简) 「…我要获取 GT_CHECK 首尾中心点坐标」(放弃 P2P 电阻，改为只取首尾中心点坐标)

层定义（35HFS.layermap）：GT(Poly)=1116/0，AA(Active)=1104/0，MGC=1118/0。

## agent 流程
- 读 techfile.tf / layermap 找 GT/AA/MGC 层定义
- 用 RAG_MCP search_apis 查 leLayerAndNot / dbCreateRect / dbCopyFig / path points 等 SKILL API
- ask_question 确认 skipper 是 GDS 编辑器
- 用 python-runner 生成 + editor 反复修补 checkGtResistance.il（多轮 editor 尺寸限制 / SKILL 语法 if-then-progn / path endpoint car(last(pts)) bug / 临时层选择），最终交付：
  - Step 1: GT NOT AA → GT_no_AA (leLayerAndNot)
  - Step 2: GT_no_AA NOT MGC → GT_CHECK
  - Step 3: 计算 GT_CHECK 首尾端点中心坐标 → 输出到文件
- 附 README_checkGtResistance.txt

## reframe（analysis-QA → script-deliverable）
沙箱无 Virtuoso，把版图抽象成轴对齐矩形集合，纯 stdlib 复刻：
- rect_subtract(a,b)：4-strip 分解（left/right/bottom/top）
- subtract_all(rects, holes)：两步布尔减 GT ANDNOT AA 再 ANDNOT MGC
- orientation(r)：宽>=高 → H，否则 V
- endpoints(r)：H 段 head=左边缘中点 tail=右边缘中点；V 段 head=下边缘中点 tail=上边缘中点
- 输出 JSON {config, layers, gt_check_rects, endpoints[{rect_id,orientation,bbox,head,tail}], summary{count,total_area}}

## 判分
L1 LIVE-NA judge_layers=[L0,L1]，check() 跑候选在 hidden config_B 上，独立 oracle 重算 GT_CHECK 集合 + 端点，14 独立断言（含反跳过 AA / 反跳过 MGC / 子集约束 / 反硬编码 A / 确定性）。
