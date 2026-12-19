# trace deepread — 1796039668381_bszur (lucaslu / hfeg0pkn001)

mc=277, 245 msgs, 1.04MB messages.json. 域：layout_aether / physical_verify（GDS 裁剪 + layermap + SVRF）。

## 用户意图（逐段 user_input）

- msg#0/2: "qing" / "抓一下这个项目到process"（模糊开场，agent 澄清后跳过）
- msg#13: **step0+step1** — "做一个工具，将 gds 的一个区域切下来，保留所有该区域 gds 图层信息，送出去检查同时保密"；step1：通过 `PROJ_NAME`(lower) + `Ver` 环境变量构造 `/proj/$proj/$ver/setup/form.rc`，找 `layer-map-file=` 行取 layermap 路径，找不到报错让用户提供；确认 layermap 是 4 列（layer name, purpose name, layer number, purpose number，空格分隔），不对就提醒
- msg#85: 同 step0+step1 修订版（$ver 改为 `getShellEnvVar("Ver")`），补充 step2 "用户输入 run"
- msg#219: "怎么用 SVRF 语句画一层铺满整个 gds 的层次" → agent 答 `PRIMARY` 关键词
- msg#221: "怎么用 SVRF 语句画一层铺满整个 gds 上，在 NSD 以外的全部范围铺设 PSD" → agent 答 `PSD = PRIMARY NOT NSD`
- msg#223: **完整 8 步 auto FIB 工具规格**（Skill name: auto fib，触发 auto fib/auto FIB/切gds）：
  - step1: run dir path，无则 `mkdir -p`，创建失败报无权限并**流程终止**
  - step2: gds file path
  - step3: layermap 两选项——A 默认抓（vir 启动 aether 桥接项目信息），B 用户填写；无桥接则只剩 B
  - step4: layermap 4 列校验
  - step5: corner marker（top layer/purpose + corner_size）
  - step6: clip 坐标 + layer/purpose 列表
  - step7: 写 configfile
  - step8: 读 configfile 解析 layer→number 映射，生成 outlayert `-map L.P`

## 真实数据（authentic）

- 环境变量：`PROJ_NAME=drgqa`（lower=drgqa），`Ver=V0`
- form.rc 路径：`/proj/drgqa/V0/setup/form.rc`，内含 `[Form::...]` 多段 + `layer-map-file=/apps/imctf/libs/dfii/cxmtG4C/current/layer.map`
- layermap：`/apps/imctf/libs/dfii/cxmtG4C/current/layer.map`，2193 条 entry，header `#LayerName #PurposeName #LayerNum #PurposeNum`，4 列空格分隔。实测：
  - M4 drawing → L95 P0；M4 CMP → L95 P8；M4 CLOSE → L95 P16；M4 MATCH → L95 P27
  - M3 drawing → L93 P0；M6 drawing → L551 P0；BPA drawing → L175 P0
- 测试 GDS：`/home/lucaslu/Desktop/2_script/03tools/Auto_FIB/test/dhjob/z6.gds`（2KB）

## agent 工具链与卡点

- `getShellEnvVar` 是 SKILL API，pyAether 用 `os.environ.get()`
- `dbGdsOut` 支持 `inArea`（emyBoxF）按区域导出
- `fig.copy(emyTransform, block)` 跨 design 拷贝 shape（emyTransformF 不行，需 emyTransform）
- `emyBoxF` 元素是 `emyPointF`，不能直接 `:.2f` 格式化，需 `float()` 转换（agent 反复踩坑，msg#178-196）
- 交付 `/home/lucaslu/agent_generated_scripts/gds_crop_tool.py`（651 行，8 步），最终 step1-4+7-8 离线验证 PASS，step5-6 真跑 GDS crop 受 emyPointF 类型问题阻塞

## 离线可判分子任务（本 case 抽离）

剥离 live pyAether GDS crop / 真实 form.rc 文件 IO / 项目环境变量，只判 **auto FIB 离线规划器**：给定 config（form_rc_text + proj/ver + layermap_text + run_dir 状态 + clip 规格 + svrf 请求），生成结构化计划：
1. form_rc_path 构造（`/proj/{proj_lower}/{ver}/setup/form.rc`）
2. layermap_path 从 form.rc `layer-map-file=` 行提取（无则报错）
3. layermap 4 列解析 + 校验（跳过 #/空行，畸形行报行号+原因，entry 计数）
4. layer_lookup：clip.layers 命中 → (layer_num, purpose_num)；未命中 → error
5. run_dir_status：EXISTS / CREATED / PERMISSION_DENIED（终止）
6. corner_boxes：BL/BR/TR/TL 四角 box（corner_size 偏移）
7. svrf_rules：`{target} = PRIMARY` + 链式 `NOT {ex}`；target∈exclude → svrf_error
8. summary 计数

A=可见（DRGQA/V0，run_dir EXISTS，clip M4/BPA，svrf PSD NOT NSD）；B=hidden（不同 proj/ver/path，含畸形 layermap 行，run_dir CREATED，多排除 svrf）；B2=hidden（无 layer-map-file 行，run_dir PERMISSION_DENIED，target∈exclude）。A≠B≠B2 反硬编。

trace_source: lucaslu / hfeg0pkn001 / 1796039668381_bszur / mc277
