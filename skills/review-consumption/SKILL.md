---
name: review-consumption
description: Summarize material consumption variances from an Excel report and list items whose actual usage exceeds the plan. Use for an exception handoff with quantities, units, and source rows.
---

# Review consumption

The review script uses Python and openpyxl.

Use [the review script](scripts/review.py) on a workbook with a `Consumption` sheet.
The sheet needs the columns `Material ID`, `Material`, `Unit`, `Planned`, `Actual`,
and `Variance`. The variance is actual minus planned.

1. From the skill directory, run `python scripts/review.py REPORT.xlsx --output outputs/review.json`
   with the actual workbook path. Use the workbook named in the request.
2. Read the JSON. Report how many material rows were reviewed and list each positive
   variance with its unit and source row. Say explicitly if the list is empty.
3. Keep quantities separated by unit. Treat the variance as a flag for follow-up.
   Report a cause only if the user supplied evidence for it.
