# -*- coding: utf-8 -*-
"""新建一个 paper2video 项目骨架：<dest>/{spec.py, web/*, out/}

用法:
  python3 new_project.py --dest <项目目录> [--arxiv 2612.26095] [--date 2026-12-20] [--force]
说明:
  - web/ 里的 lib.js/lib2.js/main.js/index.html/record.mjs 是公用引擎，**不用改**；
  - 你要改的只有：spec.py（文案） + web/scene1..5.js（画面）；
  - 完整可跑示例见本 skill 的 examples/2612_26095/（照抄再改最快）。
"""
import argparse, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)

ENGINE_FILES = ["lib.js", "lib2.js", "main.js", "index.html", "record.mjs"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dest", required=True)
    ap.add_argument("--arxiv", default="0000.00000")
    ap.add_argument("--date", default="")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    dest = os.path.abspath(a.dest)
    os.makedirs(os.path.join(dest, "web"), exist_ok=True)
    os.makedirs(os.path.join(dest, "out"), exist_ok=True)

    # 1) 公用引擎
    for f in ENGINE_FILES:
        src = os.path.join(SKILL, "web", f)
        dst = os.path.join(dest, "web", f)
        if os.path.exists(dst) and not a.force:
            print("  skip (exists):", dst)
        else:
            shutil.copyfile(src, dst)
            print("  copy:", dst)

    # 2) spec.py 骨架
    spec_dst = os.path.join(dest, "spec.py")
    if os.path.exists(spec_dst) and not a.force:
        print("  skip (exists):", spec_dst)
    else:
        tpl = open(os.path.join(HERE, "spec_template.py"), encoding="utf-8").read()
        tpl = tpl.replace("__ARXIV__", a.arxiv).replace("__DATE__", a.date)
        with open(spec_dst, "w", encoding="utf-8") as f:
            f.write(tpl)
        print("  write:", spec_dst)

    # 3) 场景占位（若 web/scene*.js 不存在则提示）
    missing = [f for f in ["scene1.js", "scene2.js", "scene3.js", "scene4.js", "scene5.js"]
               if not os.path.exists(os.path.join(dest, "web", f))]
    if missing:
        print("  ⚠️  还缺场景文件:", ", ".join(missing))
        print(f"     最快做法：把 {os.path.join(SKILL, 'examples', '2612_26095', 'web', 'scene*.js')} 拷过来再改")
    print(f"\n项目已建好: {dest}\n下一步: ①改 spec.py 的 SCENES（文案） ②改 web/scene*.js（画面）\n"
          f"        ③ python3 {HERE}/run_all.py --project {dest}")


if __name__ == "__main__":
    main()
