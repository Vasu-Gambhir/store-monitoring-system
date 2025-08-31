import pandas as pd
from app.database import SessionLocal
from app.schemas import StoreStatus, BusinessHours, StoreTimezone

def load_all_csv_data():
    db = SessionLocal()
    try:
        print("Clearing existing tables...")
        db.query(StoreStatus).delete()
        db.query(BusinessHours).delete()
        db.query(StoreTimezone).delete()
        db.commit()

        # Load store_status
        print("Loading store_status.csv...")
        status = pd.read_csv("data/store_status.csv")
        status['timestamp_utc'] = pd.to_datetime(status['timestamp_utc'].str.replace(' UTC', ''))

        for _, r in status.iterrows():
            # a bit verbose, but clearer
            s = StoreStatus(store_id=r['store_id'], timestamp_utc=r['timestamp_utc'], status=r['status'])
            db.add(s)

        # Load business hours
        print("Loading menu_hours.csv...")
        hours = pd.read_csv("data/menu_hours.csv")

        for _, r in hours.iterrows():
            bh = BusinessHours(
                store_id=r['store_id'],
                day_of_week=r['dayOfWeek'],
                start_time_local=r['start_time_local'],
                end_time_local=r['end_time_local']
            )
            db.add(bh)

        # Load timezones
        print("Loading timezones.csv...")
        tzs = pd.read_csv("data/timezones.csv")

        for _, r in tzs.iterrows():
            tz = StoreTimezone(store_id=r['store_id'], timezone_str=r['timezone_str'])
            db.add(tz)

        db.commit()
        print("Data loaded successfully!")

    except Exception as e:
        print("Error loading CSVs:", e)
        db.rollback()
        raise
    finally:
        db.close()

def get_data_counts():
    db = SessionLocal()
    try:
        return {
            "store_status": db.query(StoreStatus).count(),
            "business_hours": db.query(BusinessHours).count(),
            "timezones": db.query(StoreTimezone).count()
        }
    finally:
        db.close()
