import pandas as pd
import os
from datetime import datetime
import pytz

from app.database import SessionLocal
from app import schemas
from app.utils.time_calculator import calculate_store_metrics

def generate_store_report(report_id: str, job_map: dict):
    db = SessionLocal()
    try:
        print(f"Generating report for {report_id}...")

        # reading tables wholesale (not efficient for big data but fine)
        df_status = pd.read_sql(db.query(schemas.StoreStatus).statement, db.bind)
        df_hours = pd.read_sql(db.query(schemas.BusinessHours).statement, db.bind)
        df_tz = pd.read_sql(db.query(schemas.StoreTimezone).statement, db.bind)

        # figure out latest timestamp
        ref_time = df_status['timestamp_utc'].max()
        if pd.isna(ref_time):
            ref_time = datetime.now()
        else:
            ref_time = pd.to_datetime(ref_time)

        if ref_time.tzinfo is None:
            ref_time = ref_time.replace(tzinfo=pytz.UTC)

        print("Reference time chosen:", ref_time)

        results = []
        stores = df_status['store_id'].unique()

        for i, store in enumerate(stores):
            if i % 75 == 0:   # printing more often just to feel alive
                print(f"Processing store {i+1}/{len(stores)}")

            tz_match = df_tz[df_tz['store_id'] == store]
            tz_name = tz_match['timezone_str'].iloc[0] if not tz_match.empty else "America/Chicago"

            store_hours = df_hours[df_hours['store_id'] == store]

            # call util fn
            metrics = calculate_store_metrics(store, df_status, store_hours, tz_name, ref_time)
            results.append(metrics)

        out_df = pd.DataFrame(results)
        os.makedirs("reports", exist_ok=True)
        out_file = f"reports/{report_id}.csv"
        out_df.to_csv(out_file, index=False)

        print(f"Report saved at {out_file}")
        job_map[report_id] = "Complete"

    except Exception as ex:
        print("Oops report failed:", ex)
        import traceback; traceback.print_exc()
        job_map[report_id] = "Error"
    finally:
        db.close()

def get_report_status(report_id: str, job_map: dict):
    return job_map.get(report_id, "NotFound")
