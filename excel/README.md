# Excel scorecard

Open manufacturing_scorecard.xlsx in Excel. The dashboard includes production metrics, monthly plan/output, downtime reason shares and line-level time per record. Two native charts are linked to worksheet results; the yellow cell J8 is an editable assumed reduction for the reason shown in J6.

The Inputs tab is a compact aggregate extract from the Python reports. To refresh after changing data, regenerate the reports and replace the monthly, line and reason input blocks with matching columns (keep reason rows sorted by minutes descending and use the same 12 months/5 lines/6 reasons for this template). Formula outputs recalculate. This is a formula-based scorecard, not a new pivot/slicer workbook. The original pivot workbook is retained under reference/ only.

The exported workbook and formula calculations were checked programmatically and rendered; native Microsoft Excel desktop behavior was not exercised in this environment.
