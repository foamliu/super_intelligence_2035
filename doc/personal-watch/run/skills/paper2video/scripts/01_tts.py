# -*- coding: utf-8 -*-
"""① 逐句 TTS（edge-tts）→ 实测每句时长 → 生成时间轴 timings.json / web/timings.js / subs.srt

用法: python3 01_tts.py --project <项目目录> [--force]
产物（都在 <project> 下）:
  out/tts/<line_id>.mp3
  out/timings.json     场景 [start,end) + 每句 [start,end)  （动画 & 字幕共用）
  web/timings.js       window.TIMINGS = {...}（动画读它）
  out/subs.srt         烧录用字幕（按标点自动断句，≤20 字/条）

时长口径：片长目标 [TARGET_MIN, TARGET_MAX]（spec.py 里配，默认 120–180s = 2–3 分钟）。
  文案太多导致 natural > TARGET_MAX → 自动压缩停顿仍超 → 打印警告（请精简文案或把 RATE 调快）。
"""
import argparse, asyncio, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from spec_loader import load_spec, g  # noqa: E402


def ffprobe_dur(path):
    p = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", path], capture_output=True, text=True)
    try:
        return float(p.stdout.strip())
    except Exception:  # noqa: BLE001
        return 0.0


async def _synth(text, voice, rate, path):
    import edge_tts
    comm = edge_tts.Communicate(text, voice, rate=rate)
    with open(path, "wb") as f:
        async for ch in comm.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])


def synth_all(project, spec, force=False):
    tts_dir = os.path.join(project, "out", "tts")
    os.makedirs(tts_dir, exist_ok=True)
    voice = g(spec, "VOICE", "zh-CN-XiaoxiaoNeural")
    rate = g(spec, "RATE", "+0%")
    todo = []
    for sc in spec.SCENES:
        for lid, text in sc["lines"]:
            path = os.path.join(tts_dir, lid + ".mp3")
            if force or not os.path.exists(path) or os.path.getsize(path) < 2000:
                todo.append((lid, text, path))

    async def worker():
        for lid, text, path in todo:
            for _ in range(3):
                try:
                    await _synth(text, voice, rate, path)
                    if os.path.getsize(path) > 2000:
                        print(f"  tts ok  {lid}  {os.path.getsize(path)//1024} KB")
                        break
                except Exception as e:  # noqa: BLE001
                    print(f"  tts retry {lid}: {e}")
                    await asyncio.sleep(1.5)

    if todo:
        asyncio.run(worker())
    else:
        print("  tts: 全部已存在（--force 可重生成）")

    durs = {}
    for sc in spec.SCENES:
        for lid, _ in sc["lines"]:
            p = os.path.join(tts_dir, lid + ".mp3")
            durs[lid] = ffprobe_dur(p)
            if durs[lid] <= 0.05:
                raise SystemExit(f"TTS 时长取不到: {p}（edge-tts 失败？换网络/代理或检查音频文件）")
    return durs


def layout(spec, durs, gap_line, gap_scene, lead_in, tail):
    """把每句按顺序摆上时间轴 → (total, scenes, lines)"""
    cursor = lead_in
    scenes, lines = [], []
    first = True
    for sc in spec.SCENES:
        if not first:
            cursor += gap_scene
        first = False
        s_start = max(0.0, cursor - 0.45)   # 画面比声音早 0.45s 入场
        for lid, _ in sc["lines"]:
            d = durs[lid]
            lines.append({"id": lid, "start": round(cursor, 3),
                          "end": round(cursor + d, 3), "scene": sc["id"]})
            cursor += d + gap_line
        cursor -= gap_line
        scenes.append({"id": sc["id"], "label": sc["label"],
                       "start": round(s_start, 3), "end": round(cursor + 0.55, 3)})
    return cursor + tail, scenes, lines


