"""Synthesize The Last Wile Human's original action sound effects as mono PCM WAVs."""

from __future__ import annotations

import math
import random
import struct
import wave
from pathlib import Path

SAMPLE_RATE = 44_100
OUTPUT_DIR = Path(__file__).resolve().parents[1] / "assets" / "audio" / "actions"


def add_noise(
    samples: list[float], start: float, duration: float, gain: float,
    low_hz: float, high_hz: float, *, attack: float = 0.003, decay: float = 4.0,
) -> None:
    """Add a band-limited burst with a short attack and a decaying tail."""
    rng = random.Random(917 + round(start * SAMPLE_RATE))
    offset = round(start * SAMPLE_RATE)
    fast = slow = 0.0
    fast_step = 1.0 - math.exp(-math.tau * high_hz / SAMPLE_RATE)
    slow_step = 1.0 - math.exp(-math.tau * low_hz / SAMPLE_RATE)
    for i in range(round(duration * SAMPLE_RATE)):
        t = i / SAMPLE_RATE
        white = rng.uniform(-1.0, 1.0)
        fast += fast_step * (white - fast)
        slow += slow_step * (white - slow)
        envelope = min(t / attack, (duration - t) / 0.008, 1.0)
        samples[offset + i] += gain * (fast - slow) * envelope * math.exp(-decay * t / duration)


def add_tone(
    samples: list[float], start: float, duration: float, gain: float,
    from_hz: float, to_hz: float,
) -> None:
    offset = round(start * SAMPLE_RATE)
    for i in range(round(duration * SAMPLE_RATE)):
        t = i / SAMPLE_RATE
        phase = math.tau * (from_hz * t + (to_hz - from_hz) * t * t / (2 * duration))
        envelope = min(t / 0.002, (duration - t) / 0.008, 1.0)
        samples[offset + i] += gain * math.sin(phase) * envelope * math.exp(-5.0 * t / duration)


def render_sounds() -> dict[str, list[float]]:
    sounds = {
        name: [0.0] * round(seconds * SAMPLE_RATE)
        for name, seconds in {
            "axe_chop": 0.24,
            "pickaxe_strike": 0.29,
            "fishing_cast": 0.37,
            "fishing_bite": 0.25,
            "attack_swing": 0.19,
            "attack_hit": 0.17,
        }.items()
    }

    chop = sounds["axe_chop"]
    add_noise(chop, 0.0, 0.19, 0.85, 240, 2600)
    add_tone(chop, 0.0, 0.15, 0.50, 210, 113)
    add_tone(chop, 0.0, 0.095, 0.21, 530, 331)
    add_noise(chop, 0.046, 0.17, 0.24, 550, 2400)

    strike = sounds["pickaxe_strike"]
    add_noise(strike, 0.0, 0.16, 0.88, 760, 7600)
    add_tone(strike, 0.0, 0.27, 0.34, 1640, 1633)
    add_tone(strike, 0.0, 0.15, 0.26, 2710, 2692)
    add_tone(strike, 0.0, 0.088, 0.21, 620, 410)
    add_noise(strike, 0.042, 0.22, 0.28, 950, 4500)

    cast = sounds["fishing_cast"]
    add_noise(cast, 0.0, 0.15, 0.45, 800, 3300, attack=0.045, decay=2.0)
    add_noise(cast, 0.11, 0.24, 0.75, 400, 4900, decay=3.2)
    add_tone(cast, 0.11, 0.125, 0.24, 235, 100)
    add_tone(cast, 0.16, 0.11, 0.15, 385, 710)
    add_tone(cast, 0.20, 0.13, 0.11, 610, 1010)

    bite = sounds["fishing_bite"]
    add_noise(bite, 0.0, 0.12, 0.32, 750, 5200)
    add_tone(bite, 0.0, 0.105, 0.48, 680, 1050)
    add_noise(bite, 0.081, 0.16, 0.43, 680, 5200)
    add_tone(bite, 0.081, 0.15, 0.48, 1050, 1570)

    swing = sounds["attack_swing"]
    add_noise(swing, 0.0, 0.18, 0.95, 160, 2850, attack=0.066, decay=2.0)
    add_noise(swing, 0.029, 0.14, 0.46, 600, 5600, attack=0.040, decay=2.5)

    hit = sounds["attack_hit"]
    add_noise(hit, 0.0, 0.14, 0.60, 280, 4500)
    add_tone(hit, 0.0, 0.15, 0.66, 162, 59)
    add_tone(hit, 0.0, 0.072, 0.17, 428, 198)
    return sounds


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, samples in render_sounds().items():
        scale = 0.86 * 32767 / max(map(abs, samples))
        pcm = struct.pack(f"<{len(samples)}h", *(round(sample * scale) for sample in samples))
        path = OUTPUT_DIR / f"{name}.wav"
        with wave.open(str(path), "wb") as wav:
            wav.setparams((1, 2, SAMPLE_RATE, 0, "NONE", "not compressed"))
            wav.writeframes(pcm)
        print(f"{path.name}: {len(samples) / SAMPLE_RATE:.2f}s")


if __name__ == "__main__":
    main()
