"""Clean synthetic production records and calculate reproducible operational metrics."""
from pathlib import Path
import json
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/manufacturing_data.csv"
PROCESSED = ROOT / "data/processed"
REPORT = ROOT / "reports"
PRODUCTS = ["CR Coil", "HR Coil", "GP Coil", "GI Sheet", "Steel Plate", "Steel Strip", "CR Sheet", "HR Sheet"]
TEXT = ["production_id", "production_line", "shift", "machine_id", "operator_id", "product", "downtime_reason"]
QTY = ["planned_qty", "produced_qty", "scrap_qty", "downtime_minutes"]

def clean(raw):
    """Return accepted records, rejected records and transparent quality audit."""
    d = raw.copy()
    d.columns = d.columns.str.strip().str.lower()
    d["source_row"] = np.arange(2, len(d) + 2)  # CSV header is row 1
    for c in TEXT:
        d[c] = d[c].astype("string").str.strip()
    d["product"] = d["product"].str.lower().map({p.lower(): p for p in PRODUCTS})
    d["shift"] = d["shift"].str.upper()
    d["operator_missing"] = d["operator_id"].isna() | d["operator_id"].eq("").fillna(False)
    d["operator_id"] = d["operator_id"].fillna("").replace("", "Unknown")
    d["date"] = pd.to_datetime(d["date"], errors="coerce")
    for c in QTY + ["efficiency_percent", "scrap_rate_percent"]:
        d[c] = pd.to_numeric(d[c], errors="coerce")
    # Duplicates are determined by ID rather than full-row equality.
    duplicate = d["production_id"].duplicated(keep="first")
    invalid = (d["date"].isna() | d[QTY].isna().any(axis=1) | d["product"].isna()
               | d["production_id"].isna() | d["production_id"].eq("").fillna(True)
               | (d["planned_qty"] <= 0) | (d["produced_qty"] < 0)
               | (d["scrap_qty"] < 0) | (d["scrap_qty"] > d["planned_qty"])
               | (d["produced_qty"] > d["planned_qty"]) | (d["downtime_minutes"] < 0)
               | (d["produced_qty"] + d["scrap_qty"] != d["planned_qty"]))
    rejected = d.loc[duplicate | invalid].copy()
    rejected["rejection_reason"] = np.where(duplicate.loc[rejected.index], "Duplicate production ID", "Invalid quantity/date/product")
    accepted = d.loc[~(duplicate | invalid)].copy()
    accepted = accepted.rename(columns={"efficiency_percent":"reported_efficiency_pct","scrap_rate_percent":"reported_scrap_pct"})
    # The upstream generator defines produced_qty = planned_qty - scrap_qty.
    # Treat produced_qty as net output; do not subtract scrap for a second time.
    accepted["net_output_qty"] = accepted["produced_qty"]
    accepted["plan_gap_qty"] = accepted["planned_qty"] - accepted["net_output_qty"]
    accepted["attainment_pct"] = 100 * accepted["net_output_qty"] / accepted["planned_qty"]
    accepted["scrap_pct"] = 100 * accepted["scrap_qty"] / accepted["planned_qty"]
    accepted["month"] = accepted["date"].dt.strftime("%Y-%m")
    accepted["has_downtime"] = (accepted["downtime_minutes"] > 0).astype(int)
    accepted["operator_missing"] = accepted["operator_missing"].astype(int)
    audit = {
        "raw_rows": len(raw), "raw_columns": len(raw.columns),
        "raw_exact_duplicates": int(raw.duplicated().sum()),
        "duplicate_id_rows_removed": int(duplicate.sum()),
        "invalid_nonduplicate_rows_removed": int((invalid & ~duplicate).sum()),
        "accepted_rows": len(accepted), "quarantined_rows": len(rejected),
        "missing_operator_ids_raw": int(raw["Operator_ID"].isna().sum()),
        "missing_operator_ids_accepted": int(accepted.operator_missing.sum()),
        "zero_downtime_records": int(accepted.has_downtime.eq(0).sum()),
        "scrap_equals_plan_gap_records": int(accepted.scrap_qty.eq(accepted.plan_gap_qty).sum()),
        "date_min": accepted.date.min().strftime("%Y-%m-%d"),
        "date_max": accepted.date.max().strftime("%Y-%m-%d"),
    }
    assert len(accepted) + len(rejected) == len(raw)
    return accepted, rejected, audit

