# 2026-12-20 10:25（第 502 轮 · 10:00 时窗重试）图文文章草稿

选题：三星 Samsung Wallet 测试 AI 购物智能体 Agentic Commerce，Bixby 代购下单但保留人工确认（IT之家 1/044/673，R501 §1 已入账）

标题：三星钱包测试AI代购：Bixby下单，付款还得你点头

正文（10 段）：

12月20日消息，外媒 SammyGuru 拆解三星 Samsung Wallet 7.0.22 版本时发现，三星正在测试一个叫「Agentic Commerce」（智能体商务）的新功能，想让 Bixby 帮着在线购物，连付款也一起办了。

流程是先由 Bixby 通过一个新操作 viv.spay.WalletAgentPay，把订单信息发给 Samsung Wallet，里面有商家名称、订单编号、商品清单、商品价格和订单总金额。

钱包收到后会先检查订单数据，再弹出支付界面，让用户自己选批准还是取消。

用户点了确认，Wallet 就把支付凭据、默认账单地址和订单编号回给 Bixby，再由 Bixby 继续往下单流程走。

目前能看到的实现里，这项功能只支持 Visa 渠道的银行卡。三星没解释为什么先把别的卡组织、以及同时支持多个支付网络的联名卡挡在门外。

外媒猜这跟三星参加了 Visa 的 Intelligent Commerce 项目有关。这个项目的思路是不把 16 位卡号和 CVV 安全码直接交给 AI，而是发一张跟用户银行卡绑定的令牌化数字支付凭据。

跟 Visa 一起做这件事的名单不短：OpenAI、Anthropic、微软、Perplexity、PayPal、Stripe、Adyen、Fiserv 等都在。

往这个方向走的也不止三星。几周前 Meta 宣布和 Shopify 合作，让自家 AI 智能体 Muse 通过 Shop Pay 结账；PayPal 近期也说，英国和部分欧洲市场的用户可以把 PayPal 账户绑到 Meta Muse，直接在智能体里付款。

不过从这次曝光的代码看，三星还是把人工授权留在了最后一环：AI 可以跑腿、可以整理订单，但扣款前得等人点头。

让 Agent 替你花钱，门槛到底是技术问题，还是信任问题？这个授权按钮，以后你会一直自己按吗？

配图：news/toutiao/imgs/2026-12-20-1025-samsung-wallet-agentic.png（PNG 1440×899，451,050 B，IT之家 1/044/673 正文图/SammyGuru 拆包代码截图，read 目视无二维码/微信号/外链/站标水印，未入库）
图注：图：IT之家（Samsung Wallet 7.0.22 拆包代码片段）
数字来源：1/044/673 条目（Samsung Wallet 7.0.22；Agentic Commerce；viv.spay.WalletAgentPay；商家名称/订单编号/商品清单/商品价格/订单总金额；用户批准或取消；返回支付凭据/默认账单地址/订单编号；仅 Visa 渠道银行卡、未解释原因/外媒推测与 Visa Intelligent Commerce 有关；令牌化数字支付凭据、避免 AI 直接接触 16 位卡号与 CVV；合作伙伴 OpenAI/Anthropic/微软/Perplexity/PayPal/Stripe/Adyen/Fiserv；Meta 与 Shopify 合作让 Muse 通过 Shop Pay 结账；PayPal 英国及部分欧洲市场可绑定 Meta Muse；仍保留人工授权环节）。均已入 news/2026-12-20.md 第 501 轮 §1。

发布时间：2026-12-20 10:25 ｜ 作品ID：7721206434402173482 ｜ URL：https://www.toutiao.com/article/7721206434402173482/ ｜ 10 段 / 编辑器 614 字 ｜ 1 图 PNG 1440×899 ｜ 图注可见 ｜ 后台 202→203 ｜ 四硬 4/4 ｜ 自赞 1 ｜ 回评 1
