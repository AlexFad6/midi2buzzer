"""从 MIDI 轨道提取音符，并选择用于转换的轨道。"""


def extract_track_notes(track):
    """从一条 track 中提取 (start_tick, end_tick, note) 元组。"""
    notes = []
    notes_on = {}
    tick = 0
    last_tick = 0
    for message in track:
        tick += message.time
        last_tick = tick
        if message.type == "note_on" and message.velocity > 0:
            notes_on[message.note] = tick
        elif message.type == "note_off" or (
            message.type == "note_on" and message.velocity == 0
        ):
            if message.note in notes_on:
                start = notes_on.pop(message.note)
                notes.append((start, tick, message.note))

    for note, start in notes_on.items():
        notes.append((start, last_tick, note))
    notes.sort(key=lambda item: (item[0], item[1], item[2]))
    return notes


def choose_track(tracks_notes, track_arg):
    """自动选取平均音高最高且音符数量足够的轨道。"""
    if track_arg != "auto":
        index = int(track_arg)
        if index < 0 or index >= len(tracks_notes):
            raise ValueError(f"轨道索引 {index} 越界，共 {len(tracks_notes)} 轨")
        return index

    total = sum(len(notes) for notes in tracks_notes)
    candidates = []
    for index, notes in enumerate(tracks_notes):
        if not notes:
            continue
        average = sum(note[2] for note in notes) / len(notes)
        candidates.append((average, index, len(notes)))
    if not candidates:
        raise ValueError("MIDI 中没有任何音符")

    candidates.sort(reverse=True)
    for average, index, count in candidates:
        if count >= max(3, total * 0.05):
            return index
    return candidates[0][1]