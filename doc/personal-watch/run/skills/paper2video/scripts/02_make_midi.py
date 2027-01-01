# -*- coding: utf-8 -*-
"""② 生成配乐 MIDI（mido）→ 供 FluidSynth 渲染 wav。

风格：轻钢琴 + 弦乐 pad + 低音，Am–F–C–G 循环，84 BPM（可改 BPM/和弦）。
用法: python3 02_make_midi.py --project <项目目录> [--seconds 150] [--bpm 84]
产物: <project>/out/music.mid
"""
import argparse, json, os
import mido


def parse_args():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default=".")
    ap.add_argument("--seconds", type=float, default=0)
    ap.add_argument("--bpm", type=int, default=84)
    return ap.parse_args()


def main():
    a = parse_args()
    project = os.path.abspath(a.project)
    out = os.path.join(project, "out")
    os.makedirs(out, exist_ok=True)

    secs = a.seconds
    if secs <= 0:
        tj = os.path.join(out, "timings.json")
        if os.path.exists(tj):
            secs = json.load(open(tj, encoding="utf-8"))["total"] + 4
        else:
            secs = 150.0

    tpb, beat = 480, 480
    bar_beats = 4
    n_bars = int(secs / (bar_beats * 60.0 / a.bpm)) + 1
    mid = mido.MidiFile(ticks_per_beat=tpb)

    # pad（弦乐，program 48）
    tr = mido.MidiTrack(); mid.tracks.append(tr)
    tr.append(mido.MetaMessage("track_name", name="pad"))
    tr.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(a.bpm)))
    tr.append(mido.Message("program_change", channel=0, program=48, time=0))
    chords = [
        [57, 60, 64, 69],   # Am
        [53, 57, 60, 65],   # F
        [48, 52, 55, 60],   # C
        [43, 47, 50, 55],   # G
    ]
    for bar in range(n_bars):
        ch = chords[bar % 4]
        for n in ch:
            tr.append(mido.Message("note_on", channel=0, note=n, velocity=42, time=0))
        for i, n in enumerate(ch):
            tr.append(mido.Message("note_off", channel=0, note=n, velocity=0,
                                   time=bar_beats * beat if i == 0 else 0))

    # 钢琴分解和弦（program 0，channel 1）
    tr2 = mido.MidiTrack(); mid.tracks.append(tr2)
    tr2.append(mido.MetaMessage("track_name", name="piano"))
    tr2.append(mido.Message("program_change", channel=1, program=0, time=0))
    pat = [0, 1, 2, 3, 2, 1, 2, 3]
    for bar in range(n_bars):
        ch = chords[bar % 4]
        for i, k in enumerate(pat):
            n = ch[k] + 12
            tr2.append(mido.Message("note_on", channel=1, note=n,
                                    velocity=52 if i % 2 == 0 else 44, time=0))
            tr2.append(mido.Message("note_off", channel=1, note=n, velocity=0, time=beat // 2))

    # 低音（program 33，channel 2）
    tr3 = mido.MidiTrack(); mid.tracks.append(tr3)
    tr3.append(mido.MetaMessage("track_name", name="bass"))
    tr3.append(mido.Message("program_change", channel=2, program=33, time=0))
    roots = [45, 41, 36, 31]
    for bar in range(n_bars):
        r = roots[bar % 4]
        tr3.append(mido.Message("note_on", channel=2, note=r, velocity=58, time=0))
        tr3.append(mido.Message("note_off", channel=2, note=r, velocity=0, time=bar_beats * beat))

    path = os.path.join(out, "music.mid")
    mid.save(path)
    print(f"[02] midi saved: {path}  bars={n_bars}  length={mid.length:.1f}s  bpm={a.bpm}")


if __name__ == "__main__":
    main()
