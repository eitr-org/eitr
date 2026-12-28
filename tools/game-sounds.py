#!/usr/bin/env python3
"""Synthesize Eitr Games' sound effects; --check verifies the committed WAV files match.

Every sound is generated here from plain tones and seeded noise, so the set is original,
has no third-party license and regenerates byte for byte.
"""
import argparse
import math
import random
import struct
import sys
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / 'quickshell/games/sounds'
RATE = 44100


def silence(seconds):
    return [0.0] * int(RATE * seconds)


def tone(frequency, seconds, decay, *, sweep=0.0, harmonics=((1, 1.0),), attack=0.002):
    samples = []
    phase = 0.0
    for index in range(int(RATE * seconds)):
        time = index / RATE
        current = frequency + sweep * time
        phase += 2 * math.pi * current / RATE
        envelope = min(1.0, time / attack) * math.exp(-time / decay)
        samples.append(envelope * sum(weight * math.sin(phase * multiple) for multiple, weight in harmonics))
    return samples


def noise(seconds, decay, seed, *, smooth=0.0, attack=0.001):
    generator = random.Random(seed)
    samples = []
    previous = 0.0
    for index in range(int(RATE * seconds)):
        time = index / RATE
        value = generator.uniform(-1, 1)
        previous = smooth * previous + (1 - smooth) * value
        samples.append(min(1.0, time / attack) * math.exp(-time / decay) * previous)
    return samples


def mix(*layers):
    length = max(len(layer) for layer, _ in layers)
    out = [0.0] * length
    for layer, gain in layers:
        for index, value in enumerate(layer):
            out[index] += value * gain
    return out


def sequence(*parts):
    out = []
    for offset, part in parts:
        start = int(RATE * offset)
        if len(out) < start + len(part):
            out.extend([0.0] * (start + len(part) - len(out)))
        for index, value in enumerate(part):
            out[start + index] += value
    return out


def wood(seed, pitch=620):
    return mix((tone(pitch, 0.09, 0.018, harmonics=((1, 1.0), (2.7, 0.35))), 0.7),
               (noise(0.05, 0.006, seed, smooth=0.55), 0.45))


def note(frequency, seconds=0.22):
    return tone(frequency, seconds, seconds / 3.2, harmonics=((1, 1.0), (2, 0.25), (3, 0.08)), attack=0.006)


SOUNDS = {
    'move': lambda: wood(1),
    'capture': lambda: sequence((0, wood(2, 560)), (0.055, wood(3, 470))),
    'check': lambda: sequence((0, note(880, 0.14)), (0.11, note(660, 0.2))),
    'stone': lambda: mix((tone(1350, 0.08, 0.012, harmonics=((1, 1.0), (2.4, 0.3))), 0.55),
                         (noise(0.04, 0.004, 4, smooth=0.2), 0.5)),
    'disc': lambda: mix((tone(240, 0.16, 0.035, sweep=-300), 0.8), (noise(0.06, 0.012, 5, smooth=0.7), 0.35)),
    'card': lambda: noise(0.09, 0.022, 6, smooth=0.35, attack=0.01),
    'deal': lambda: sequence(*((index * 0.045, noise(0.07, 0.016, 7 + index, smooth=0.35, attack=0.008))
                               for index in range(6))),
    'dice': lambda: sequence(*((offset, mix((tone(900 + 140 * index, 0.04, 0.008), 0.4),
                                            (noise(0.03, 0.006, 20 + index, smooth=0.3), 0.6)))
                               for index, offset in enumerate((0, 0.06, 0.1, 0.17, 0.21, 0.27)))),
    'tile': lambda: sequence((0, wood(30, 980)), (0.05, wood(31, 1040))),
    'tick': lambda: tone(1800, 0.035, 0.006),
    'flag': lambda: tone(1100, 0.08, 0.02, sweep=2600),
    'boom': lambda: mix((noise(0.7, 0.16, 40, smooth=0.93, attack=0.004), 1.6),
                        (tone(70, 0.6, 0.18, sweep=-40), 0.7)),
    'eat': lambda: tone(520, 0.1, 0.04, sweep=4200),
    'lock': lambda: mix((tone(160, 0.1, 0.025), 0.7), (noise(0.04, 0.008, 50, smooth=0.6), 0.3)),
    'line': lambda: sequence(*((index * 0.05, note(frequency, 0.16))
                               for index, frequency in enumerate((523.25, 659.25, 783.99)))),
    'win': lambda: sequence(*((index * 0.11, note(frequency, 0.34 if index == 3 else 0.2))
                              for index, frequency in enumerate((523.25, 659.25, 783.99, 1046.5)))),
    'lose': lambda: sequence(*((index * 0.16, note(frequency, 0.3))
                               for index, frequency in enumerate((392.0, 349.23, 311.13)))),
    'draw': lambda: sequence((0, note(587.33, 0.22)), (0.18, note(587.33, 0.26))),
}


def render(name):
    samples = SOUNDS[name]() + silence(0.01)
    peak = max(abs(value) for value in samples) or 1.0
    scale = 0.5 / peak
    frames = b''.join(struct.pack('<h', int(round(value * scale * 32767))) for value in samples)
    from io import BytesIO
    buffer = BytesIO()
    with wave.open(buffer, 'wb') as output:
        output.setnchannels(1)
        output.setsampwidth(2)
        output.setframerate(RATE)
        output.writeframes(frames)
    return buffer.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='fail if a committed sound differs')
    arguments = parser.parse_args()
    stale = []
    for name in SOUNDS:
        path = FOLDER / f'{name}.wav'
        data = render(name)
        if arguments.check:
            if not path.is_file() or path.read_bytes() != data:
                stale.append(path.relative_to(ROOT))
        else:
            FOLDER.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
    extra = sorted(path.name for path in FOLDER.glob('*.wav') if path.stem not in SOUNDS) if FOLDER.is_dir() else []
    if stale or extra:
        print('Run python3 tools/game-sounds.py: ' + ', '.join(map(str, stale + extra)), file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
