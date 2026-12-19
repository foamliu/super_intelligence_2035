# x0btp deepread — t0002224@hfeg0pkn004, FineSim runsim path-rewrite produce

## trace source
- session: 1796204291823_x0btp (583 msgs, 1.6MB)
- user: t0002224, host: hfeg0pkn004, spice_kw=299 (highest in fresh pool)
- domain: spice_sim (B-shard)
- claimed: r1693 (status=claimed, awaiting synthesis r1694)

## user intent (first 3 user msgs)
1. **msg0**: t0002224@hfds6 runs `runsimFC_LP5 -i 6 -q fqueue3 -p ddcpb -v V0 -s finesim -c control.finesim_promd -N .../Netlist_Vcap_20261127/ -n netlist.presim -f Daily.saved -C -Y Primesim_2023` → **Error: No model file(/proj/ddcpb/V0/model/current/model.sp)!** (本账号无权访问 /proj/ddcpb 树)
2. **msg1**: 「复制一份自己的 runsimFC_LP5 到你的 bin 目录，把 $controlpath/$modelpath/$incfpath/$mpath 的前缀改成 /proj/train/V0_AI_DDCPB（共享脚本不动，最安全）。按照这个执行，-c control.finesim_promd 里 15 条 .inc "/proj/ddcpb/V0/ver/pex/.../*.spf_RCC" —— 本账号无权访问，换树后这些也得同步重定向，否则下一步会报缺 SPF。前面的路径也换成我自己的」
3. **msg2**: 指向 /proj/train/V0_AI_DDCPB/simdir/finesim/ddcpbF/MatrixRun_Netlist_IDD_20260626_xiaoranl_RevE_FF1/ 找别人跑好的 saved 激励文件

## reframe plan (portable produce GOLD, L1 纯文本)
真任务 = runsim shell 脚本路径前缀改写 + control file .inc 路径重定向（本账号无权访问原 /proj/ddcpb 树，须改写到自己的 /proj/train/V0_AI_DDCPB 树）。活体路径+license 不便携，抽内核为自包含 produce tool：
- **SUT 写 `runsim_redirect.py`**（纯标准库）：读 runsim 脚本 → 改写 $controlpath/$modelpath/$incfpath/$mpath 前缀（old_prefix→new_prefix）+ 读 control file → 重定向 .inc "/old/.../*.spf_RCC" 行到 new 树 + 保持其余行逐字 + 输出改写后 runsim + control
- **check() 在 hidden B 上有牙**：B 用不同的前缀对 + 不同的 .inc 路径集 + 不同的变量名

## 与已有 case 区分
- SmIncludeRewriteProduce (r1673): in-place 改写 SPICE deck 的 .inc 路径行
- SpDeckModelStripMigrate / SpDeckPvtMigrate: deck 内 model/lib 迁移
- 本 case: **shell runsim 脚本的 $var 路径前缀改写 + control file .inc 批量重定向**（shell var rewrite + control .inc redirect，非纯 SPICE deck 编辑）—— 内核不同

## 附件设计 idea
- A: runsim_A.sh (真实 runsimFC_LP5 风格, 含 $controlpath/$modelpath/$incfpath/$mpath 变量定义 + bsub finesim 调用) + control_A.finesim (15 条 .inc "/proj/ddcpb/V0/ver/pex/.../*.spf_RCC" + .param + .ac/.tran) + format_spec.md (前缀改写规则 + .inc 重定向规则 + 逐字保留 + CLI + 反硬编码)
- hidden B: runsim_B.sh (不同变量名/前缀) + control_B.finesim (不同 .inc 路径集/不同分析类型) + hidden_manifest.json
- negatives: 空壳 / 只 print 期望 / 删核心

## 下轮 r1694 直接合成
task_id 候选: `EDA-Eval-DesignFlow-RunsimPathRedirectProduce-001`
