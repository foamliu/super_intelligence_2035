# -*- coding: utf-8 -*-
"""④ 合成：PNG 序列 → mp4；配乐 + 逐句旁白混音（loudnorm）；烧字幕 → out/final.mp4

用法: python3 03_assemble.py --project <项目目录> [--fps 30] [--music-volume 0.42] [--skip-video]
依赖: ffmpeg / ffprobe
"""
import argparse, json, os, shutil, subprocess, sys

SUB_STYLE = ("FontName=Microsoft YaHei,FontSize=16,PrimaryColour=&H00FFFFFF,"
             "OutlineColour=&HBB000000,BackColour=&H88000000,BorderStyle=1,"
             "Outline=1.4,Shadow=0.5,MarginV=26")


def run(cmd, cwd=None):
    print("[ffmpeg]", " ".join(cmd[:8]), "...")
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=cwd)
    if p.returncode != 0:
        print(p.stdout[-1500:]); print(p.stderr[-2000:])
        raise SystemExit(f"ffmpeg failed rc={p.returncode}")
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default=".")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--music-volume", type=float, default=0.42)
    ap.add_argument("--skip-video", action="store_true")
    ap.add_argument("--title", default="")
    a = ap.parse_args()
    project = os.path.abspath(a.project)
    OUT = os.path.join(project, "out")

    tj = json.load(open(os.path.join(OUT, "timings.json"), encoding="utf-8"))
    total = tj["total"]
    lines = tj["lines"]
    paper = tj.get("paper", {})

    frames_dir = os.path.join(OUT, "frames")
    frames = sorted(f for f in os.listdir(frames_dir) if f.endswith(".png"))
    print(f"[assemble] frames={len(frames)}  total={total}s  fps={a.fps}")

    video_only = os.path.join(OUT, "video_only.mp4")
    if not a.skip_video:
        run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(a.fps),
             "-i", os.path.join(frames_dir, "f_%05d.png"),
             "-c:v", "libx264", "-preset", "medium", "-crf", "18",
             "-pix_fmt", "yuv420p", "-movflags", "+faststart", video_only])
        print("[assemble] video_only ok")

    # ---- 音频：配乐 + 逐句旁白 ----
    music = os.path.join(OUT, "music.wav")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", video_only]
    fparts, labels = [], []
    idx = 1
    if os.path.exists(music):
        cmd += ["-stream_loop", "-1", "-i", music]
        fparts.append(f"[{idx}:a]volume={a.music_volume},atrim=0:{total}[m]")
        labels.append("[m]"); idx += 1
    for i, ln in enumerate(lines):
        f = os.path.join(OUT, "tts", ln["id"] + ".mp3")
        cmd += ["-i", f]
        ms = int(round(ln["start"] * 1000))
        fparts.append(f"[{idx}:a]adelay={ms}|{ms}[v{i}]")
        labels.append(f"[v{i}]"); idx += 1
    fparts.append("".join(labels) + f"amix=inputs={len(labels)}:duration=longest:normalize=0,"
                  f"atrim=0:{total},loudnorm=I=-16:TP=-1.5:LRA=11[a]")
    audio_video = os.path.join(OUT, "video_audio.mp4")
    cmd += ["-filter_complex", ";".join(fparts), "-map", "0:v", "-map", "[a]",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
            "-t", f"{total:.3f}", audio_video]
    run(cmd)
    print("[assemble] audio mix ok")

    # ---- 烧字幕（cwd=out，相对路径） ----
    srt = os.path.join(OUT, "subs.srt")
    final = os.path.join(OUT, "final.mp4")
    title = a.title or ("论文解读 · " + paper.get("arxiv", ""))
    meta = ["-metadata", f"title={title}",
            "-metadata", "comment=Code-rendered explainer (Canvas + puppeteer + ffmpeg); "
                         "TTS: edge-tts; Music: mido MIDI + FluidSynth; "
                         f"Paper: {paper.get('arxiv', '')}"]
    if os.path.exists(srt):
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", "video_audio.mp4",
             "-vf", f"subtitles=subs.srt:force_style='{SUB_STYLE}'",
             "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
             "-c:a", "copy", "-movflags", "+faststart"] + meta + ["final.mp4"], cwd=OUT)
    else:
        shutil.copyfile(audio_video, final)
    print("[assemble] final.mp4:", final)


if __name__ == "__main__":
    main()
