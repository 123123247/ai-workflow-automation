"""Extract positive material variances from a Consumption report."""

import argparse
import json
from math import isfinite
from pathlib import Path

from openpyxl import load_workbook

REVIEW_COLUMNS = ("Material ID", "Material", "Unit", "Planned", "Actual", "Variance")


def collect_review(source):
    workbook = load_workbook(source, read_only=True, data_only=True)
    review = {"source": source.name, "sheet": "Consumption", "materials_reviewed": 0, "over_plan": []}
    try:
        if review["sheet"] not in workbook:
            raise ValueError("Missing sheet: Consumption")
        rows = workbook[review["sheet"]].values
        header = next(rows, ())
        missing = [name for name in REVIEW_COLUMNS if name not in header]
        if missing:
            raise ValueError(f"Consumption: missing columns {', '.join(missing)}")
        indices = [header.index(name) for name in REVIEW_COLUMNS]
        for position, row in enumerate(rows, 2):
            if all(value is None for value in row):
                continue
            material_id, name, unit, planned, actual, variance = (row[index] for index in indices)
            if not all(isinstance(value, str) and value.strip() for value in (material_id, name, unit)):
                raise ValueError(f"Consumption row {position}: missing material ID, name, or unit")
            if not all(type(value) in (int, float) and isfinite(value) for value in (planned, actual, variance)):
                raise ValueError(f"Consumption row {position}: expected numeric planned, actual, and variance")
            review["materials_reviewed"] += 1
            if variance > 0:
                review["over_plan"].append({
                    "row": position,
                    "material_id": material_id,
                    "material": name,
                    "unit": unit,
                    "planned": planned,
                    "actual": actual,
                    "variance": variance,
                })
    finally:
        workbook.close()
    return review


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--output", type=Path, default=Path("outputs/review.json"))
    args = parser.parse_args()
    if args.source.resolve() == args.output.resolve():
        parser.error("Workbook and JSON must be different files")
    try:
        review = collect_review(args.source)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(review, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    print(f"{review['materials_reviewed']} materials reviewed, {len(review['over_plan'])} over plan")
    print(f"Review written to {args.output}")


if __name__ == "__main__":
    main()
