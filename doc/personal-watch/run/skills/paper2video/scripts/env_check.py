# -*- coding: utf-8 -*-
"""工具链体检：缺什么装什么（建议开工前先跑一次）。

用法: python3 env_check.py [--project <项目目录>]
检查：python / pip 包（PIL numpy mido edge_tts）/ ffmpeg / ffprobe / node / chrome|chromium /
      puppeteer-core / fluidsynth / soundfont / 中文字体
"""
import argparse, importlib.util, os, shutil, subprocess, sys


def ok(msg):
    print("OK   ", msg)


def bad(msg):
    print("MISS ", msg)


def which_any(names):
    for n in names:
        p = shutil.which(n)
        if p:
            return p
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default=".")
    a = ap.parse_args()
    print(f"python {sys.version.split()[0]}  ({sys.executable})")

    for mod, pip in [("PIL", "pillow"), ("numpy", "numpy"), ("mido", "mido"),
                     ("edge_tts", "edge-tts")]:
        if importlib.util.find_spec(mod):
            ok(f"python 包: {mod}")
        else:
            bad(f"python 包: {mod}   →  pip install {pip}")

    for exe in ["ffmpeg", "ffprobe"]:
        p = which_any([exe])
        ok(f"{exe}: {p}") if p else bad(f"{exe}  →  apt install ffmpeg / 下载静态包")

    node = which_any(["node"])
    ok(f"node: {node}") if node else bad("node  →  apt install nodejs npm（或 nvm）")

    chrome = which_any(["google-chrome", "google-chrome-stable", "chromium", "chromium-browser",
                        "chrome", r"C:\Program Files\Google\Chrome\Application\chrome.exe"])
    ok(f"chrome: {chrome}") if chrome else bad("chrome/chromium  →  apt install chromium（或设 CHROME_EXE 指向已有 Chrome）")

    # puppeteer-core 是否已装（在项目 web/node_modules 或 skill web/node_modules）
    here = os.path.dirname(os.path.abspath(__file__))
    cands = [os.path.join(os.path.abspath(a.project), "web", "node_modules", "puppeteer-core"),
             os.path.join(os.path.dirname(here), "web", "node_modules", "puppeteer-core")]
    if any(os.path.isdir(c) for c in cands):
        ok("puppeteer-core 已装")
    else:
        bad("puppeteer-core 未装  →  cd <项目>/web && npm init -y && npm i puppeteer-core  (--no-audit --no-fund)")

    fl = which_any(["fluidsynth", r"D:\Tools\fluidsynth\fluidsynth-v2.6.4-win10-x64-cpp11\bin\fluidsynth.exe"])
    ok(f"fluidsynth: {fl}") if fl else bad("fluidsynth（可选，缺则无 BGM）  →  apt install fluidsynth fluid-soundfont-gm")

    sf_cands = [os.environ.get("SOUNDFONT", ""), os.path.expanduser("~/MuseScore_General.sf3"),
                "/usr/share/sounds/sf2/FluidR3_GM.sf2", "/usr/share/sounds/sf2/TimGM6mb.sf2",
                "/usr/share/soundfonts/default.sf2", "/usr/share/sounds/sf3/default-GM.sf3",
                r"D:\Tools\fluidsynth\soundfonts\MuseScore_General.sf3"]
    sf = next((c for c in sf_cands if c and os.path.exists(c)), None)
    ok(f"soundfont: {sf}") if sf else bad("soundfont（可选）  →  下载 MuseScore_General.sf3 并设 SOUNDFONT=<路径>")

    try:
        out = subprocess.run(["fc-list", ":lang=zh", "family"], capture_output=True, text=True,
                             encoding="utf-8", errors="replace").stdout
        has = bool(out.strip()) if out is not None else True
    except Exception:  # noqa: BLE001
        has = True   # 没有 fc-list 就不判（Windows 默认有微软雅黑）
    ok("中文字体可用（fc-list 有 zh 字体）") if has else bad(
        "中文字体缺失  →  apt install fonts-noto-cjk fonts-wqy-zenhei（字幕与画面都依赖）")

    print("\n提示：本机 Windows 已验证工具链 = Blender/FluidSynth/ffmpeg/Node+Chrome/sf3（见 code-render-video skill）。")
    print("      若本机装不了 node/chrome → 可只交 spec.py + 口播稿，把渲染交给 supervisor 在 Windows 本机代渲。")


if __name__ == "__main__":
    main()
