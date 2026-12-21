"""Learning a one-step temperature forecast from a sliding mean."""

import math
from data import generate_readings, save_csv
from structures import SegmentTree


def samples(values, capacity=16):
    window = SegmentTree(capacity)
    result = []
    for i, value in enumerate(values):
        if i >= capacity:
            total, _ = window.query()
            result.append((i, total/capacity/100, value/100,
                           values[i-1]/100))
        window.add(value)
    return result


def fit_linear(rows):
    if len(rows) < 2:
        raise ValueError("At least two samples required")
    mean_x = sum(row[1] for row in rows) / len(rows)
    mean_y = sum(row[2] for row in rows) / len(rows)
    denominator = sum((row[1]-mean_x)**2 for row in rows)
    if denominator == 0:
        raise ValueError("Features must vary")
    a = sum((r[1]-mean_x)*(r[2]-mean_y) for r in rows) / denominator
    return a, mean_y-a*mean_x


def run_forecast(output):
    train = samples(generate_readings(1000, seed=111, start=0))
    valid = samples(generate_readings(600, seed=112, start=1000))
    a, b = fit_linear(train)
    rows = [(i+1000, x, y, a*x+b, last) for i, x, y, last in valid]
    model_rmse = math.sqrt(sum((r[3]-r[2])**2 for r in rows)/len(rows))
    last_rmse = math.sqrt(sum((r[4]-r[2])**2 for r in rows)/len(rows))
    save_csv(output/"training.csv",
             ("second", "mean_c", "target_c", "last_c"), train)
    save_csv(output/"forecast.csv",
             ("second", "mean_c", "target_c", "prediction_c", "last_c"), rows)
    result = {"train_count": len(train), "validation_count": len(rows),
              "slope": a, "intercept": b, "model_rmse_c": model_rmse,
              "last_value_rmse_c": last_rmse}
    save_csv(output/"forecast_summary.csv", result.keys(), [result.values()])
    return result
