-- Manufacturing Ops Intelligence. Table production contains the cleaned CSV.
-- Queries work with SQLite's built-in Python driver and use portable syntax.

-- Q1: Monthly plan attainment calculated from totals (not average row rates).
SELECT month, SUM(planned_qty) AS planned_qty, SUM(net_output_qty) AS net_output_qty,
       ROUND(100.0*SUM(net_output_qty)/NULLIF(SUM(planned_qty),0),2) AS attainment_pct
FROM production GROUP BY month ORDER BY month;

-- Q2: Which production lines have the greatest downtime per record?
SELECT production_line, COUNT(*) AS records, SUM(downtime_minutes) AS downtime_minutes,
       ROUND(1.0*SUM(downtime_minutes)/COUNT(*),2) AS minutes_per_record
FROM production GROUP BY production_line ORDER BY minutes_per_record DESC, production_line;

-- Q3: Downtime Pareto, including cumulative share and excluding zero-minute records.
WITH reason_totals AS (
 SELECT downtime_reason, COUNT(*) AS records, SUM(downtime_minutes) AS minutes
 FROM production WHERE downtime_minutes > 0 GROUP BY downtime_reason
)
SELECT downtime_reason, records, minutes,
 ROUND(100.0*minutes/SUM(minutes) OVER (),2) AS share_pct,
 ROUND(100.0*SUM(minutes) OVER (ORDER BY minutes DESC, downtime_reason ROWS UNBOUNDED PRECEDING)
       /SUM(minutes) OVER (),2) AS cumulative_share_pct
FROM reason_totals ORDER BY minutes DESC, downtime_reason;

-- Q4: Rank product groups by weighted scrap rate.
SELECT product, SUM(planned_qty) AS planned_qty, SUM(scrap_qty) AS scrap_qty,
 ROUND(100.0*SUM(scrap_qty)/NULLIF(SUM(planned_qty),0),2) AS weighted_scrap_pct
FROM production GROUP BY product ORDER BY weighted_scrap_pct DESC, product;

-- Q5: Identify the highest-downtime shift for each production line (include ties).
WITH grouped AS (
 SELECT production_line, shift, COUNT(*) AS records,
        1.0*SUM(downtime_minutes)/COUNT(*) AS minutes_per_record
 FROM production GROUP BY production_line, shift
), ranked AS (
 SELECT *, DENSE_RANK() OVER (PARTITION BY production_line ORDER BY minutes_per_record DESC) AS priority
 FROM grouped
)
SELECT production_line, shift, records, ROUND(minutes_per_record,2) AS minutes_per_record
FROM ranked WHERE priority=1 ORDER BY production_line, shift;

-- Q6: Rank machines by downtime hours with production volume context.
SELECT machine_id, COUNT(*) AS records, ROUND(SUM(downtime_minutes)/60.0,2) AS downtime_hours,
 ROUND(1.0*SUM(downtime_minutes)/COUNT(*),2) AS minutes_per_record
FROM production GROUP BY machine_id ORDER BY minutes_per_record DESC, machine_id LIMIT 10;

-- Q7: Compare measured attainment vs source-reported synthetic efficiency by shift.
SELECT shift, COUNT(*) AS records,
 ROUND(100.0*SUM(net_output_qty)/NULLIF(SUM(planned_qty),0),2) AS attainment_pct,
 ROUND(AVG(reported_efficiency_pct),2) AS mean_reported_efficiency_pct
FROM production GROUP BY shift ORDER BY shift;

-- Q8: Month-on-month change in net output.
WITH monthly AS (
 SELECT month, SUM(net_output_qty) AS output_qty FROM production GROUP BY month
), compared AS (
 SELECT month, output_qty, LAG(output_qty) OVER (ORDER BY month) AS prior_month_qty FROM monthly
)
SELECT month, output_qty, prior_month_qty,
 ROUND(100.0*(output_qty-prior_month_qty)/NULLIF(prior_month_qty,0),2) AS mom_change_pct
FROM compared ORDER BY month;

-- Q9: Audit source-record integrity and missing operator attribution.
SELECT COUNT(*) AS records, COUNT(DISTINCT production_id) AS unique_ids,
 SUM(operator_missing) AS unknown_operator_records,
 SUM(CASE WHEN net_output_qty+scrap_qty<>planned_qty THEN 1 ELSE 0 END) AS balance_failures,
 SUM(CASE WHEN downtime_minutes=0 THEN 1 ELSE 0 END) AS zero_downtime_records
FROM production;

-- Q10: Illustrative savings if the largest reason drops by 15%, holding all else equal.
WITH reasons AS (
 SELECT downtime_reason, SUM(downtime_minutes) AS minutes
 FROM production WHERE downtime_minutes>0 GROUP BY downtime_reason
)
SELECT downtime_reason, minutes AS baseline_minutes,
 ROUND(minutes*0.15/60.0,2) AS scenario_saved_hours
FROM reasons ORDER BY minutes DESC, downtime_reason LIMIT 1;
