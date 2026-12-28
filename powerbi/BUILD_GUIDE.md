# Build the new Power BI report

The supplied upstream PBIX is unchanged and is not the new dashboard. Use Power BI Desktop on Windows to rebuild this version:

1. Get Data → Text/CSV and load data/processed/production_clean.csv. Rename the table production and set date as Date, quantity/minutes as Whole Number, rates as Decimal Number.
2. View → Themes → Browse for themes and import Lavanya_Ops_Theme.json.
3. Create measures individually in Modeling → New measure:

```DAX
Net Output = SUM(production[net_output_qty])
Plan Qty = SUM(production[planned_qty])
Scrap Qty = SUM(production[scrap_qty])
Plan Attainment = DIVIDE([Net Output], [Plan Qty])
Weighted Scrap Rate = DIVIDE([Scrap Qty], [Plan Qty])
Production Records = COUNTROWS(production)
Downtime Hours = DIVIDE(SUM(production[downtime_minutes]), 60)
Minutes per Record = DIVIDE(SUM(production[downtime_minutes]), [Production Records])
Reported Efficiency = AVERAGE(production[reported_efficiency_pct]) / 100
```

4. Set Plan Attainment, Weighted Scrap Rate and Reported Efficiency to Percentage. Add four KPI cards: Net Output, Plan Attainment, Weighted Scrap Rate and Downtime Hours.
5. Add monthly line chart (month vs Plan Qty and Net Output), line comparison (production_line vs Minutes per Record), reason chart (downtime_reason vs Downtime Hours), product quality chart (product vs Weighted Scrap Rate).
6. Add slicers for month, production_line, shift and product. With all filters cleared, reconcile 29,244,974 units, 97.34%, 2.66%, and 17,272.15 hours against reports/kpis.json.
7. Save the rebuilt Power BI file as manufacturing_ops_intelligence.pbix.

Do not label plan attainment as OEE. This guide and theme have not been tested in Power BI Desktop. The independently generated PNG dashboard and new Excel scorecard are already included.
