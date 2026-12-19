# Deepread: oyspb (zoeyli@hfeg0pkn005, mc54, schematic_netlist, 120msg)

## trace_source
- user: zoeyli
- host: hfeg0pkn005
- session_file: 1795776758265_oyspb.messages.json
- match_count: 54
- real_task_summary: DDR5 silicon-debug .sp 网表里 KCTA~KCTH 8 行参数定义块展开成 3 组(前/原/后后缀)，组间加空行；group1(ys0→[ys0_L,ys0,ys1])、group2(ys1→[ys0,ys1,ys2]) 各 16 文件

## 用户意图(原话)
1. "读取该文件夹中的所有.sp文件" (探索 N11P11/group1~3)
2. **核心 produce**: ".sp文件中的KCTA～KCTH的8行定义为一组，将group1文件夹中.sp文件的一组KCT定义语句在定义的前一行及后一行各复制一组，并将前一组的ys0替换为ys0_L，后一组的ys0替换为ys1"
3. "对group1文件夹中的.sp文件中的每组KCT定义之间加一行空白行"
4. group2 同操作: "前一组的ys1替换为ys0，后一组的ys1替换为ys0" → 用户澄清: 前组ys0、后组ys2 → [ys0,ys1,ys2]

## agent 工具链
- list_allowed_files/read_files 探索 N11P11 目录结构 (group1/2/3 × BL0~7 × Input_D0/D1.sp = 48 文件)
- 发现 sed_tb: group1→group2 sed(ys0→ys1,cp00→cp01,63→0); group1→group3 sed(ys0→ys2,...)
- 写 modify_group1_kct2.py: regex `^\.param\s+KCT([ABCDEFGH])_ys0=(.*)$` 找连续 8 行 A-H 块 → 展开 3 组(_ys0_L/_ys0/_ys1) → 输出到 /home/zoeyli/modified_group1
- 写 add_blank_between_kct.py: 组间插空行
- 写 build_group2_kct.py: group2(ys1→[ys0,ys1,ys2])
- copy_back shell 脚本回写 /proj

## KCT 块格式(从 trace msg33/agent 脚本确认)
```
.param KCTA_ys0='pvss'
.param KCTB_ys0='pvss'
.param KCTC_ys0='pvss'
.param KCTD_ys0='pvss'
.param KCTE_ys0='pvss'
.param KCTF_ys0='pvss'
.param KCTG_ys0='pvss'
.param KCTH_ys0='pvss'
```
- 8 行连续，字母 A-H 顺序
- 后缀 _ys0 (group1) / _ys1 (group2)
- 值 = `=` 后全部内容(逐行保留)

## reframe (L1 离线纯 stdlib)
- 生产 /rundata 路径 + zoeyli 私有文件不可移植 → 合成结构等价 SPICE + spec.json 诚实披露
- kct_block_expand.py: --sp/--spec/--out/[--report]
- spec: {kct_suffix, prev_suffix, next_suffix, blank_between}
- 解析 .sp 找连续 8 行 `.param KCT[ABCDEFGH]_<suffix>=<value>` 块 → 展开 [prev, orig, next] + 组间空行 → 其余字节不动
- 陷阱: 不完整块(7行缺H)/非连续/乱序 不展开；已展开后缀 decoy 不匹配；值含后缀子串不被 naive replace 腐蚀；token-precise `_suffix=` 替换
