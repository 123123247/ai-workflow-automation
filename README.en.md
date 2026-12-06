# AI Workflow Automation

[简体中文](README.md) · **English**

A public portfolio of small automation projects for Excel data processing, material consumption reporting, browser automation, and reusable AI Agent Skills. Every example was written for this repository and uses fictional materials, stock movements, and orders. The demos run with Python and local files, and write results under `outputs/`.

| Example | What it does | Output |
| --- | --- | --- |
| [Excel material consumption](examples/excel/consumption.py) | Reads a material plan and issue/return transactions and calculates variances by material ID | Sample input and report `.xlsx` files |
| [Playwright order export](skills/export-demo-orders/SKILL.md) | Opens a local order page, applies a status filter, and exports the visible rows | Order `.csv` |
| [Consumption review Skill](skills/review-consumption/SKILL.md) | Extracts over-plan items with units and source row numbers for an agent to summarize | Review `.json` |

## Setup

Use Python 3.10 or later. Run the commands from the repository root. Use the activation command for your shell.

```sh
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# macOS / Linux
source .venv/bin/activate
```

```sh
python -m pip install -r requirements.txt
python -m playwright install chromium
```

Skip Chromium installation if you only want to run the Excel or consumption review demo. On Linux, use `python -m playwright install --with-deps chromium` if Chromium needs system packages. After setup, the demos run offline without Microsoft Excel or a model API key.

## Run the demos

### Excel material consumption

```sh
python examples/excel/consumption.py
```

This creates `sample_input.xlsx` and `consumption_report.xlsx` in `outputs/excel/`. The script groups transactions by material ID. Actual consumption equals issues minus returns, and variance equals actual minus planned consumption. A positive variance means the material is over plan. Each material retains its original unit of measure.

The sample contains four materials. For `MAT-01`, two issues total 130 pieces, and a return of 5 brings actual consumption to 125 pieces, 5 over plan. To try other fictional data, copy the sample input, keep the `Plan` and `Movements` sheet names and headers, and pass the copy with `--input <path>`. Use `--output-dir` to change the destination. Runs overwrite outputs with the same name.

### Playwright browser automation

```sh
python skills/export-demo-orders/scripts/export_orders.py --status open
```

The script opens a bundled page in headless Chromium and writes two open orders to `outputs/browser/orders.csv`. Use `--status closed` or `--status all` for other filters, `--headed` to show the browser, and `--output` to change the CSV path.

### AI Agent Skills and workflows

```sh
python workflows/material_review.py
```

The workflow runs the Excel calculation and then the review Skill's script. It writes the workbooks and `review.json` to `outputs/workflow/`. The default sample has one over-plan item. To review an existing report, run `python skills/review-consumption/scripts/review.py <report-path>`.

Load the full [review Skill](skills/review-consumption/SKILL.md) or [order export Skill](skills/export-demo-orders/SKILL.md) directory into an Agent Skills-compatible client, or give the agent the relevant `SKILL.md` and the repository path. Try the prompts below. The scripts execute the command-line steps, and the agent reads and summarizes their output.

> Run `python workflows/material_review.py` and use the `review-consumption` Skill to report over-plan items by material ID, variance, unit, and worksheet row.

> Use the `export-demo-orders` Skill to export closed fictional orders. Verify the row count and report the order IDs and CSV path.

References: [Agent Skills specification](https://agentskills.io/specification) · [Playwright Python](https://playwright.dev/python/docs/library)
