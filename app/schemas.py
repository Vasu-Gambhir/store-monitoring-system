from sqlalchemy import Column, Integer, String, DateTime
from app.database import Base

# ORM models (probably should be split between schemas & models but whatever)

class StoreStatus(Base):
    __tablename__ = "store_status"

    id = Column(Integer, primary_key=True, index=True)
    store_id = Column(String, index=True)
    timestamp_utc = Column(DateTime)
    status = Column(String)

class BusinessHours(Base):
    __tablename__ = "business_hours"

    id = Column(Integer, primary_key=True, index=True)
    store_id = Column(String, index=True)
    day_of_week = Column(Integer)  # 0 = Mon, etc.
    start_time_local = Column(String)  # e.g. "09:00"
    end_time_local = Column(String)

class StoreTimezone(Base):
    __tablename__ = "store_timezones"

    id = Column(Integer, primary_key=True, index=True)
    store_id = Column(String, index=True)
    timezone_str = Column(String)
