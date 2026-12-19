# B*-tree（DAC 2000）· 作者请教信草稿 · r381

- 收件人：Yao-Wen Chang 張耀文（National Taiwan University，EE/CS；B*-tree 二作 / 资深通讯；#742 后续 #743 关联）
- 邮箱：`ywchang@ntu.edu.tw`（本人 NTU 主页 `https://cc.ee.ntu.edu.tw/~ywchang/` 明文；A 级）
- 论文：B*-Trees: A New Representation for Non-Slicing Floorplans，Yun-Chih Chang · Yao-Wen Chang · Guang-Ming Wu · Shu-Wei Wu，DAC 2000，DOI `10.1145/337292.337541`（OpenAlex 575 / Crossref 406，查询 2026-12-09；非 arXiv、付费墙未取全文，仅据公开摘要与表示法定义提问）
- 语言：中文（判据 = 中文姓名族属「張耀文」+ 台湾机构 NTU；🚫 不因英文论文 / 英文邮箱判英文）
- 长度：正文 252 汉字（≤300，`re.findall('[\u4e00-\u9fff]')` 实测）；落款严格两行 `祝好，` / `Yang Liu`，其后无任何行；正文不含项目名
- 抗模板：起句写「为 EDA 布图规划做可验证判分、用表示法生成候选解 → SA 搜索」，不复述「我在做 X 项目」；三问各对本篇成立（contour / 左孩子右孩子打包规则 / fixed-outline / 序列对冗余 / 邻域合法性）
- 三问归属：① fixed-outline 下 contour 打包空白处理（→ designflow 布图判分）② 表示冗余对 SA 收敛与重复采样（→ zhulong 消融 / designflow 表示法选择）③ 旋转/形变邻域合法性与面积影响（→ harness 可复算判分）
- 发送前查重：`337292.337541` / `ywchang@ntu` / `B*-tree` 于发送记录 **0 命中**；NTU 今日第 1 封（≤2）

## 正文

尊敬的张耀文教授：

我是刘杨，做 LLM agent 方向的研究，主页 https://foamliu.github.io/。我们在为 EDA 流程做可验证的布图规划判分，用序列对与 B*-tree 等表示法生成候选解，再走模拟退火搜索。读您 2000 年 DAC 的 B*-tree 论文时，有三个细节想请教。

一、B*-tree 用 contour 维护边界、左孩子放父块右侧、右孩子沿同一 x 向上堆叠，单遍 O(n) 完成打包。若改为固定轮廓（fixed-outline）约束，contour 打包遇到被迫留出的空白时，是否需要额外校准或回填？

二、B*-tree 与 sequence-pair 的表示并非一一对应，存在冗余。这种冗余对模拟退火的收敛速度和被重复采样的比例影响多大？您是否有过实测统计？

三、硬模块旋转 90 度或软模块形变时，B*-tree 的邻域操作（旋转、交换、移动）是否会破坏合法性、需要额外修复？哪些邻域操作对最终面积影响最大？

感谢您的时间与指教。

祝好，
Yang Liu
