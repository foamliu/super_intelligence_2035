# Deepread: 1795745177208_uml42 — PWL 脉冲列高电平宽度改写

- **trace**: yinyus@hfeg0plg58, session 1795745177208_uml42.messages.json (79 msgs, 461KB), mc=107
- **domain**: spice_sim (hspice PWL pulse stimulus)
- **真实任务**: 改 DDR VBLH 字线驱动器 HSPICE PWL 周期脉冲列的高电平宽度
  - U0: `vblhactprime_iloadIDD.sp` 高电平宽度缩短一半，起点不变
  - U24 (修正): 之前改完变锯齿波了不是方波，下拉点长时间挂在 0 以下；要求起点不变、下降沿波形特点不变
  - U61: 抓 `vblhsfen_iloadIDD.sp` 每个上升沿，宽度设为 5ns，上升沿位置不变/波形形状不变只改宽度，替换进 `vblhactprime_iloadIDD.sp`
- **assistant 做法**: 解析周期 PWL 点列（每脉冲：上升沿 → 高平台 → 下降沿带下冲过冲/振铃 → 回稳低电平 → 低保持），识别 8 个高平台，按「起点不变 + 平台减半/设宽 + 下降沿整块提前保形状 + 低电平延长」重写 deck
- **关键 gotcha（可移植）**: 下降沿必须作为一个整体块平移；只挪一部分 → 低电平段锯齿漂移 + 下冲过冲长时间挂在 0 以下（用户 U24 反馈的真实坑）
- **可剥离性**: 纯文本 PWL 点列处理，无 hspice/大文件/PDK/FSDB 依赖，可独立成 produce 工具
- **合成 case**: EDA-Eval-DesignFlow-PwlPulseWidthTransformProduce-001 (cases/B, spice_sim, [L0,L1], 11 cond + 3-seed n=4/5/6)
  - A(可见)=4脉冲/250ns/平台20ns/VHI1.17/halve→10ns
  - B(隐藏,embedded)=5脉冲/320ns/平台28ns/VHI1.62/absolute 8ns
  - anti-hardcode: 脉冲数/周期/平台/VHI/VLO/下冲深度/target_mode 全不同
  - 自验: ref PASS + 3 neg distinct FAIL(c1/c3/c9) + 3-way sha SYNCED(8a5f39ac06fa/11319) + SKIP_RUN framework accept
