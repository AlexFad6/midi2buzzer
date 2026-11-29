#!/usr/bin/env python3
"""把 MIDI 文件转换成 K230 蜂鸣器乐谱。"""

import argparse
from pathlib import Path

import mido

from backends import arduino, esp32, k230
from core.parser import choose_track, extract_track_notes
from core.timeline import (
    build_sequence,
    build_tempo_map,
    make_tick_to_sec,
    monophonic,
    quantize_notes,
    render,
)


def main():
    parser = argparse.ArgumentParser(description="MIDI → 蜂鸣器乐谱代码")
    parser.add_argument("midi", help="MIDI 文件路径")
    parser.add_argument(
        "--target",
        choices=("k230", "arduino", "esp32"),
        default=None,
        help="输出平台：k230、arduino 或 esp32",
    )
    parser.add_argument(
        "--format",
        choices=("h", "ino"),
        help="Arduino/ESP32 输出格式；默认分别为 h 和 ino",
    )
    parser.add_argument("--track", default="auto", help="轨道索引或 auto（默认）")
    parser.add_argument(
        "--quantize", type=int, default=16,
        help="量化精度：每拍分几份（4/8/16/32），默认 16",
    )
    parser.add_argument("--min-ms", type=int, default=30, help="最短音符毫秒，默认 30")
    parser.add_argument("--transpose", type=int, default=0, help="移调半音数，-12 为降八度")
    parser.add_argument("--list-tracks", action="store_true", help="列出所有轨道信息")
    parser.add_argument("--out", help="输出文件路径，默认同名并使用目标平台对应后缀")
    args = parser.parse_args()

    mid = mido.MidiFile(args.midi)
    tempo_map = build_tempo_map(mid)
    tick_to_sec = make_tick_to_sec(mid, tempo_map)
    tracks_notes = [extract_track_notes(track) for track in mid.tracks]

    if args.list_tracks:
        print(f"文件: {args.midi}  (ticks_per_beat={mid.ticks_per_beat})")
        for index, (track, notes) in enumerate(zip(mid.tracks, tracks_notes)):
            name = track.name or "(未命名)"
            if notes:
                average = sum(note[2] for note in notes) / len(notes)
                low = min(note[2] for note in notes)
                high = max(note[2] for note in notes)
                print(
                    f"  [{index}] {name}  音符数={len(notes)}"
                    f"  平均音高={average:.1f}  音域={low}-{high}"
                )
            else:
                print(f"  [{index}] {name}  音符数=0")
        return

    if args.target is None:
        parser.error("转换 MIDI 时必须指定 --target")
    if args.target == "k230" and args.format:
        parser.error("--format 仅适用于 arduino 和 esp32 target")

    index = choose_track(tracks_notes, args.track)
    notes = tracks_notes[index]
    if not notes:
        raise ValueError(f"轨道 {index} 没有音符，请用 --list-tracks 检查")

    mono_notes = monophonic(notes)
    quantized_notes, grid = quantize_notes(
        mono_notes, mid.ticks_per_beat, args.quantize
    )
    sequence = build_sequence(quantized_notes, grid)
    tune, durations = render(
        sequence, tick_to_sec, args.transpose, args.min_ms
    )

    track_name = mid.tracks[index].name or "(未命名)"
    average = sum(note[2] for note in notes) / len(notes)
    source_info = f"名称={track_name}, 平均音高={average:.1f}"
    backend = {"k230": k230, "arduino": arduino, "esp32": esp32}[args.target]
    output_format = args.format or {
        "k230": "py",
        "arduino": "h",
        "esp32": "ino",
    }[args.target]
    render_args = (tune, durations, args.midi, index, source_info, args.quantize)
    if args.target == "k230":
        code = backend.render(*render_args)
    else:
        code = backend.render(*render_args, output_format)

    output_path = (
        Path(args.out)
        if args.out
        else Path(args.midi).with_suffix(f".{output_format}")
    )
    with output_path.open("w", encoding="utf-8") as output_file:
        output_file.write(code)
    print(f"已写入 {output_path}（{len(tune)} 个音符，轨道 {index}）")


if __name__ == "__main__":
    main()
