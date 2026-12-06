"""Run the Excel demo and produce a JSON exception handoff for an agent."""

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, help="Existing Plan/Movements workbook")
    parser.add_argument("--output-dir", type=Path, default=Path("outputs/workflow"))
    args = parser.parse_args()

    report_dir = args.output_dir
    excel_command = [
        sys.executable, str(ROOT / "examples/excel/consumption.py"),
        "--output-dir", str(report_dir),
    ]
    if args.input is not None:
        excel_command.extend(["--input", str(args.input)])
    review_command = [
        sys.executable, str(ROOT / "skills/review-consumption/scripts/review.py"),
        str(report_dir / "consumption_report.xlsx"), "--output", str(report_dir / "review.json"),
    ]
    for command in (excel_command, review_command):
        result = subprocess.run(command)
        if result.returncode:
            return result.returncode
    return 0


if __name__ == "__main__":
    sys.exit(main())
