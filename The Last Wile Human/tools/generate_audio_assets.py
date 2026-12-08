"""Generate the original loopable music and UI sound assets for The Last Wile Human.

The generator intentionally uses only Python's standard library so the audio
can be rebuilt on the classroom/runtime machine without extra packages.
"""

from __future__ import annotations

import math
import random
import wave
from array import array
from pathlib import Path


SAMPLE_RATE = 44_100
TABLE_SIZE = 1 << 14
TABLE_MASK = TABLE_SIZE - 1
SINE = array(
    "f", (math.sin(2.0 * math.pi * index / TABLE_SIZE) for index in range(TABLE_SIZE))
)
OUTPUT_DIR = Path(__file__).resolve().parents[1] / "assets" / "audio"


def stereo_buffer(sample_count: int) -> tuple[array, array]:
    return array("f", [0.0]) * sample_count, array("f", [0.0]) * sample_count


def smoothstep(value: float) -> float:
    return value * value * (3.0 - 2.0 * value)


def envelope(
    index: int,
    sample_count: int,
    attack_samples: int,
    release_samples: int,
) -> float:
    if attack_samples and index < attack_samples:
        value = index / attack_samples
        return smoothstep(value)
    remaining = sample_count - index - 1
    if release_samples and remaining < release_samples:
        value = max(0.0, remaining / release_samples)
        return smoothstep(value)
    return 1.0


def pan_gains(pan: float) -> tuple[float, float]:
    angle = (max(-1.0, min(1.0, pan)) + 1.0) * math.pi / 4.0
    return math.cos(angle), math.sin(angle)


def add_tone(
    left: array,
    right: array,
    start_seconds: float,
    duration_seconds: float,
    frequency: float,
    amplitude: float,
    *,
    pan: float = 0.0,
    attack: float = 0.02,
    release: float = 0.20,
    harmonics: tuple[tuple[int, float], ...] = ((1, 1.0),),
    tremolo_rate: float = 0.0,
    tremolo_depth: float = 0.0,
    phase_offset: float = 0.0,
) -> None:
    total = len(left)
    start = round(start_seconds * SAMPLE_RATE)
    count = max(1, round(duration_seconds * SAMPLE_RATE))
    attack_samples = min(count, round(attack * SAMPLE_RATE))
    release_samples = min(count, round(release * SAMPLE_RATE))
    gain_left, gain_right = pan_gains(pan)
    phases = [phase_offset * TABLE_SIZE] * len(harmonics)
    increments = [
        frequency * multiple * TABLE_SIZE / SAMPLE_RATE for multiple, _ in harmonics
    ]
    normalizer = sum(abs(level) for _, level in harmonics) or 1.0
    tremolo_phase = phase_offset * TABLE_SIZE
    tremolo_increment = tremolo_rate * TABLE_SIZE / SAMPLE_RATE

    for local_index in range(count):
        target = start + local_index
        if target < 0 or target >= total:
            continue
        value = 0.0
        for harmonic_index, (_, level) in enumerate(harmonics):
            value += SINE[int(phases[harmonic_index]) & TABLE_MASK] * level
            phases[harmonic_index] += increments[harmonic_index]
        value /= normalizer
        env = envelope(
            local_index, count, attack_samples=attack_samples, release_samples=release_samples
        )
        if tremolo_rate:
            tremolo = 1.0 - tremolo_depth * (
                0.5 + 0.5 * SINE[int(tremolo_phase) & TABLE_MASK]
            )
            tremolo_phase += tremolo_increment
        else:
            tremolo = 1.0
        sample = value * amplitude * env * tremolo
        left[target] += sample * gain_left
        right[target] += sample * gain_right


