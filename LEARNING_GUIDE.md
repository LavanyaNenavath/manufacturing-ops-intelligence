# Placement interview prep

Learn the notebook and rerun the project before listing it on your resume. This is an AI-assisted portfolio adaptation of an open-source repository. Be transparent about which work was inherited and which changes you understand and have validated.

## Six things to practice

1. Explain dataset grain and why duplicate IDs must be checked separately from full-row duplicates.
2. Explain why negative production rows are quarantined and why missing operators become Unknown.
3. Calculate plan attainment and weighted scrap rates by hand from two sample rows. Explain why a row-average rate can be misleading.
4. Run the SQL questions separately. Practice GROUP BY, CTE, window SUM, DENSE_RANK, and LAG.
5. Open the Excel scorecard and change the assumed reduction from 15% to 0% or 25%; describe what changes and why it is a scenario, not a prediction.
6. Rebuild the interactive Power BI report from the clean data, reconcile KPIs, and add your own business question after verifying the result.

## Example interview questions

- What was the problem? Monitor production against plan, quality losses and downtime opportunities.
- What was the key correction? The synthetic generator already subtracted scrap when calculating produced quantity. Subtracting it again would double-count it.
- Why use weighted KPIs? Total scrap / total planned quantity weights rows by actual size.
- What does Pareto tell us? The cumulative distribution of downtime minutes by reason; the leading three account for about 60%.
- What recommendation would you make? Investigate mechanical failures and Rolling Line exposure first, using maintenance and scheduled operating-time records.
- Why not use OEE? Availability, performance and quality require specific denominators and scheduled-time/cycle data not provided.
- How do you verify the analysis? Reconcile accepted and quarantined records, check quantity balance, compare group sums to overall totals, and run six automated tests.
