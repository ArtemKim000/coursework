"""Coursework 11: stream structures and a synthetic forecast example."""

import argparse
from pathlib import Path
from data import save_csv
from experiments import run_benchmark
from forecast import run_forecast
from structures import ALGORITHMS


def control(output):
    values = [5, -2, 7, 7, 0, 12, -9]
    windows = {name: cls(3) for name, cls in ALGORITHMS.items()}
    rows = []
    for step, value in enumerate(values, 1):
        answers = []
        for window in windows.values():
            window.add(value)
            answers.append(window.query())
        assert all(answer == answers[0] for answer in answers)
        total, maximum = answers[0]
        rows.append((step, value, total, maximum))
        print(f"step={step} add={value:3} sum={total:3} max={maximum:3}")
    save_csv(output/"control.csv", ("step", "value", "sum", "max"), rows)


def run(output, count=20000, repeats=5):
    output.mkdir(parents=True, exist_ok=True)
    print("CONTROL: capacity=3; all five methods agree")
    control(output)
    print("\nBENCHMARK: one step = add + sum + maximum")
    for size, name, median, low, high, current, peak, _ in run_benchmark(
            output, count, repeats):
        print(f"w={size:4} {name:7} {median:8.4f} us/step {peak:7.2f} KiB")
    print("\nSYNTHETIC FORECAST")
    for key, value in run_forecast(output).items():
        print(key, "=", value)
    print("\nDone. Results:", output.resolve())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("results_new"))
    parser.add_argument("--count", type=int, default=20000)
    parser.add_argument("--repeats", type=int, default=5)
    args = parser.parse_args()
    run(args.output, args.count, args.repeats)