def add_glissando(
    left: array,
    right: array,
    start_seconds: float,
    duration_seconds: float,
    start_frequency: float,
    end_frequency: float,
    amplitude: float,
    *,
    pan: float = 0.0,
    attack: float = 0.01,
    release: float = 0.08,
    vibrato_rate: float = 0.0,
    vibrato_depth: float = 0.0,
) -> None:
    start = round(start_seconds * SAMPLE_RATE)
    count = max(1, round(duration_seconds * SAMPLE_RATE))
    attack_samples = min(count, round(attack * SAMPLE_RATE))
    release_samples = min(count, round(release * SAMPLE_RATE))
    gain_left, gain_right = pan_gains(pan)
    phase = 0.0
    vibrato_phase = 0.0
    vibrato_increment = vibrato_rate * TABLE_SIZE / SAMPLE_RATE

    for local_index in range(count):
        target = start + local_index
        if target < 0 or target >= len(left):
            continue
        progress = local_index / max(1, count - 1)
        curved = smoothstep(progress)
        frequency = start_frequency * ((end_frequency / start_frequency) ** curved)
        if vibrato_rate:
            frequency *= 1.0 + vibrato_depth * SINE[int(vibrato_phase) & TABLE_MASK]
            vibrato_phase += vibrato_increment
        phase += frequency * TABLE_SIZE / SAMPLE_RATE
        breath = 0.76 * SINE[int(phase) & TABLE_MASK]
        breath += 0.24 * SINE[int(phase * 2.01) & TABLE_MASK]
        env = envelope(local_index, count, attack_samples, release_samples)
        sample = breath * amplitude * env
        left[target] += sample * gain_left
        right[target] += sample * gain_right


def add_cyclic_wind(
    left: array,
    right: array,
    *,
    seed: int,
    amplitude: float,
    anchors_per_second: float,
    pan: float,
    swell_rate: float,
    tone: float = 0.0,
) -> None:
    """Add cyclic value noise whose last segment joins its first segment."""
    rng = random.Random(seed)
    sample_count = len(left)
    seconds = sample_count / SAMPLE_RATE
    anchor_count = max(8, round(seconds * anchors_per_second))
    anchors = [rng.uniform(-1.0, 1.0) for _ in range(anchor_count)]
    gain_left, gain_right = pan_gains(pan)
    swell_phase = seed * 0.173 * TABLE_SIZE
    swell_increment = swell_rate * TABLE_SIZE / SAMPLE_RATE
    tone_phase = seed * 0.071 * TABLE_SIZE
    tone_increment = tone * TABLE_SIZE / SAMPLE_RATE

    for index in range(sample_count):
        position = index * anchor_count / sample_count
        anchor_index = int(position)
        fraction = smoothstep(position - anchor_index)
        first = anchors[anchor_index]
        second = anchors[(anchor_index + 1) % anchor_count]
        noise = first + (second - first) * fraction
        swell = 0.48 + 0.52 * (
            0.5 + 0.5 * SINE[int(swell_phase) & TABLE_MASK]
        )
        swell_phase += swell_increment
        if tone:
            noise *= 0.88 + 0.12 * SINE[int(tone_phase) & TABLE_MASK]
            tone_phase += tone_increment
        sample = noise * amplitude * swell
        left[index] += sample * gain_left
        right[index] += sample * gain_right


def add_soft_pulse(
    left: array,
    right: array,
    start_seconds: float,
    *,
    frequency: float,
    amplitude: float,
    pan: float = 0.0,
) -> None:
    add_glissando(
        left,
        right,
        start_seconds,
        0.48,
        frequency * 1.08,
        frequency * 0.72,
        amplitude,
        pan=pan,
        attack=0.006,
        release=0.38,
    )


def add_bird_phrase(
    left: array,
    right: array,
    start_seconds: float,
    *,
    pan: float,
    amplitude: float,
    base_frequency: float,
) -> None:
    """Create a distant, restrained two-note woodland call."""
    add_glissando(
        left,
        right,
        start_seconds,
        0.22,
        base_frequency,
        base_frequency * 1.42,
        amplitude,
        pan=pan,
        attack=0.025,
        release=0.08,
        vibrato_rate=7.0,
        vibrato_depth=0.007,
    )
    add_glissando(
        left,
        right,
        start_seconds + 0.31,
        0.31,
        base_frequency * 1.28,
        base_frequency * 0.91,
        amplitude * 0.72,
        pan=pan + 0.04,
        attack=0.025,
        release=0.13,
        vibrato_rate=6.2,
        vibrato_depth=0.006,
    )


def add_circular_echo(
    left: array,
    right: array,
    taps: tuple[tuple[float, float, float], ...],
) -> None:
    """Add quiet wraparound delay taps, preserving seamless loop boundaries."""
    original_left = array("f", left)
    original_right = array("f", right)
    sample_count = len(left)
    for delay_seconds, gain, crossfeed in taps:
        delay = round(delay_seconds * SAMPLE_RATE) % sample_count
        for index in range(sample_count):
            target = (index + delay) % sample_count
            left[target] += (
                original_left[index] * gain + original_right[index] * gain * crossfeed
            )
            right[target] += (
                original_right[index] * gain + original_left[index] * gain * crossfeed
            )


