# -*- coding: utf-8 -*-
"""⑤ 自审：ffprobe（时长/流/分辨率）+ volumedetect（削波）+ 12 帧 contact sheet + 亮度抽样 → out/review/review.md

用法: python3 04_review.py --project <项目目录>
"""
import argparse, json, os, subprocess, sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:  # noqa: BLE001
    pass


def sh(cmd, **kw):
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", **kw)
    return p.returncode, p.stdout, p.stderr


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default=".")
    a = ap.parse_args()
    project = os.path.abspath(a.project)
    OUT = os.path.join(project, "out")
    REV = os.path.join(OUT, "review")
    os.makedirs(REV, exist_ok=True)
    final = os.path.join(OUT, "final.mp4")
    if not os.path.exists(final):
        raise SystemExit(f"缺 {final}（先跑 03_assemble.py）")

    tj = json.load(open(os.path.join(OUT, "timings.json"), encoding="utf-8"))
    total = tj["total"]
    paper = tj.get("paper", {})
    report = [f"# 自审报告 · {paper.get('arxiv', '')}", ""]

    # 1) ffprobe
    rc, out, err = sh(["ffprobe", "-v", "error", "-show_entries",
                       "format=duration,size,bit_rate:stream=index,codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels",
                       "-of", "json", final])
    info = json.loads(out)
    report += ["## 1. ffprobe", "```json", json.dumps(info, ensure_ascii=False, indent=1), "```", ""]

    # 2) volumedetect
    rc, out, err = sh(["ffmpeg", "-hide_banner", "-i", final, "-map", "0:a",
                       "-af", "volumedetect", "-f", "null", "-"])
    vol = [l.strip() for l in err.splitlines() if "volume" in l]
    report += ["## 2. volumedetect", "```"] + vol + ["```", ""]

    # 3) 抽帧 contact sheet（12 帧，取每段中点，避免踩到片尾）
    sheet_dir = os.path.join(REV, "sheet")
    os.makedirs(sheet_dir, exist_ok=True)
    times = [round(total * (i + 0.5) / 12.0, 2) for i in range(12)]
    files = []
    for i, t in enumerate(times):
        f = os.path.join(sheet_dir, f"s_{i:02d}.jpg")
        sh(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", final,
            "-frames:v", "1", "-q:v", "3", f])
        files.append(f)

    from PIL import Image, ImageDraw
    ims = [Image.open(f).convert("RGB").resize((480, 270)) for f in files if os.path.exists(f)]
    sheet = Image.new("RGB", (480 * 4, 270 * 3), (0, 0, 0))
    for i, im in enumerate(ims):
        x, y = (i % 4) * 480, (i // 4) * 270
        sheet.paste(im, (x, y))
        ImageDraw.Draw(sheet).text((x + 8, y + 6), f"{times[i]:.1f}s", fill=(255, 255, 255))
    sheet.save(os.path.join(REV, "contact_sheet.jpg"), quality=88)
    report += ["## 3. contact sheet", "![contact](contact_sheet.jpg)", ""]

    # 4) 亮度抽样
    report += ["## 4. 亮度抽样（meanRGB）", "", "| t(s) | mean lum | min | max |", "|--:|--:|--:|--:|"]
    dark = []
    for i, f in enumerate(files):
        if not os.path.exists(f):
            continue
        im = Image.open(f).convert("L").resize((80, 45))
        px = list(im.tobytes())
        mean = sum(px) / len(px)
        report.append(f"| {times[i]:.1f} | {mean:.1f} | {min(px)} | {max(px)} |")
        if mean < 6.0:
            dark.append(times[i])
    report += ["", f"- 疑似黑帧时间点: {dark if dark else '无'}", ""]

    # 5) 交付物清单
    report += ["## 5. 交付物清单", ""]
    for fn in ["final.mp4", "video_only.mp4", "video_audio.mp4", "music.wav", "music.mid",
               "subs.srt", "timings.json"]:
        p = os.path.join(OUT, fn)
        if os.path.exists(p):
            report.append(f"- OK  {fn}  ({os.path.getsize(p)/1024:.0f} KB)")
    report += ["", "## 6. 已知说明", "",
               "- 画面为自绘 Canvas 动画，未使用论文原图；数字均出自论文摘要/正文（作者自报，未复现）。",
               "- 示意图（非实测数据）已在片中标注「示意」。",
               "- 音频：TTS edge-tts + mido/FluidSynth BGM，loudnorm I=-16:TP=-1.5。",
               ""]
    md = "\n".join(report)
    with open(os.path.join(REV, "review.md"), "w", encoding="utf-8") as f:
        f.write(md)
    print(md[:1500])
    print("...\n[review] ->", os.path.join(REV, "review.md"))


if __name__ == "__main__":
    main()
