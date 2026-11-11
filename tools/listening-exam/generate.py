"""Render editable four-part exam stimuli offline into a new review folder."""
import csv
import json
import os
import re
import subprocess
from datetime import datetime
from pathlib import Path

import numpy as np
import soundfile as sf
from project_speech import RATE, create_speaker

HERE = Path(__file__).resolve().parent
DATA = Path(os.environ.get("LISTENING_EXAM_DATA", HERE)).resolve()
SETTINGS = json.loads((DATA / "播放设置.json").read_text())
SPEED = SETTINGS["语速倍率"]
REPEATS = SETTINGS["每段播放次数"]
TURN_GAP = SETTINGS["对话换人秒数"]
ANSWER_GAPS = SETTINGS["四部分答题秒数"]
REPLAY_GAP = SETTINGS["重播前秒数"]


def silence(seconds):
    return np.zeros(round(seconds * RATE), dtype=np.float32)


def main():
    source = (DATA / "听力原稿.txt").read_text().strip()
    sections = re.split(r"^# ", source, flags=re.M)[1:]
    if not (0.5 <= SPEED <= 1.5 and len(ANSWER_GAPS) == 4
            and all(0 <= n <= 120 for n in [*ANSWER_GAPS, TURN_GAP, REPLAY_GAP])):
        raise ValueError("请检查语速和停顿设置。")
    if len(sections) != 4 or type(REPEATS) is not int or not 1 <= REPEATS <= 5:
        raise ValueError("请保留四个部分，播放次数至少为一次。")
    out = DATA / datetime.now().strftime("试听-%Y%m%d-%H%M%S-%f")
    out.mkdir()
    speak = create_speaker(SPEED)

    whole = []
    index = []
    elapsed = 0
    for part, section in enumerate(sections, 1):
        title, body = section.strip().split("\n", 1)
        items = re.split(r"\n\s*\n", body.strip())
        unit = "句" if part <= 2 else "段对话"
        track = [speak(f"{title}，共{len(items)}{unit}。"), silence(2)]
        elapsed += sum(map(len, track))
        for num, item in enumerate(items, 1):
            cue = f"第{num}题。" if part <= 2 else f"对话{num}。"
            start = elapsed / RATE
            lines = []
            for line in item.splitlines():
                role, words = ("A", line.strip()) if part <= 2 else line.strip().split(" ", 1)
                if lines:
                    lines.append(silence(TURN_GAP))
                lines.append(speak(words, role))
            stimulus = np.concatenate(lines)
            audio = [speak(cue), silence(0.5), stimulus]
            for _ in range(REPEATS - 1):
                audio.extend([silence(REPLAY_GAP), stimulus])
            audio.append(silence(ANSWER_GAPS[part - 1]))
            track.extend(audio)
            elapsed += sum(map(len, audio))
            index.append((f"P{part}-{num:02}", round(start, 2), round(elapsed / RATE, 2)))
        segment = np.concatenate(track)
        sf.write(out / f"P{part}.wav", segment, RATE, subtype="PCM_16")
        whole.append(segment)
    master = out / "全卷试听.wav"
    sf.write(master, np.concatenate(whole), RATE, subtype="PCM_16")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(master), "-b:a", "96k",
                    str(out / "全卷试听.mp3")], check=True)
    with (out / "题号时间表.csv").open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["材料编号", "全卷开始秒", "含答题停顿结束秒"])
        writer.writerows(index)
    (out / "本次原稿.txt").write_text(source + "\n")
    (out / "本次设置.json").write_text(json.dumps(SETTINGS, ensure_ascii=False, indent=2))
    print(out, flush=True)


if __name__ == "__main__":
    main()
