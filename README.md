# Manufacturing Ops Intelligence

**Portfolio adaptation for Lavanya Nenavath** | B.Tech CSE (Cyber Security), IIIT Kottayam, Class of 2027

A reproducible analytics project using a synthetic steel-manufacturing dataset to monitor plan attainment, product quality and operational downtime. It extends the upstream manufacturing analysis with an auditable cleaning pipeline, corrected output definition, weighted KPIs, Pareto prioritization, an editable Excel scenario, and new visual reporting.

![Manufacturing Ops Intelligence dashboard](reports/operations_dashboard.png)

## Key results — synthetic 2025 data

| Metric | Result |
|---|---:|
| Valid production records | 19,965 |
| Planned quantity | 30,045,076 units |
| Net output | 29,244,974 units |
| Weighted plan attainment | 97.34% |
| Weighted scrap rate | 2.66% |
| Recorded downtime | 17,272.15 hours |

Mechanical failures account for **24.11% of downtime** (4,163.7 recorded hours). Rolling Line averages **80.56 minutes of downtime per production record**, versus 20.06 for Finishing Line. A hypothetical 15% reduction in mechanical-failure minutes corresponds to about **624.6 recorded hours** saved, holding other reasons constant; this is a scenario, not a forecast.

## Workflow

Raw CSV → Python quality audit → clean and quarantined CSVs → SQL questions → Excel analysis and Python dashboard → Power BI rebuild guide.

| Folder | Contents |
|---|---|
| [data](data/) | Raw and clean data, quarantined records, upstream synthetic-data generator, data dictionary |
| [src](src/) | Data preparation, SQL execution and dashboard generation |
| [notebooks](notebooks/) | Step-by-step executed learning notebook |
| [sql](sql/) | Ten operational business questions (including window functions) |
| [reports](reports/) | Actual results, audit, SQL outputs, report and dashboard |
| [excel](excel/) | New Excel scorecard, charts and editable scenario |
| [powerbi](powerbi/) | New theme and DAX rebuild guide |
| [tests](tests/) | Automated regression checks |

The original Excel and Power BI files are retained locally for learning and are not included in the current repository files.

## Run locally

Open the repository folder in VS Code. In the terminal (Windows PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python src/pipeline.py
python src/run_sql.py
python src/dashboard.py
python -m unittest discover -s tests -v
```

For macOS/Linux activate with `source .venv/bin/activate`. If Windows blocks activation, run the commands using `.\.venv\Scripts\python.exe` instead of `python`.

Then open [the notebook](notebooks/manufacturing_ops_intelligence.ipynb), select the environment's Python kernel, and run cells in order. SQLite is built into Python and requires no server or database password.

### SQL
`src/run_sql.py` loads validated production rows into an in-memory SQLite database, executes every statement in `sql/operations_queries.sql`, and writes the result CSVs. These queries use standard aggregation, CTEs, DENSE_RANK, LAG, and windowed cumulative shares. MySQL 8+ users can import the clean CSV as a `production` table and test the same queries in Workbench; no MySQL deployment was tested.

### Excel
Open [the new Excel scorecard](excel/manufacturing_scorecard.xlsx). Change the yellow reduction assumption in Dashboard!J8 (0–100%) to see scenario savings change. The Inputs sheet holds auditable aggregate totals from the generated CSV reports, not raw data. Use the [Excel guide](excel/README.md) to refresh them. The original pivot/slicer workbook is available as an upstream reference.

### Power BI
Follow [the Power BI build guide](powerbi/BUILD_GUIDE.md) to recreate the revised dashboard in Power BI Desktop using the cleaned CSV and custom theme. The original PBIX is included as an **unchanged** reference and uses the source project's metric definitions, not the revised definitions.

## Analytical limits

- The dataset is simulated; findings are an analytical exercise, not evidence concerning an actual factory.
- The generator sets produced quantity equal to plan minus scrap. Treat it as net output, so scrap must not be deducted twice.
- Reported efficiency is a separately generated percentage, distinct from quantity-based attainment. Scheduled run time, ideal cycle time, costs and physical units of steel are unavailable. Do **not** claim OEE, profit, verified cost savings or causal relationships from these records.
- Downtime totals sum minutes across records; simultaneous records may overlap. They are not elapsed factory-clock hours.
- Missing operator IDs are preserved as Unknown. The simulation is not a basis for evaluating actual workers.

Read [the business report](reports/INSIGHTS.md) and [the interview guide](LEARNING_GUIDE.md) for detail.

## Attribution and license

Adapted from [Harshal Dabhire's Manufacturing Production Analysis](https://github.com/harshaldabhire/Manufacturing-Production-Analysis), revision 476218e2a18add9166b3c5b24fd95ee3bd437ccd. The original MIT license and copyright are retained in [LICENSE](LICENSE). The raw synthetic dataset, generator, reference Excel workbook, and reference PBIX are upstream material; new pipeline, SQL questions, notebook, Excel scorecard, visual report and documentation are AI-assisted portfolio adaptations prepared for Lavanya. Verify and understand the implementation before discussing personal contributions.
