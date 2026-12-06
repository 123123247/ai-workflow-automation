---
name: export-demo-orders
description: Filter fictional orders in a bundled local HTML page with Playwright and export the visible order rows to CSV. Use for local table automation or a repeatable browser demo.
---

# Export demo orders

Use [the exporter](scripts/export_orders.py) with [its local page](assets/orders.html).
Keep the two folders together when reusing the skill.

1. Install Python and Playwright, then run `python -m playwright install chromium` during setup.
2. From the skill directory, run `python scripts/export_orders.py --status open --output outputs/open_orders.csv`.
   Choose `closed` or `all` when requested. Add `--headed` to show the browser.
3. Open the generated CSV. Confirm that the status column matches the selected filter and
   that the exported row count matches the script output. The bundled page has two open
   orders and one closed order.
4. Return the CSV path, filter, and verified row count. If the browser or export fails,
   report the error from the command.