def summarize(d, groups):
    g = d.groupby(groups, dropna=False).agg(
        records=("production_id","size"), planned_qty=("planned_qty","sum"),
        net_output_qty=("net_output_qty","sum"), scrap_qty=("scrap_qty","sum"),
        downtime_minutes=("downtime_minutes","sum"),
        downtime_records=("has_downtime","sum"), mean_reported_efficiency_pct=("reported_efficiency_pct","mean")
    ).reset_index()
    g["attainment_pct"] = 100 * g.net_output_qty / g.planned_qty
    g["scrap_pct"] = 100 * g.scrap_qty / g.planned_qty
    g["avg_downtime_per_record_min"] = g.downtime_minutes / g.records
    return g

def pareto(d):
    # Rows with zero minutes do not represent downtime events.
    p = d.loc[d.has_downtime.eq(1)].groupby("downtime_reason").agg(
        downtime_records=("production_id","size"),downtime_minutes=("downtime_minutes","sum")
    ).reset_index().sort_values(["downtime_minutes","downtime_reason"],ascending=[False,True])
    p["share_pct"] = 100 * p.downtime_minutes / p.downtime_minutes.sum()
    p["cumulative_share_pct"] = p.share_pct.cumsum()
    return p

def kpis(d):
    return {
        "production_records":len(d), "planned_qty":int(d.planned_qty.sum()),
        "net_output_qty":int(d.net_output_qty.sum()),"scrap_qty":int(d.scrap_qty.sum()),
        "weighted_attainment_pct":round(100*d.net_output_qty.sum()/d.planned_qty.sum(),4),
        "weighted_scrap_pct":round(100*d.scrap_qty.sum()/d.planned_qty.sum(),4),
        "downtime_hours":round(d.downtime_minutes.sum()/60,2),
        "downtime_minutes":int(d.downtime_minutes.sum()),
        "mean_reported_efficiency_pct":round(d.reported_efficiency_pct.mean(),4)
    }

def scenario(d, reduction=0.15):
    """Illustrative minutes saved at a selected reason, not a prediction."""
    if not 0 <= reduction <= 1: raise ValueError("Reduction must be between 0 and 1.")
    reasons = pareto(d)
    top = reasons.iloc[0]
    return {"reason":str(top.downtime_reason), "assumed_reduction_pct":100*reduction,
            "baseline_minutes":int(top.downtime_minutes),
            "scenario_saved_hours":round(float(top.downtime_minutes)*reduction/60,2)}

def main():
    PROCESSED.mkdir(exist_ok=True); REPORT.mkdir(exist_ok=True)
    d, rejected, audit = clean(pd.read_csv(RAW))
    d.to_csv(PROCESSED/"production_clean.csv", index=False)
    rejected.to_csv(PROCESSED/"quarantined_rows.csv", index=False)
    groups = {"monthly":["month"],"line":["production_line"],"line_shift":["production_line","shift"],
              "product":["product"],"machine":["machine_id"],"shift":["shift"]}
    for name, keys in groups.items():
        summarize(d,keys).round(4).to_csv(REPORT/f"{name}.csv", index=False)
    pareto(d).round(4).to_csv(REPORT/"downtime_pareto.csv", index=False)
    for name,obj in [("data_quality",audit),("kpis",kpis(d)),("scenario",scenario(d))]:
        (REPORT/f"{name}.json").write_text(json.dumps(obj,indent=2)+"\n")
    print(json.dumps(kpis(d),indent=2))
    print(json.dumps(audit,indent=2))
    return d

if __name__=="__main__": main()
