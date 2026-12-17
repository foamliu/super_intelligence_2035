# Draft · r446 · #374 Peter M. Kogge（#936 A Parallel Algorithm for the Efficient Solution of a General Class of Recurrence Equations @ IEEE TC 1973）

> 发送前落盘（`RESEARCH_MAIL_SPEC §4`）。

- **收件人**：Peter M. Kogge（University of Notre Dame，Ted H. McCourtney Professor of Computer Science and Engineering；#936 一作）
- **邮箱**：`kogge@nd.edu`（**A 级**：University of Notre Dame College of Engineering 官方人物页 <https://engineering.nd.edu/faculty/peter-kogge/> `HTTP 200` / 59,662 B 页内 `mailto:kogge@nd.edu` 明文，2026-12-17 21:0x 核验；旧主页 `www3.nd.edu/~kogge/` → `academicweb.nd.edu` 本轮 `403`）
- **语言**：英文（判据=英语姓名族属 Peter M. Kogge + 美国机构 University of Notre Dame）
- **论文**：#936 A Parallel Algorithm for the Efficient Solution of a General Class of Recurrence Equations（IEEE Transactions on Computers C-22(8):786–793, 1973-08，DOI `10.1109/TC.1973.5009159`）
- **主题**：`Recursive doubling and parallel prefix: three questions on recurrence circuits`
- **正文词数**：172 词（`wc -w` 实测 ≤200）
- **抗模板**：开头句 `I am Yang Liu, building checkers for LLM-proposed circuit transformations; my site is https://foamliu.github.io/.` 与 r439–r445 及本轮另两封不同；专属技术细节只对本文成立（`xi = f(bi, g(ai, xi-1))` / `ceil(log2 N)` / N-fold parallelism / linear recurrences, polynomial evaluation, max/min, tridiagonal systems / ILLIAC IV / closure condition on f and g）；落款严格两行 `Best regards,` / `Yang Liu`，其后无任何行；正文不含项目名/雇主。

---

Dear Professor Kogge,

I am Yang Liu, building checkers for LLM-proposed circuit transformations; my site is https://foamliu.github.io/.

I have been re-reading your 1973 IEEE Transactions on Computers paper, where recursive doubling solves recurrences xi = f(bi, g(ai, xi-1)) on N-fold parallelism in time proportional to ceil(log2 N), covering linear recurrences, polynomial evaluation, max/min, and tridiagonal systems. That closure condition on f and g is exactly what I try to verify when a generated rewrite claims to be an equivalent parallel form.

Three questions:
1. In modern prefix structures, at what fan-out or wiring-track cost does the Kogge-Stone depth advantage stop paying off against a Brent-Kung-like tree, and which metric should decide it?
2. What minimal algebraic conditions on f and g (distributivity, associativity-like properties) should a checker test before accepting a parallel reformulation as equivalent?
3. Among the applications in the paper, which showed the largest gap between the ceil(log2 N) bound and measured speedup on ILLIAC IV-class hardware, and what caused it?

Thank you for any comments.

Best regards,
Yang Liu
