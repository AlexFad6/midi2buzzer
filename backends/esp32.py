"""生成 ESP32 Arduino framework 的蜂鸣器乐谱。"""

from backends.arduino import render_tone_output


def render(tune, durt, midi_path, track_idx, source_info, quantize, output_format):
    return render_tone_output(
        tune, durt, midi_path, track_idx, source_info, quantize,
        "ESP32", output_format,
    )