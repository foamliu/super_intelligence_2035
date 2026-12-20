# -*- coding: utf-8 -*-
"""paper2video 一键编排：
  ① 逐句 TTS + 时间轴（01_tts.py）
  ② 逐帧录制（web/record.mjs → out/frames）
  ③ MIDI 配乐 → FluidSynth 渲染（02_make_midi.py）
  ④ 合成 + 烧字幕（03_assemble.py）
  ⑤ 自审（04_review.py）

用法:
  python3 run_all.py --project <项目目录>                 # 全流程
  python3 run_all.py --project <项目目录> --skip-tts --skip-render --skip-music   # 只重合成
  可选: --fps 30  --music-volume 0.42  --frames-only（只渲染帧）
"""
import argparse, os, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))


def find_fluidsynth():
    env = os.environ.get("FLUIDSYNTH_EXE") or os.environ.get("FLUIDSYNTH")
    if env and os.path.exists(env):
        return env
    for c in ["fluidsynth", r"D:\Tools\fluidsynth\fluidsynth-v2.6.4-win10-x64-cpp11\bin\fluidsynth.exe"]:
        p = shutil.which(c) or (c if os.path.exists(c) else None)
        if p:
            return p
    return None


def find_soundfont():
    env = os.environ.get("SOUNDFONT") or os.environ.get("SOUNDFONT_PATH")
    cands = [env] if env else []
    cands += [
        r"D:\Tools\fluidsynth\soundfonts\MuseScore_General.sf3",
        os.path.expanduser("~/MuseScore_General.sf3"),
        "/usr/share/sounds/sf2/FluidR3_GM.sf2",
        "/usr/share/sounds/sf2/TimGM6mb.sf2",
        "/usr/share/soundfonts/default.sf2",
        "/usr/share/sounds/sf3/default-GM.sf3",
    ]
    for c in cands:
        if c and os.path.exists(c):
            return c
    return None


def step(msg):
    print("\n" + "=" * 70 + "\n" + msg + "\n" + "=" * 70)


def run(cmd, cwd=None):
    t = time.time()
    r = subprocess.run(cmd, cwd=cwd)
    if r.returncode != 0:
        raise SystemExit(f"步骤失败 rc={r.returncode}: {cmd}")
    return time.time() - t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--skip-tts", action="store_true")
    ap.add_argument("--skip-render", action="store_true")
    ap.add_argument("--skip-music", action="store_true")
    ap.add_argument("--frames-only", action="store_true")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--music-volume", type=float, default=0.42)
    a = ap.parse_args()
    P = os.path.abspath(a.project)
    py = sys.executable
    t_all = time.time()

    if not a.skip_tts:
        step("① 逐句 TTS + 时间轴")
        print(f"  {run([py, os.path.join(HERE, '01_tts.py'), '--project', P]):.1f}s")

    if not a.skip_render:
        step("② 逐帧录制（puppeteer + Chrome）")
        rec = os.path.join(P, "web", "record.mjs")
        cmd = ["node", rec, "--out", os.path.join(P, "out", "frames"), "--fps", str(a.fps)]
        chrome = os.environ.get("CHROME_EXE")
        if chrome:
            cmd += ["--chrome", chrome]
        dt = run(cmd, cwd=os.path.join(P, "web"))
        print(f"  {dt:.1f}s")

    if a.frames_only:
        print("\n--frames-only：停在此步")
        return

    if not a.skip_music:
        step("③ MIDI 配乐 → FluidSynth")
        run([py, os.path.join(HERE, "02_make_midi.py"), "--project", P])
        fl, sf = find_fluidsynth(), find_soundfont()
        if fl and sf:
            dt = run([fl, "-ni", "-g", "0.7", "-r", "44100",
                      "-F", os.path.join(P, "out", "music.wav"), sf,
                      os.path.join(P, "out", "music.mid")])
            print(f"  {dt:.1f}s → out/music.wav")
        else:
            print("  [WARN] 找不到 FluidSynth 或 SoundFont → 跳过配乐（成片将无人声以外音轨，或沿用旧 music.wav）")

    step("④ 合成 + 烧字幕")
    dt = run([py, os.path.join(HERE, "03_assemble.py"), "--project", P,
              "--fps", str(a.fps), "--music-volume", str(a.music_volume)])
    print(f"  {dt:.1f}s")

    step("⑤ 自审")
    dt = run([py, os.path.join(HERE, "04_review.py"), "--project", P])
    print(f"  {dt:.1f}s")

    print(f"\n全部完成，总耗时 {time.time() - t_all:.1f}s\n成品: {os.path.join(P, 'out', 'final.mp4')}")


if __name__ == "__main__":
    main()
