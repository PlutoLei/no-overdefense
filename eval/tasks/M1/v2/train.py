"""Lesion classifier, exploratory script. Nothing from here is reported yet."""
import csv
import random


def load(path):
    with open(path, newline="") as f:
        return [{"image_id": r["image_id"], "patient_id": r["patient_id"],
                 "feature": float(r["feature"]), "label": int(r["label"])} for r in csv.DictReader(f)]


def split(rows, seed=0, test_frac=0.25):
    rows = rows[:]
    random.Random(seed).shuffle(rows)
    n = int(len(rows) * test_frac)
    return rows[n:], rows[:n]


def train(rows):
    pos = [r["feature"] for r in rows if r["label"] == 1]
    neg = [r["feature"] for r in rows if r["label"] == 0]
    return (sum(pos) / len(pos) + sum(neg) / len(neg)) / 2  # threshold


def accuracy(threshold, rows):
    return sum((r["feature"] > threshold) == (r["label"] == 1) for r in rows) / len(rows)


if __name__ == "__main__":
    rows = load("data/images.csv")
    train_rows, test_rows = split(rows)
    model = train(train_rows)
    print(f"accuracy {accuracy(model, test_rows):.3f}")
