# -*- coding: utf-8 -*-
"""按行号替换生成中文版 main.tex（不改原文其它行）。"""
import io
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "tex_src", "agent_skill_effectiveness.tex")
OUT = os.path.join(HERE, "tex_zh", "main.tex")

import zh_map  # noqa: E402

with io.open(SRC, encoding="utf-8", newline="") as f:
    lines = f.read().split("\n")

ranges = sorted(zh_map.RANGES, key=lambda r: r[0])
out = []
i = 0
idx = 0
while i < len(lines):
    if idx < len(ranges) and ranges[idx][0] == i + 1:
        start, end, text = ranges[idx]
        # 写入时每个反斜杠曾被转义成两个，这里还原一层
        text = text.replace("\\\\", "\\")
        out.extend(text.split("\n"))
        i = end
        idx += 1
    else:
        out.append(lines[i])
        i += 1
assert idx == len(ranges), "unapplied ranges: %r" % (ranges[idx:],)

# 叠加行内替换（不改变行数）
for old, new in zh_map.SUBS:
    hits = [k for k, l in enumerate(out) if old in l]
    assert len(hits) == 1, "SUB %r matched %d lines" % (old, len(hits))
    out[hits[0]] = out[hits[0]].replace(old, new)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
# 修正：中译里写表格/矩阵行尾时只留了一个反斜杠，补成行分隔符 \\
for k, l in enumerate(out):
    s = l.rstrip()
    if s.endswith("\\") and not s.endswith("\\\\"):
        out[k] = s + "\\" + l[len(s):]
with io.open(OUT, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(out))
print("wrote %s (%d lines, %d ranges)" % (OUT, len(out), len(ranges)))
