"""Build an Excel consumption report from a plan and issue/return transactions."""

import argparse
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

PLAN_HEADER = ("Material ID", "Material", "Unit", "Planned")
MOVEMENT_HEADER = ("Material ID", "Movement", "Quantity")
REPORT_HEADER = (*PLAN_HEADER, "Issued", "Returned", "Actual", "Variance", "Status")
ZERO = Decimal(0)


def add_table(workbook, name, header, rows):
    sheet = workbook.create_sheet(name)
    sheet.append(header)
    for row in rows:
        sheet.append(row)
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions
    for index, cell in enumerate(sheet[1], 1):
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="234259")
        content_width = max(len(str(value.value)) for value in sheet[get_column_letter(index)])
        sheet.column_dimensions[get_column_letter(index)].width = max(14, content_width + 3)
    return sheet


def create_sample(path):
    workbook = Workbook()
    workbook.remove(workbook.active)
    add_table(workbook, "Plan", PLAN_HEADER, [
        ("MAT-01", "Aster fastener", "pcs", 120),
        ("MAT-02", "Lumen filler", "kg", 25.5),
        ("MAT-03", "Nimbus edge strip", "m", 33),
        ("MAT-04", "Orbit spacer", "pcs", 10),
    ])
    add_table(workbook, "Movements", MOVEMENT_HEADER, [
        ("MAT-01", "issue", 90), ("MAT-01", "issue", 40),
        ("MAT-01", "return", 5), ("MAT-02", "issue", 25.5),
        ("MAT-03", "issue", 30), ("MAT-03", "return", 2),
    ])
    workbook.save(path)


def read_rows(workbook, name, expected_header):
    if name not in workbook:
        raise ValueError(f"Missing sheet: {name}")
    rows = workbook[name].values
    if next(rows, None) != expected_header:
        raise ValueError(f"{name}: expected columns {', '.join(expected_header)}")
    for row_number, row in enumerate(rows, 2):
        if any(value is not None for value in row):
            yield f"{name} row {row_number}", row


def text_value(value, location):
    text = value.strip() if isinstance(value, str) else ""
    if not text or text.startswith("="):
        raise ValueError(f"{location}: expected non-empty text")
    return text


def quantity(value, location):
    if type(value) not in (int, float):
        raise ValueError(f"{location}: expected a non-negative numeric cell")
    number = Decimal(str(value))
    if not number.is_finite() or number < ZERO:
        raise ValueError(f"{location}: expected a finite, non-negative quantity")
    return number


def calculate(input_path):
    workbook = load_workbook(input_path, read_only=True)
    try:
        plan = {}
        for location, (raw_id, material, unit, planned) in read_rows(workbook, "Plan", PLAN_HEADER):
            material_id = text_value(raw_id, location)
            if material_id in plan:
                raise ValueError(f"{location}: duplicate material ID {material_id}")
            plan[material_id] = (
                text_value(material, location), text_value(unit, location), quantity(planned, location)
            )
        if not plan:
            raise ValueError("Plan: no material rows")

        totals = defaultdict(lambda: {"issue": ZERO, "return": ZERO})
        for location, (raw_id, movement, amount) in read_rows(workbook, "Movements", MOVEMENT_HEADER):
            material_id = text_value(raw_id, location)
            if material_id not in plan:
                raise ValueError(f"{location}: unknown material ID {material_id}")
            if movement not in ("issue", "return"):
                raise ValueError(f"{location}: movement must be issue or return")
            totals[material_id][movement] += quantity(amount, location)
    finally:
        workbook.close()

    for material_id, (material, unit, planned) in plan.items():
        issued = totals[material_id]["issue"]
        returned = totals[material_id]["return"]
        actual = issued - returned
        variance = actual - planned
        status = "Over plan" if variance > ZERO else "Under plan" if variance < ZERO else "On plan"
        yield material_id, material, unit, planned, issued, returned, actual, variance, status


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, help="Existing Plan/Movements workbook")
    parser.add_argument("--output-dir", type=Path, default=Path("outputs/excel"))
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    input_path = args.input or args.output_dir / "sample_input.xlsx"
    output_path = args.output_dir / "consumption_report.xlsx"
    if input_path.resolve() == output_path.resolve():
        parser.error("Input and report must be different files")
    try:
        if args.input is None:
            create_sample(input_path)
        rows = list(calculate(input_path))
        workbook = Workbook()
        workbook.remove(workbook.active)
        sheet = add_table(workbook, "Consumption", REPORT_HEADER, rows)
        for row in sheet.iter_rows(min_row=2, min_col=4, max_col=8):
            for cell in row:
                cell.number_format = "0.000"
        workbook.save(output_path)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    print(f"{len(rows)} materials written to {output_path}")


if __name__ == "__main__":
    main()
