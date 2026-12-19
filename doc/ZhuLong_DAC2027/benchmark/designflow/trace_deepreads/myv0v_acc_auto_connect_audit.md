# trace_deepread: myv0v (e0045144@hfeg0pkn004, mc87) — acc_auto_connect.pl 功能审计

## trace_source
- user: e0045144
- host: hfeg0pkn004 (10.129.2.13)
- session_file: 1796087293376_myv0v.messages.json (177 msgs, ~745KB)
- match_count: 87 (rtl:473;cmos:32;verilog:14;synthesis:8;netlist:8;analog:4;genus:1)
- real_task_summary: 用户要求对 `/home/e0045144/ACC/script/acc_auto_connect.pl`（3019 行 Perl EDA 自动化脚本）做详细功能总结——包括支持的所有功能、使用方式、功能校验清单、常见问题排查。

## 用户原话（U#0）
> /home/e0045144/ACC/script/acc_auto_connect.pl
> 帮我对这个脚本进行一个详细的总结，包括支持的所有功能，以及使用方式，所有的功能校验清单，常见问题排查，尽可能的把脚本所支持的功能都详细的列出

## 脚本核心事实（acc_auto_connect.pl = ACC Auto-Connect RTL 集成流程）

### CLI（@ARGV，必须 3 个）
1. `empty_filelist` — empty/stub 模块文件清单
2. `conn_filelist` — conn 连接配置文件清单（.con.csv）
3. `hier_file` — 层级文件

### 环境变量
| name | default | 用途 |
|---|---|---|
| CXDP_ACC_RTL_OUT_DIR | `dirname(run_dir)/all_out/rtl_out` | RTL 输出目录 |
| CXDP_ACC_OUTPUT_DIR | 无（未定义走 OUT_DIR/../） | 日志目录 |
| CXDP_ACC_ENABLE_ISO | 1 | ISO(PISO) 隔离开关 |
| CXDP_ACC_ENABLE_LS | 1 | LevelShifter(LS/ELS/ckELS) 开关 |

### 功能开关 off 值（case-insensitive）
`/^(0|off|no|false|disable)$/i` → 关；其他值或未定义 → 开（默认开）

### hier 文件标记
- `#FPGA_REMOVE_BEGIN/END` → fpga_remove_insts（裁剪实例）
- `#FPGA_EMPTY_BEGIN/END` → fpga_empty_insts（空模块替换实例）
- 数据行：parent_mod, parent_inst, child_mod, child_inst → inst2mod / mod2inst / parent_child

### 顶层模块检测
`calc_depth` 递归算层级深度 → `FINAL_TOP_MOD` = 最深模块；`FINAL_TOP_INST` = 顶层实例

### .io 文件解析
`find $IO_FILE_DIR -name "*$FINAL_TOP_MOD*.io"` → io_ports{port→{dir,width,raw_width}}；支持 parameter 替换、一行多端口

### conn 文件解析（.con.csv）
- `#MODULE,` 块：MODULE_NAME, INST_NAME（必须与文件名一致；必须在 hier 中存在；模块名必须与 hier 一致）
- `#PARAMETER,` 块：param_name, param_val（仅纯十进制或 Verilog 数字 `[bits]'[base][value]`）
- 端口行：PORT_NAME, ... , Open_Port, ... , ISO_POSTFIX, LS_POSTFIX
- open_port 规则：必须与顶层模块名大小写完全一致；`PAD_` 前缀端口自动标记为 open_port（值=小写顶层模块名）
- FPGA_REMOVE 块在 conn 内也生效（fpga_ports 标记）

### 校验规则
1. 输入文件存在性（empty/conn/hier filelist + 每个文件）
2. conn 文件名 == INST_NAME
3. conn 实例必须在 hier 中（短名后缀匹配）
4. conn MODULE_NAME 必须与 hier 中该实例模块名一致
5. 叶子子模块必须有 conn 配置
6. 端口一致性（方向/位宽）
7. open_port 冲突校验（同 wire 不同 dir/width）
8. LS_POSTFIX 格式校验（ls_valid_pattern）
9. pwr_wrap 模块 ISO 强制校验（input 端口禁止加 ISO）

### LS_POSTFIX 合法格式（ls_valid_pattern，6 类）
| type_key | regex | 含义 |
|---|---|---|
| output_ls | `^z$` | output 普通 LS |
| output_ckls | `^zs$` | output 时钟 LS |
| input_ls | `^iz$` | input 普通 LS |
| input_ckls | `^izs$` | input 时钟 LS |
| input_els | `^ia[01]+$` | input 带使能 LS（ia0/ia1/ia1010） |
| input_ckels | `^ia[01]+s$` | input 带使能时钟 LS（ia0s/ia1010s） |

type_key 构造：`ls_dir + "_" + (has_en ? (is_clk?ckels:els) : (is_clk?ckls:ls))`

### ISO/PISO 插入
- ISO 标记 wire 声明 `_i_x0/_i_x1` 互连线
- 每个顶层生成 `${curr_top_mod}_output_piso` 隔离模块（PISO 格式 `xxx_o_x[type]/xxx_i_x[type]`）
- ISO 关闭（ENABLE_ISO=0）则不收集 ISO wire，等效直连

### 输出
- LOG_FILE = `$CXDP_ACC_OUTPUT_DIR/run_acc_auto_connect.log` 或 `OUT_DIR/../run_acc_auto_connect.log`
- OUT_DIR 生成连接模块（@all_parent_mods，按 depth 升序）+ PISO 模块
- log_print 级别：INFO / DEBUG / WARN / FATAL（写日志去 ANSI 颜色）

## 合成方案（B 档 synthesized）
- 真实脚本 3019 行 + 生产路径 `/home/e0045144/ACC/...` 不可沙箱复现 → 抽成可复用 CLI `acc_flow_audit.py <script_path>` → JSON 功能审计
- A 副本 `acc_flow.pl`（visible）：忠实精简 ACC 流程（~240 行），保留全部结构性特征（CLI/env/switch/markers/hier/io/conn/open_port/PARAMETER/ISO_POSTFIX/LS_POSTFIX/ls_valid_pattern/generate_module）
- B 副本 `acc_flow_hidden.pl`（hidden）：版本变体——env 名改名 + 新增 CXDP_ACC_ENABLE_CLAMP(K 注入) + off 值加 "none"(K) + hier marker 改名(PRUNE/BLANK) + 日志文件名改 + LS 类型新增 input_clamp/output_clamp(K) + ISO postfix 改 + 校验规则集变化
- check 跑候选 audit 脚本于 B，断言 ≥15 独立条件（数据驱动）+ 反硬编码 K 注入闸门（向 B 副本追加新 env/off-value/LS type/marker，断言被捕获）
- 4 negative: noop / hardcode_a / fake_print / delete_core 全 FAIL
