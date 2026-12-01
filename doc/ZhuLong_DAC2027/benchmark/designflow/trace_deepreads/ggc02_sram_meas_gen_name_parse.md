# ggc02 — sram_meas_gen.py SRAM 名称解析算法修复

## trace

- **session**: `1795506549912_ggc02` (shanliny@hfeg0plg107, mc=149, 182 msgs / 98 user, 2026-11-24)
- **domain**: characterization (SRAM WM/RM characterization)
- **真实任务**: 调试 `sram_meas_gen.py`（766 行，SRAM characterization 测量激励生成器），从 DSPF 网表文件名解析 SRAM 实例配置并计算地址/端口拓扑，生成 `.vec`/`.meas`。

## 命名约定（parse_dspf_name）

`CXN4HD<cr>PS<words>X<bits>M<mux>B<bank>C<cr>R1W1BW1RE<re>_FS.dspf.<CORNER>`

| 字段 | 正则 | 含义 |
|:--|:--|:--|
| PS<words> | `PS(\d+)` | 存储字深 |
| X<bits> | `X(\d+)` | I/O 位宽（`[]` 网表括号） |
| M<mux> | `M(\d+)` | mux（Y 方向；Y 位数=log2(mux)） |
| B<bank> | `B(\d+)` | bank 数（bank 位数=log2(bank)） |
| C<cr> | `C(\d+)` | column repair；C1=I/O 可对半切分 |
| RE<re> | `RE(\d+)` | repair enable（恒 1） |

## 派生参数公式（calc_params，正确版）

```
nxdec_perbk = words / mux / bank / 4 - 1      # 4 WL per xdec group
y_bits   = log2(mux)  if mux>1  else 0
bk_bits  = log2(bank) if bank>1 else 0
wl_bits  = 2
xd_bits  = ceil(log2(nxdec_perbk+1)) if nxdec_perbk>0 else 0
crs_bits_per_side = cr==1 ? max(1, ceil(log2(bits/2)))   # C1 split
                     : max(1, ceil(log2(bits)))
aw = xd_bits + wl_bits + bk_bits + y_bits
```

## bug（用户定位）

1. **nxdec_perbk 硬编码为 2**（应 words/mux/bank/4-1）。用户：「每个bank的xdec数量=1024/2/2/4=64个，而你大概把xdec数固化为2了」。
2. **crs_bits_per_side 忽略 C1 切分**（恒 ceil(log2(bits))）。用户：「C1时，CRSxA会因被分为两半而减少一位」。
3. **config_path.txt 变量未透传**（$cm=mx/$bk=bx/$nw=words/$nb=bits/$re=1）→ 宏展开停留在模板拓扑（64-word → xir1），需 `cfg.retopology()` 用 DSPF 文件名覆写后重展开。用户 U97：「config_path.txt里的几个指代网表大小的参数也得改…把你从名字里读到的参数直接传过去」。

## 现网脚本

`/home/shanliny/scripts/sram_meas_gen.py`（766 行，已含 retopology 修复，2026-11-26 版）。关键函数：
- `parse_dspf_name(spf_path)` (行 290): 正则提取 words/bits/mux/bank/cr/re
- `calc_params(name_params)` (行 316): 派生参数（本文档公式）
- `Cfg.retopology(words,bits,mux,bank,re_)` (行 48): 覆写 $nw/$nb/$cm/$bk/$re 后重展开宏
- `build(cfg,inst,spf,beats,name_p,xdec_mode)` (行 429): 生成 pdef/meas/vec，xdec_mode=edge/all

## reframe（本轮合成）

聚焦「名称解析 + 派生参数计算」这一 bug 核心，做成便携自包含工具 `sram_name_params.py`（纯 python stdlib，无 EDA/PDK/大文件依赖）：
- 给 SUT buggy original（nxdec 硬编码 2 + crs 无 C1 切分）+ spec_A.md（命名约定/公式）+ task_brief_A.md（场景+样例）
- 交付修复后 sram_name_params.py，接口 `python sram_name_params.py <dspf_filename>` → stdout JSON
- check.py 在 3 个隐藏实例（B/C/D，与 visible A 1024X8M2B2C1 全不同）上跑，13 cond：
  - B=512X16M4B4C1: nxdec=7(非2) / crs=3(C1切分,非4) / aw=9
  - C=256X4M1B1C0: crs=2(C0无切分) / y=0/bk=0(mux=1/bank=1)
  - D=2048X32M4B2C1: nxdec=63 / crs=4(bits/2=16) / aw=11
  - 3-seed 确定性
- anti-hardcode: B/C/D 的 words/bits/mux/bank/cr 全不同，hardcode A 的值会在 cond 2(words≠512) 失败
- negatives: empty(无JSON→c1) / hardcode_a(输出A值→c2 words≠512) / core_removed(原buggy→c6 nxdec≠7+c7 crs≠3)

## 自验

- ref on A PASS: {words:1024,bits:8,mux:2,bank:2,cr:1,re:1,nxdec:63,y:1,bk:1,wl:2,xd:6,crs:2,aw:10}
- ref as submit → check()=True (13 cond 全过)
- negative_selftest exit=0 (3 neg distinct FAIL: empty→c1 / hardcode_a→c2 / core_removed→c6)
- 3-way sha SYNCED: e97ae0c490f87344136e89d56c4dffa70cdea135f5a77bcf91a57857e91571d3 / 5590
- SKIP_RUN framework accept: infra_fail=0 / hook_blocks=0 / no-leak / 3 attach copied

## 未覆盖（诚实记录）

本轮只覆盖 `parse_dspf_name + calc_params`（bug 核心）。完整 `sram_meas_gen.py` 的 vec/meas 生成、`Cfg.retopology` 宏重展开、config_path.txt 变量透传未纳入（这些依赖 DSPF 网表解析与宏引擎，便携化复杂度高，留作后续 case 扩展料）。