def fit_timeline(spec, durs):
    tmin = float(g(spec, "TARGET_MIN", 120.0))
    tmax = float(g(spec, "TARGET_MAX", 180.0))
    gl, gs = g(spec, "GAP_LINE", 0.42), g(spec, "GAP_SCENE", 1.05)
    li, tl = g(spec, "LEAD_IN", 1.2), g(spec, "TAIL", 3.2)
    total, scenes, lines = layout(spec, durs, gl, gs, li, tl)
    print(f"  natural total = {total:.2f}s  (target {tmin:.0f}-{tmax:.0f}s)")

    # 太短 → 先加片尾（最多 +2.5s），再摊到场景间隔
    if total < tmin:
        extra = tmin - total
        add = min(extra, 2.5)
        tl += add; extra -= add
        if extra > 0:
            gs += extra / max(1, len(spec.SCENES) - 1)
        total, scenes, lines = layout(spec, durs, gl, gs, li, tl)

    # 太长 → 压停顿（gl>=0.18, gs>=0.45, tl>=1.0, li>=0.5）
    while total > tmax and (gl > 0.18 or gs > 0.45 or tl > 1.0 or li > 0.5):
        gl = max(0.18, gl - 0.02)
        gs = max(0.45, gs - 0.03)
        tl = max(1.0, tl - 0.05)
        li = max(0.5, li - 0.05)
        total, scenes, lines = layout(spec, durs, gl, gs, li, tl)
    if total > tmax:
        print(f"  [WARN] 文案偏长：压停顿后仍 {total:.1f}s > {tmax:.0f}s；"
              f"请精简 SCENES 文案，或把 spec.RATE 调到 +5%")
    return round(total, 2), scenes, lines


# ---------- 字幕断句：整句优先，不跨句合并 ----------
def split_cues(text, max_len=20):
    clauses = [c for c in re.split(r"(?<=[。；？！])", text) if c.strip()]
    cues = []
    for cl in clauses:
        if len(cl) <= max_len:
            cues.append(cl)
            continue
        parts = [p for p in re.split(r"(?<=[，：])", cl) if p.strip()]
        buf = ""
        for p in parts:
            if len(buf) + len(p) <= max_len:
                buf += p
            else:
                if buf:
                    cues.append(buf)
                while len(p) > max_len:
                    cues.append(p[:max_len]); p = p[max_len:]
                buf = p
        if buf:
            cues.append(buf)
    return [c.strip("，。；：") if len(c) > 1 else c for c in cues]


def fmt_ts(t):
    ms = int(round(t * 1000))
    h, rem = divmod(ms, 3600_000)
    m, rem = divmod(rem, 60_000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def build_srt(spec, lines, out_path):
    idx, out = 1, []
    for ln in lines:
        text = next(t for sc in spec.SCENES for lid, t in sc["lines"] if lid == ln["id"])
        cues = split_cues(text)
        w = sum(len(c) for c in cues)
        t = ln["start"]
        for c in cues:
            d = (ln["end"] - ln["start"]) * (len(c) / max(1, w))
            out.append(f"{idx}\n{fmt_ts(t)} --> {fmt_ts(min(ln['end'], t + d))}\n{c}\n")
            idx += 1; t += d
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    return idx - 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default=".")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    project = os.path.abspath(a.project)
    spec = load_spec(project)

    durs = synth_all(project, spec, a.force)
    total, scenes, lines = fit_timeline(spec, durs)

    data = {"total": total, "voice": g(spec, "VOICE", "zh-CN-XiaoxiaoNeural"),
            "paper": g(spec, "PAPER", {}), "scenes": {}, "lines": lines}
    for s in scenes:
        data["scenes"][s["id"]] = {"start": s["start"], "end": s["end"], "label": s["label"]}

    out_dir = os.path.join(project, "out")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "timings.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    with open(os.path.join(project, "web", "timings.js"), "w", encoding="utf-8") as f:
        f.write("window.TIMINGS = " + json.dumps(data, ensure_ascii=False) + ";\n")
    n = build_srt(spec, lines, os.path.join(out_dir, "subs.srt"))

    print(f"  total={total}s  scenes={len(scenes)}  lines={len(lines)}  srt_cues={n}")
    for s in scenes:
        print(f"   {s['id']}  {s['start']:6.2f} -> {s['end']:6.2f}  {s['label']}")
    for ln in lines:
        print(f"   {ln['id']:5s} {ln['start']:6.2f} -> {ln['end']:6.2f}")


if __name__ == "__main__":
    main()
