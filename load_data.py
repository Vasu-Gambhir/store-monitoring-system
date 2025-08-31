from app.database import Base, engine
from app.utils.data_loader import load_all_csv_data, get_data_counts

def main():
    print("Starting data load...")
    print("Ensuring DB tables exist...")

    # create tables once
    Base.metadata.create_all(bind=engine)

    try:
        load_all_csv_data()

        # quick counts just to reassure myself
        counts = get_data_counts()
        print("\n=== Summary ===")
        print("Store Status rows:", counts.get("store_status", 0))
        print(f"Business Hours: {counts['business_hours']}")
        print(f"Timezones: {counts['timezones']}")
        print("Data loaded ✔")
        print("\nNext step: run -> python run.py")

    except Exception as e:
        print("!! Error during loading:", e)
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
