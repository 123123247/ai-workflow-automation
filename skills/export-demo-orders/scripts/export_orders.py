"""Filter the local sample order register and export its visible table to CSV."""

import argparse
import csv
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

DEMO_PAGE = Path(__file__).resolve().parents[1] / "assets" / "orders.html"


def export_orders(status, output, headed):
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=not headed)
        try:
            page = browser.new_page()
            page.goto(DEMO_PAGE.as_uri())
            page.get_by_label("Order status").select_option(status)
            page.get_by_role("button", name="Apply filter").click()
            table = page.get_by_role("table", name="Fictional orders")
            rows = table.locator("tbody tr:visible")
            expect(page.get_by_role("status")).to_have_text(
                f"Filter: {status}. Visible orders: {rows.count()}."
            )
            header = table.get_by_role("columnheader").all_inner_texts()
            records = [row.get_by_role("cell").all_inner_texts() for row in rows.all()]
        finally:
            browser.close()

    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(header)
        writer.writerows(records)
    return len(records)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--status", choices=("open", "closed", "all"), default="open")
    parser.add_argument("--output", type=Path, default=Path("outputs/browser/orders.csv"))
    parser.add_argument("--headed", action="store_true")
    args = parser.parse_args()
    count = export_orders(args.status, args.output, args.headed)
    print(f"{count} {args.status} order(s) exported to {args.output}")


if __name__ == "__main__":
    main()