def normalize_stereo(
    left: array,
    right: array,
    *,
    target_rms: float,
    peak_limit: float,
) -> tuple[float, float, float]:
    square_sum = 0.0
    peak = 0.0
    for channel in (left, right):
        for value in channel:
            square_sum += value * value
            peak = max(peak, abs(value))
    rms = math.sqrt(square_sum / max(1, len(left) * 2))
    scale = min(target_rms / max(rms, 1e-9), peak_limit / max(peak, 1e-9))
    post_peak = 0.0
    post_square_sum = 0.0
    for channel in (left, right):
        for index, value in enumerate(channel):
            # Gentle saturation catches coincident pad and ambience peaks.
            shaped = math.tanh(value * scale * 1.08) / 1.08
            channel[index] = shaped
            post_peak = max(post_peak, abs(shaped))
            post_square_sum += shaped * shaped
    post_rms = math.sqrt(post_square_sum / max(1, len(left) * 2))
    return post_rms, post_peak, scale


def write_stereo_wav(path: Path, left: array, right: array) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wav_file:
        wav_file.setnchannels(2)
        wav_file.setsampwidth(2)
        wav_file.setframerate(SAMPLE_RATE)
        chunk_size = 32_768
        for chunk_start in range(0, len(left), chunk_size):
            chunk_end = min(len(left), chunk_start + chunk_size)
            pcm = array("h")
            for index in range(chunk_start, chunk_end):
                pcm.append(round(max(-1.0, min(1.0, left[index])) * 32_767))
                pcm.append(round(max(-1.0, min(1.0, right[index])) * 32_767))
            wav_file.writeframes(pcm.tobytes())


