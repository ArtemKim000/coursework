"""Correctness checks, timing and separate memory measurements."""

import platform
import random
import statistics
import time
import tracemalloc
from data import generate_readings, save_csv
from structures import ALGORITHMS


def process(algorithm, capacity, readings):
    window = algorithm(capacity)
    checksum = 0
    for value in readings:
        window.add(value)
        total, maximum = window.query()
        checksum += total + maximum
    return checksum


def validate_stream(capacity, readings):
    windows = {name: cls(capacity) for name, cls in ALGORITHMS.items()}
    checksum = 0
    for value in readings:
        for window in windows.values():
            window.add(value)
        expected = windows["naive"].query()
        for name, window in windows.items():
            if window.query() != expected:
                raise AssertionError((capacity, name, value))
        checksum += sum(expected)
    return checksum


def measure_memory(algorithm, capacity, readings):
    tracemalloc.start()
    try:
        window = algorithm(capacity)
        checksum = 0
        for value in readings:
            window.add(value)
            total, maximum = window.query()
            checksum += total + maximum
        current, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    return current / 1024, peak / 1024, checksum


def run_benchmark(output, count=20000, repeats=5):
    if count < 1 or repeats < 1:
        raise ValueError("Count and repeats must be positive")
    readings = generate_readings(count)
    save_csv(output/"readings.csv", ("second", "temperature_c"),
             ((i, v/100) for i, v in enumerate(readings)))
    raw, summary, checks = [], [], []
    rng = random.Random(110)
    for capacity in (32, 128, 512, 2048):
        expected = validate_stream(capacity, readings)
        checks.append((capacity, count, len(ALGORITHMS), expected))
        samples = {name: [] for name in ALGORITHMS}
        for cls in ALGORITHMS.values():
            process(cls, capacity, readings[:1000])
        for repeat in range(1, repeats + 1):
            order = list(ALGORITHMS)
            rng.shuffle(order)
            for name in order:
                started = time.perf_counter_ns()
                checksum = process(ALGORITHMS[name], capacity, readings)
                us = (time.perf_counter_ns()-started) / 1000 / count
                assert checksum == expected
                samples[name].append(us)
                raw.append((capacity, name, repeat, us, checksum))
        for name, cls in ALGORITHMS.items():
            current, peak, checksum = measure_memory(cls, capacity, readings)
            assert checksum == expected
            values = samples[name]
            summary.append((capacity, name, statistics.median(values),
                            min(values), max(values), current, peak, checksum))
    save_csv(output/"timing_raw.csv",
             ("window", "algorithm", "repeat", "us_per_step", "checksum"), raw)
    save_csv(output/"summary.csv",
             ("window", "algorithm", "median_us", "min_us", "max_us",
              "current_kib", "peak_kib", "checksum"), summary)
    save_csv(output/"correctness.csv",
             ("window", "readings", "algorithms", "checksum"), checks)
    environment = (f"Python: {platform.python_version()}\n"
                   f"Platform: {platform.platform()}\n"
                   f"Readings: {count}; repeats: {repeats}\n"
                   "Seeds: data=11, order=110\n"
                   "Timer: perf_counter_ns; memory: separate tracemalloc run\n")
    (output/"environment.txt").write_text(environment, encoding="utf-8")
    return summary
