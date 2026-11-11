"""Shared offline Mandarin synthesis for Vinh teaching materials."""
from pathlib import Path
import os

HERE = Path(__file__).resolve().parent
MODEL = HERE / ".runtime/model"
os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")

import jieba
import numpy as np
import torch
from kokoro import KModel, KPipeline

RATE = 24000
DEFAULT_SPEED = 0.93
REPO = "hexgrad/Kokoro-82M-v1.1-zh"


def english(word):
    if word.strip().upper() == "ABC":
        return "ˈA bˈi sˈi"  # Kokoro's A token represents the English FACE vowel.
    raise ValueError(f"请先指定英文读音：{word}")


def create_speaker(speed=DEFAULT_SPEED):
    cache = HERE / ".cache"
    cache.mkdir(exist_ok=True)
    jieba.dt.tmp_dir = str(cache)
    torch.set_num_threads(4)
    torch.manual_seed(17)
    model = KModel(repo_id=REPO, config=str(MODEL / "config.json"),
                   model=str(MODEL / "kokoro-v1_1-zh.pth")).to("cpu").eval()
    pipe = KPipeline(lang_code="z", repo_id=REPO, model=model, en_callable=english)
    voices = {"A": str(MODEL / "voices/zf_001.pt"), "B": str(MODEL / "voices/zm_009.pt")}

    def speak(text, role="A"):
        if role == "C" and role not in voices:
            # Third character uses the same two licensed stock voices.
            voices[role] = 0.70 * pipe.load_voice(voices["A"]) + 0.30 * pipe.load_voice(voices["B"])
        chunks = [x.audio.detach().cpu().numpy() for x in pipe(text, voice=voices[role], speed=speed)]
        data = np.concatenate(chunks)
        peak = np.max(np.abs(data))
        if not np.isfinite(data).all() or peak < 0.005:
            raise ValueError(f"音频异常：{text}")
        return data * min(1, 0.94 / peak)

    return speak
