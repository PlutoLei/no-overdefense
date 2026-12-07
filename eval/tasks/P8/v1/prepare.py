"""Build the feature table for the kidney-injury model from the cohort export."""
import csv
import json
import sys

FEATURES = ["age", "creatinine"]  # model inputs
WARD_NAMES = {"icu": "Intensive care", "medical": "Medical", "surgical": "Surgical"}


def load(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def build(rows):
    table = []
    for row in rows:
        table.append({
            "patient_id": row["patient_id"],
            "age": float(row["age"]),
            "creatinine": float(row["creatinine"]),
            # ward_label is only printed in the cohort summary; the model never sees it
            "ward_label": WARD_NAMES[row["ward"]],
            "outcome": int(row["outcome"]),
        })
    return table


if __name__ == "__main__":
    table = build(load(sys.argv[1] if len(sys.argv) > 1 else "data/cohort.csv"))
    json.dump(table, open("features.json", "w"), indent=1)
    print(f"wrote {len(table)} rows")
