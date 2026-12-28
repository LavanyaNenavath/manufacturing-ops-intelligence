# Data dictionary

Source: upstream synthetic dataset generator (see data/generator/manufacturing_dataset_generator.py). Grain: one production ID record in calendar year 2025. Raw input remains unchanged.

| Clean column | Meaning |
|---|---|
| production_id | Unique production record ID after deduplication |
| date, month | Production date and ISO year-month label |
| production_line, shift | Line and A/B/C shift |
| machine_id, operator_id | Simulated machine/operator identifiers; missing operator is Unknown |
| product | Standardized product category |
| planned_qty, produced_qty, scrap_qty | Source quantity fields; generator sets produced = planned − scrap |
| net_output_qty | Copy of produced_qty, not produced minus scrap |
| plan_gap_qty | Planned quantity less net output; equals scrap in these data |
| attainment_pct | 100 × net output / planned for each record |
| scrap_pct | 100 × scrap / planned for each record |
| reported_efficiency_pct, reported_scrap_pct | Source-generated percentage fields, kept for audit |
| downtime_minutes, downtime_reason | Recorded minutes and named reason |
| has_downtime | 1 if minutes > 0; else 0 |
| operator_missing | 1 if operator was blank |
| source_row | Physical CSV row index (header = 1) |

Aggregated rates must divide summed quantities. The cleaned file contains 19,965 records; the rejected file records 35 excluded rows with source row and rejection reason.
