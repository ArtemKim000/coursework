"""Synthetic temperature and CSV output."""

import csv
import math
import random
from pathlib import Path


def generate_readings(count=20000, seed=11, start=0):
    if count < 1:
        raise ValueError("Count must be positive")
    rng = random.Random(seed)
    values = []
    for second in range(start, start + count):
        temperature = (22 + 3*math.sin(second/87)
                       + 1.2*math.sin(second/137)
                       + rng.uniform(-0.15, 0.15))
        values.append(round(100 * temperature))
    return values


def save_csv(path, headings, rows):
    with Path(path).open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(headings)
        writer.writerows(rows)
