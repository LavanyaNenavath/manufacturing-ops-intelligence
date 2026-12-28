# Manufacturing operations — analytical brief

## Executive overview

The supplied synthetic dataset contains 20,000 production records spanning January–December 2025. After removing 30 duplicate-ID rows and quarantining 5 invalid-quantity rows, 19,965 accepted records remain. Recorded net output is 29,244,974 of 30,045,076 planned units. The difference is 800,102 scrap units; weighted plan attainment is 97.34%, and the weighted scrap rate is 2.66%.

The generator creates net output directly as plan minus scrap. This version corrects the original double subtraction and retains source-reported efficiency (mean 94.54%) as a separate metric. Data-quality exclusions are saved with original CSV line numbers.

## Operational findings and recommended investigations

| Question | Verified result | Next investigation |
|---|---|---|
| Which downtime reason deserves priority? | Mechanical Failure: 249,822 minutes (24.11%); with Tool Change and Quality Inspection, cumulative share is 60.10%. | Inspect failure/maintenance logs and tool change procedures; exclude necessary safety and quality checks from time-reduction goals. |
| Where is downtime concentration greatest? | Rolling Line: 348,683 minutes across 4,328 records; 80.56 minutes per record vs Finishing Line's 20.06. | Compare machine type, exposure hours and operating conditions before recommending interventions. |
| Which products have high weighted scrap? | Steel Plate 4.01%; Steel Strip 3.47%; CR Coil 1.51%. | Review quality-control and material characteristics; verify that units and product complexity are comparable. |
| How does production vary by month? | January produced 2,592,380 net units; February 2,211,501. | Consider month length, scheduled production and demand rather than treating raw monthly volume as efficiency. |
| What could a downtime scenario mean? | 15% of 249,822 mechanical-failure minutes is 37,473.3 minutes, or 624.555 hours. | Test assumptions in the editable Excel model. No cost or output recovery is assumed. |

Use reports/sql/q01–q10.csv for precise query outputs and reports/data_quality.json for source reconciliation.

## Data notes

There were 150 missing source operator IDs (149 among accepted rows), and 363 clean records with zero downtime. We use Unknown for missing operators; only positive recorded minutes count in downtime reason analysis. Duplicates are identified by production ID (not merely exact duplicates). No data is silently repaired to invent production quantity.

Downtime minutes may be simultaneous across records. Aggregations describe synthetic production events, not actual factory operating time. The dataset has no scheduled hours, ideal cycle times, real cost information, details of simultaneous machinery operation, or verified causal relationships. Do not call average efficiency or plan attainment OEE.

## Reproduction

Run the pipeline, SQL runner, dashboard generator and unit tests, as described in the main README. The Excel scenario uses input totals from the same summaries; edit the highlighted assumption to explore an alternative scenario.
