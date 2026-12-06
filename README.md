# AI Workflow Automation | AI 工作流自动化

**简体中文** · [English](README.en.md)

这是一个公开的个人自动化展示项目，覆盖 Excel 数据处理、材料消耗核算、浏览器自动化和可复用的 AI Agent Skills。示例均独立编写，使用虚构材料、出退库记录和订单。运行示例只需本地文件和 Python，数据处理结果保存在 `outputs/`。

| 示例 | 演示内容 | 输出 |
| --- | --- | --- |
| [Excel 材料消耗核算](examples/excel/consumption.py) | 读取计划量和发料、退料流水，按材料编号汇总并计算偏差 | 示例输入和核算结果 `.xlsx` |
| [Playwright 订单导出](skills/export-demo-orders/SKILL.md) | 打开本地订单页面，按状态筛选，读取可见行并导出 | 订单 `.csv` |
| [材料偏差复核 Skill](skills/review-consumption/SKILL.md) | 提取超计划条目，生成带单位和源行号的复核清单，供 Agent 汇报 | 复核 `.json` |

## 安装

需要 Python 3.10 或更高版本。从仓库根目录执行下列命令。激活虚拟环境时，只运行与你的终端对应的那一行。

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

只运行 Excel 或材料复核时可跳过 Chromium 安装。Linux 如果缺少 Chromium 的系统依赖，可运行 `python -m playwright install --with-deps chromium`。依赖安装完成后，所有演示均可离线运行，无需安装 Microsoft Excel 或配置模型 API 密钥。

## 运行

### Excel 材料消耗核算

```sh
python examples/excel/consumption.py
```

在 `outputs/excel/` 下生成 `sample_input.xlsx` 和 `consumption_report.xlsx`。核算表按材料编号合并流水，实际消耗 = 发料 − 退料，偏差 = 实际消耗 − 计划量。正偏差表示超计划。输入里的不同计量单位各自保留。

虚构样例有 4 种材料。以 `MAT-01` 为例，两笔发料合计 130 件、退料 5 件，实际消耗 125 件，超过计划 5 件。要试用另一份虚构数据，可复制示例输入，保留 `Plan`、`Movements` 表名和表头，然后用 `--input <文件路径>` 指定副本。可用 `--output-dir` 指定输出目录。同名输出会覆盖。

### Playwright 网页自动化

```sh
python skills/export-demo-orders/scripts/export_orders.py --status open
```

脚本使用无头 Chromium 打开本地页面，默认把 2 条未关闭订单写到 `outputs/browser/orders.csv`。可用 `--status closed` 或 `--status all` 导出已关闭或全部订单，也可用 `--headed` 显示浏览器。用 `--output` 指定 CSV 路径。

### AI Agent Skills 与工作流

```sh
python workflows/material_review.py
```

工作流先运行 Excel 核算，再运行复核 Skill 自带的脚本。`outputs/workflow/` 中会生成工作簿和 `review.json`，默认样例应列出 1 项超计划材料。已有核算表时，可单独运行 `python skills/review-consumption/scripts/review.py <核算表路径>`。

将 [复核 Skill](skills/review-consumption/SKILL.md) 或 [订单导出 Skill](skills/export-demo-orders/SKILL.md) 的完整目录加入支持 Agent Skills 的客户端，或把 `SKILL.md` 连同仓库路径提供给 Agent。可以试用下列提示词。工作流的命令行部分由脚本执行，Agent 负责阅读产物并汇报。

> 运行 `python workflows/material_review.py`，按 `review-consumption` Skill 汇报超计划项，给出材料编号、差额、单位和工作表行号。

> 用 `export-demo-orders` Skill 导出已关闭的虚构订单，核对导出行数，并告诉我订单编号及 CSV 路径。

参考文档：[Agent Skills 规范](https://agentskills.io/specification) · [Playwright Python](https://playwright.dev/python/docs/library)