def write_mono_wav(path: Path, samples: array) -> None:
    peak = max(abs(value) for value in samples) or 1.0
    scale = 0.72 / peak
    pcm = array(
        "h",
        (
            round(max(-1.0, min(1.0, math.tanh(value * scale))) * 32_767)
            for value in samples
        ),
    )
    with wave.open(str(path), "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(SAMPLE_RATE)
        wav_file.writeframes(pcm.tobytes())


def render_lobby_music() -> tuple[array, array]:
    bpm = 72.0
    beat = 60.0 / bpm
    bar = beat * 4.0
    duration = bar * 16.0
    left, right = stereo_buffer(round(duration * SAMPLE_RATE))

    # A constant open fifth is the ruined world's dark horizon beneath the harmony.
    add_tone(
        left,
        right,
        0.0,
        duration,
        73.416,
        0.060,
        pan=-0.18,
        attack=2.8,
        release=2.8,
        harmonics=((1, 1.0), (2, 0.28), (3, 0.09)),
        tremolo_rate=0.075,
        tremolo_depth=0.22,
    )
    add_tone(
        left,
        right,
        0.0,
        duration,
        110.0,
        0.035,
        pan=0.22,
        attack=3.4,
        release=3.0,
        harmonics=((1, 1.0), (2, 0.18)),
        tremolo_rate=0.05,
        tremolo_depth=0.28,
        phase_offset=0.37,
    )

    chords = (
        (73.416, (146.832, 174.614, 220.0, 261.626, 329.628)),  # Dm(add9)
        (58.270, (116.541, 146.832, 174.614, 220.0, 293.665)),  # Bbmaj7
        (48.999, (97.999, 146.832, 174.614, 220.0, 233.082)),  # Gm9
        (55.0, (110.0, 164.814, 220.0, 233.082, 293.665)),  # Asus(b9)
        (87.307, (130.813, 146.832, 220.0, 261.626, 329.628)),  # Dm/F
        (65.406, (130.813, 164.814, 195.998, 293.665, 329.628)),  # C(add9)
        (58.270, (116.541, 146.832, 174.614, 220.0, 293.665)),  # Bbmaj7
        (55.0, (110.0, 164.814, 195.998, 277.183, 329.628)),  # A7
    )
    pad_harmonics = ((1, 1.0), (2, 0.26), (3, 0.08))
    for chord_index, (bass, notes) in enumerate(chords):
        start = chord_index * bar * 2.0
        duration_chord = bar * 2.0
        add_tone(
            left,
            right,
            start,
            duration_chord,
            bass,
            0.045,
            pan=-0.05,
            attack=1.5,
            release=1.7,
            harmonics=((1, 1.0), (2, 0.20)),
            tremolo_rate=0.10,
            tremolo_depth=0.15,
            phase_offset=chord_index * 0.13,
        )
        for note_index, frequency in enumerate(notes):
            pan = -0.58 + note_index * 0.29
            add_tone(
                left,
                right,
                start,
                duration_chord,
                frequency,
                0.026,
                pan=pan,
                attack=1.8 + note_index * 0.12,
                release=1.8,
                harmonics=pad_harmonics,
                tremolo_rate=0.08 + note_index * 0.011,
                tremolo_depth=0.20,
                phase_offset=0.09 * note_index,
            )

    # Sparse glass-like notes echo the gold light in the otherwise dark vista.
    melody = (
        (1.5, 587.330, -0.30),
        (3.0, 523.251, 0.18),
        (4.5, 440.000, 0.42),
        (6.5, 349.228, -0.18),
        (8.5, 329.628, 0.28),
        (10.0, 440.000, -0.36),
        (12.5, 466.164, 0.36),
        (14.0, 440.000, 0.08),
    )
    for bar_offset, frequency, pan in melody:
        start = bar_offset * bar
        add_tone(
            left,
            right,
            start,
            beat * 2.6,
            frequency,
            0.075,
            pan=pan,
            attack=0.02,
            release=beat * 2.15,
            harmonics=((1, 1.0), (2, 0.42), (3, 0.12), (5, 0.05)),
        )

    for bar_index in (1, 3, 5, 7, 9, 11, 13, 15):
        add_soft_pulse(
            left,
            right,
            bar_index * bar,
            frequency=63.0 if bar_index % 4 == 1 else 55.0,
            amplitude=0.115,
            pan=-0.08 if bar_index % 4 == 1 else 0.08,
        )

    add_cyclic_wind(
        left,
        right,
        seed=917,
        amplitude=0.022,
        anchors_per_second=19.0,
        pan=-0.42,
        swell_rate=3.0 / duration,
        tone=9.0 / duration,
    )
    add_cyclic_wind(
        left,
        right,
        seed=3141,
        amplitude=0.014,
        anchors_per_second=43.0,
        pan=0.48,
        swell_rate=5.0 / duration,
        tone=12.0 / duration,
    )
    add_circular_echo(
        left,
        right,
        ((0.19, 0.10, 0.10), (0.43, 0.065, 0.16), (0.79, 0.035, 0.24)),
    )
    return left, right


def render_gameplay_music() -> tuple[array, array]:
    bpm = 56.0
    beat = 60.0 / bpm
    bar = beat * 4.0
    duration = bar * 16.0
    left, right = stereo_buffer(round(duration * SAMPLE_RATE))

    # Quiet ground tones keep the harmony present without competing with play.
    add_tone(
        left,
        right,
        0.0,
        duration,
        73.416,
        0.041,
        pan=-0.20,
        attack=4.0,
        release=4.0,
        harmonics=((1, 1.0), (2, 0.17)),
        tremolo_rate=0.045,
        tremolo_depth=0.31,
    )
    add_tone(
        left,
        right,
        0.0,
        duration,
        110.0,
        0.021,
        pan=0.24,
        attack=4.5,
        release=4.2,
        harmonics=((1, 1.0), (2, 0.10)),
        tremolo_rate=0.031,
        tremolo_depth=0.35,
        phase_offset=0.41,
    )

    chords = (
        (73.416, (146.832, 174.614, 220.0, 329.628)),  # Dm(add9)
        (65.406, (130.813, 164.814, 195.998, 293.665)),  # C(add9)
        (58.270, (116.541, 146.832, 174.614, 220.0)),  # Bbmaj7
        (55.000, (110.0, 164.814, 220.0, 293.665)),  # Asus4
        (73.416, (146.832, 174.614, 220.0, 329.628)),
        (65.406, (130.813, 164.814, 195.998, 293.665)),
        (58.270, (116.541, 146.832, 174.614, 220.0)),
        (55.000, (110.0, 164.814, 195.998, 277.183)),  # soft A7 resolve
    )
    for chord_index, (bass, notes) in enumerate(chords):
        start = chord_index * bar * 2.0
        chord_duration = bar * 2.0
        add_tone(
            left,
            right,
            start,
            chord_duration,
            bass,
            0.026,
            pan=-0.03,
            attack=2.4,
            release=2.5,
            harmonics=((1, 1.0), (2, 0.14)),
            tremolo_rate=0.055,
            tremolo_depth=0.24,
            phase_offset=0.12 * chord_index,
        )
        for note_index, frequency in enumerate(notes):
            add_tone(
                left,
                right,
                start,
                chord_duration,
                frequency,
                0.015,
                pan=-0.50 + note_index * 0.33,
                attack=2.7 + note_index * 0.18,
                release=2.7,
                harmonics=((1, 1.0), (2, 0.18), (3, 0.04)),
                tremolo_rate=0.047 + 0.008 * note_index,
                tremolo_depth=0.27,
                phase_offset=0.08 * note_index,
            )

    # A five-note motif appears only occasionally, leaving plenty of silence.
    motif = (
        (2.5, 293.665, -0.25),
        (3.5, 261.626, 0.18),
        (6.5, 220.000, 0.31),
        (10.5, 261.626, -0.34),
        (13.5, 233.082, 0.24),
    )
    for bar_offset, frequency, pan in motif:
        add_tone(
            left,
            right,
            bar_offset * bar,
            beat * 2.7,
            frequency,
            0.034,
            pan=pan,
            attack=0.08,
            release=beat * 2.15,
            harmonics=((1, 1.0), (2, 0.24), (3, 0.05)),
            tremolo_rate=0.40,
            tremolo_depth=0.10,
        )

    add_cyclic_wind(
        left,
        right,
        seed=2219,
        amplitude=0.036,
        anchors_per_second=12.0,
        pan=-0.48,
        swell_rate=4.0 / duration,
        tone=8.0 / duration,
    )
    add_cyclic_wind(
        left,
        right,
        seed=7727,
        amplitude=0.020,
        anchors_per_second=74.0,
        pan=0.52,
        swell_rate=7.0 / duration,
        tone=13.0 / duration,
    )
    add_bird_phrase(
        left,
        right,
        bar * 3.2,
        pan=-0.72,
        amplitude=0.018,
        base_frequency=1420.0,
    )
    add_bird_phrase(
        left,
        right,
        bar * 8.7,
        pan=0.66,
        amplitude=0.014,
        base_frequency=1660.0,
    )
    add_bird_phrase(
        left,
        right,
        bar * 12.9,
        pan=-0.38,
        amplitude=0.012,
        base_frequency=1280.0,
    )
    add_circular_echo(
        left,
        right,
        ((0.23, 0.075, 0.12), (0.51, 0.045, 0.19), (0.91, 0.025, 0.28)),
    )
    return left, right


def render_ui_click() -> array:
    duration = 0.115
    count = round(duration * SAMPLE_RATE)
    samples = array("f", [0.0]) * count
    rng = random.Random(48271)
    phase_low = 0.0
    phase_high = 0.0
    previous_noise = 0.0
    for index in range(count):
        time = index / SAMPLE_RATE
        progress = index / max(1, count - 1)
        frequency_low = 270.0 - 110.0 * progress
        frequency_high = 1320.0 - 640.0 * smoothstep(progress)
        phase_low += frequency_low * TABLE_SIZE / SAMPLE_RATE
        phase_high += frequency_high * TABLE_SIZE / SAMPLE_RATE
        low = SINE[int(phase_low) & TABLE_MASK] * math.exp(-time * 38.0)
        high = SINE[int(phase_high) & TABLE_MASK] * math.exp(-time * 68.0)
        raw_noise = rng.uniform(-1.0, 1.0)
        filtered_noise = raw_noise - previous_noise * 0.82
        previous_noise = raw_noise
        tick = filtered_noise * math.exp(-time * 115.0)
        samples[index] = low * 0.44 + high * 0.30 + tick * 0.18
    return samples


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    jobs = (
        ("lobby_dark_horizon.wav", render_lobby_music, 0.105, 0.56),
        ("gameplay_whispering_wilds.wav", render_gameplay_music, 0.078, 0.48),
    )
    for filename, renderer, target_rms, peak_limit in jobs:
        print(f"Rendering {filename} ...", flush=True)
        left, right = renderer()
        rms, peak, _ = normalize_stereo(
            left, right, target_rms=target_rms, peak_limit=peak_limit
        )
        path = OUTPUT_DIR / filename
        write_stereo_wav(path, left, right)
        print(
            f"  {len(left) / SAMPLE_RATE:.3f}s, RMS {rms:.4f}, peak {peak:.4f}, "
            f"{path.stat().st_size / 1024 / 1024:.2f} MiB",
            flush=True,
        )

    click_path = OUTPUT_DIR / "ui_click.wav"
    write_mono_wav(click_path, render_ui_click())
    print(
        f"Rendered ui_click.wav (0.115s, {click_path.stat().st_size / 1024:.1f} KiB)",
        flush=True,
    )


if __name__ == "__main__":
    main()
