# 深读笔记: 1795758425756_56vki (xxchen @ hfeg0plg56)

- match_count=1933, domain=physical_verify (DRC pattern tool drcpv)
- 1362 msgs; 多个子任务: SpacePlugMerge(已有 case) / GUI优化 / space pattern修复 / **GDS框选特征提取(msg1143)**

## msg1143 子任务 (本 case 来源)
用户原话: 「我们手画了一部分图形放在了 GDS：temp_gds/NCH_S_003_01.gds 中，使用 4002；52 对每个pattern进行了框选。只识别 4002；52 我们框选的图形，识别分析其图形特征，把每个图形特征的关键点描述给我。」

agent 流程:
1. gdspy 读 GDS → 4002;52 共 4 个框
2. 质心归位: 每个多边形 centroid 落在哪个框 bbox 内就归该框; 框外忽略
3. 精确几何测量: ring 拓扑(shoelace面积)/U形槽宽/臂厚/层间真实距离(vertex-to-edge)
4. 逐框特征报告: box1=L2环形+L1方块(四边间距=value, BAD), box2=半重叠条, box3=L形, box4=环形大间隙(GOOD)
5. 用户反馈修正: layer2是环形(非U形开口)

## 本 case 设计
- task_id: EDA-Eval-DesignFlow-GdsBoxFeatureExtract-001
- subtask_id: gds_box_feature_extract, sibling: SpacePlugMerge-001
- 自包含: stdlib GDSII 解析(无 gdspy 依赖), A(4框)+隐藏B(3框,不同坐标/尺寸/rule)
- 判分: check.py 内嵌 GDS writer 造 B, 跑候选脚本, 验 JSON(框数/层/顶点/拓扑/尺寸/min_layer_distance)
- k=14 断言, 4 negative(全 FAIL), ref PASS, anti-hardcode(B 3框≠A 4框)
- 坐标用 DB 整数单位(避免 unit-reading bug); 候选脚本只用 stdlib

## 池状态修正
本轮 peek 发现 MEMORY 长期写的 "fresh=0 stop-loss 27 轮" 是**陈旧/不准确**的:
trace_ledger_C.tsv + 跨 shard 台账显示大量 fresh 高 mc C-domain 候选(56vki/h8gjq/7tl3w/qikhb/aneeo/20fct/m60gy/aftvk/58vqx/j7cyb/7rzyf/xza9c/y20x8/4kf4h/mt7ua/n91pk/1mvxt 等, mc 760-1933, 全 FRESH-ALL)。本轮选 56vki (xxchen, mc1933, drc+calibre+.gds) 成功合成 1 case。后续轮可续用该池。
