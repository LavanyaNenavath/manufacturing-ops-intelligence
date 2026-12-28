"""Execute the business questions without needing a local database server."""
import sqlite3
import pandas as pd
from pipeline import ROOT, RAW, REPORT, clean

def run():
    records, _, _ = clean(pd.read_csv(RAW))
    records["date"] = records["date"].dt.strftime("%Y-%m-%d")
    target = REPORT / "sql"
    target.mkdir(parents=True, exist_ok=True)
    statements = [s.strip() for s in (ROOT/"sql/operations_queries.sql").read_text().split(";") if s.strip()]
    with sqlite3.connect(":memory:") as conn:
        records.to_sql("production",conn,index=False)
        for i,query in enumerate(statements,1):
            frame = pd.read_sql_query(query,conn)
            frame.to_csv(target/f"q{i:02}.csv", index=False)
            print(f"Q{i:02}: {len(frame)} result rows")
    return len(statements)

if __name__=="__main__": run()
