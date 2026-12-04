#!/usr/bin/env python3
"""Generate original candidate action cues, reproducibly and without downloads."""

import argparse
import json
import math
from pathlib import Path
import random

from synthesize_sfx import RATE, filtered_noise, write_wav


def taper(t, duration, attack, release):
    return max(0.0, min(1.0, t / attack, (duration - t) / release))


def wind_gust():
    duration = 1.5
    noise = filtered_noise(round(duration * RATE), 68101, 0.08, 0.0018)
    return [v * taper(i / RATE, duration, .40, .52) *
            (.68 + .32 * math.sin(math.pi * i / (duration * RATE)) ** 2)
            for i, v in enumerate(noise)]


def snow_roll():
    duration = 1.25
    noise = filtered_noise(round(duration * RATE), 68102, .19, .012)
    return [v * taper(i / RATE, duration, .08, .24) *
            (.38 + .62 * math.sin(math.pi * 3 * i / RATE) ** 2)
            for i, v in enumerate(noise)]


def liquid_flow(seed, duration, rising):
    count = round(duration * RATE)
    noise = filtered_noise(count, seed, .32, .025)
    rng = random.Random(seed + 1)
    bubbles = [(rng.uniform(.1, duration - .1), rng.uniform(440, 950), rng.uniform(.4, 1))
               for _ in range(round(duration * 16))]
    samples = []
    for i, value in enumerate(noise):
        t = i / RATE
        bubble = sum(a * math.sin(2 * math.pi * f * (t - start)) *
                     math.exp(-(t - start) * 65)
                     for start, f, a in bubbles if 0 <= t - start < .08)
        contour = .65 + (.35 * t / duration if rising else .2 * math.sin(math.pi * t / duration))
        samples.append(taper(t, duration, .08, .25) * contour * (value + .035 * bubble))
    return samples


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    destination = parser.parse_args().out
    destination.mkdir(parents=True, exist_ok=True)
    sounds = [
        ('wind-gust-v1.wav', wind_gust(), -20, 'Air movement with an onset and a tail.'),
        ('snow-roll-v1.wav', snow_roll(), -22, 'Soft granular friction while snow rolls.'),
        ('water-fill-v1.wav', liquid_flow(68103, 1.7, True), -22, 'Liquid collecting in a vessel.'),
        ('water-pour-v1.wav', liquid_flow(68105, 1.2, False), -22, 'Short liquid pour.'),
    ]
    records = []
    for name, samples, peak, role in sounds:
        measurement = write_wav(destination / name, samples, peak)
        records.append({'file': name, 'role': role, 'loopable': False,
                        'peak_target_dbfs': peak, 'review': 'audition-pending', **measurement})
    manifest = {'provenance': 'Original procedural audio, no recorded reference audio.',
                'generator': 'engine/scripts/synthesize_scene_sfx.py',
                'sample_rate': RATE, 'channels': 1, 'cues': records}
    (destination / 'scene-sfx-v1.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print(json.dumps(manifest, indent=2))


if __name__ == '__main__':
    main()
