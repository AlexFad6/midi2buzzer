"""MIDI 节拍、音符时序与单音序列处理。"""

import mido


def note_to_freq(note: int) -> int:
    """MIDI 音高编号转换为频率 (Hz)，标准 A4=440Hz。"""
    return round(440.0 * (2 ** ((note - 69) / 12)))


def build_tempo_map(mid):
    """收集 set_tempo 事件，返回按绝对 tick 排序的 (tick, µs/beat) 列表。"""
    tempo_map = [(0, 500000)]
    for track in mid.tracks:
        tick = 0
        for message in track:
            tick += message.time
            if message.type == "set_tempo":
                tempo_map.append((tick, message.tempo))
    tempo_map.sort(key=lambda item: item[0])

    merged = []
    for tick, tempo in tempo_map:
        if merged and merged[-1][0] == tick:
            merged[-1] = (tick, tempo)
        else:
            merged.append((tick, tempo))
    return merged


def make_tick_to_sec(mid, tempo_map):
    """返回绝对 tick 到秒的转换函数，正确处理速度变化。"""
    ticks_per_beat = mid.ticks_per_beat

    def tick_to_sec(tick):
        seconds = 0.0
        previous_tick = 0
        previous_tempo = tempo_map[0][1]
        for tempo_tick, tempo in tempo_map:
            if tempo_tick >= tick:
                break
            seconds += mido.tick2second(
                tempo_tick - previous_tick, ticks_per_beat, previous_tempo
            )
            previous_tick = tempo_tick
            previous_tempo = tempo
        seconds += mido.tick2second(
            tick - previous_tick, ticks_per_beat, previous_tempo
        )
        return seconds

    return tick_to_sec


def monophonic(notes):
    """同一时刻只保留最高音，并截断重叠。"""
    from collections import defaultdict

    groups = defaultdict(list)
    for start, end, note in notes:
        groups[start].append((end, note))

    events = []
    for start in sorted(groups):
        end, note = max(groups[start], key=lambda item: item[1])
        events.append((start, end, note))

    result = []
    for index, (start, end, note) in enumerate(events):
        if index + 1 < len(events):
            end = min(end, events[index + 1][0])
        if end <= start:
            end = start + 1
        result.append((start, end, note))
    return result


def quantize_notes(notes, ticks_per_beat, quantize):
    """量化到 1/quantize 拍网格，并再次去除同起点重复音符。"""
    grid = max(1, int(round(ticks_per_beat * 4.0 / quantize)))
    quantized = []
    for start, end, note in notes:
        quantized_start = int(round(start / grid)) * grid
        quantized_end = int(round(end / grid)) * grid
        if quantized_end <= quantized_start:
            quantized_end = quantized_start + grid
        quantized.append((quantized_start, quantized_end, note))

    quantized.sort(key=lambda item: (item[0], item[1], item[2]))
    result = []
    index = 0
    while index < len(quantized):
        start = quantized[index][0]
        group = []
        while index < len(quantized) and quantized[index][0] == start:
            group.append(quantized[index])
            index += 1
        _, end, note = max(group, key=lambda item: item[2])
        result.append((start, end, note))

    for index in range(len(result) - 1):
        start, end, note = result[index]
        if end > result[index + 1][0]:
            result[index] = (start, result[index + 1][0], note)
    return result, grid


def build_sequence(notes, grid):
    """生成 (note 或 0, start_tick, duration_ticks) 序列，并插入休止符。"""
    sequence = []
    cursor = 0
    for start, end, note in notes:
        if start > cursor:
            sequence.append((0, cursor, start - cursor))
        note_start = max(start, cursor)
        duration = max(end - note_start, grid)
        sequence.append((note, note_start, duration))
        cursor = note_start + duration
    return sequence


def render(sequence, tick_to_sec, transpose, min_ms):
    """把 tick 序列转换为频率和时长 (毫秒) 两个数组。"""
    tune = []
    durations = []
    for note, start, duration in sequence:
        duration_seconds = tick_to_sec(start + duration) - tick_to_sec(start)
        duration_ms = max(int(round(duration_seconds * 1000)), min_ms)

        if note == 0:
            tune.append(0)
        else:
            transposed_note = max(0, min(127, note + transpose))
            frequency = note_to_freq(transposed_note)
            tune.append(max(40, min(5000, frequency)))
        durations.append(duration_ms)
    return tune, durations