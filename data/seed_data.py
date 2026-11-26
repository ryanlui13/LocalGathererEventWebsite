import os
import uuid
from pathlib import Path
from typing import Optional
import pandas as pd
from sqlalchemy import create_engine, String, Integer, DateTime
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

# 1. SETUP PATHS
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "sqlite.db"

EVENTS_CSV = DATA_DIR / "nyc_permitted_events.csv"
GROUPS_CSV = DATA_DIR / "dcla_cultural_orgs.csv"

print(f"📁 Project Directory: {BASE_DIR}")
print(f"📂 Data Directory: {DATA_DIR}")

# 2. READ CSV HELPER
def read_files(file_path: Path) -> Optional[pd.DataFrame]:
    """Reads a CSV file into a pandas DataFrame with cleaned column names."""
    try:
        loaded_data = pd.read_csv(file_path)
        # Standardize column headers: lowercase, no spaces, no slashes
        loaded_data.columns = (
            loaded_data.columns.str.strip()
            .str.lower()
            .str.replace(" ", "_")
            .str.replace("/", "_")
        )

        if loaded_data.empty:
            print(f"⚠️ Warning: File at '{file_path}' is empty.")
            return None
        return loaded_data.dropna(how="all")

    except FileNotFoundError:
        print(f"❌ Error: File '{file_path}' was not found.")
        return None
    except Exception as e:
        print(f"❌ Error loading CSV file '{file_path}': {e}")
        return None

# 3. SQLALCHEMY MODELS (SQLite compatible)
class Base(DeclarativeBase):
    pass

class EventPermitted(Base):
    __tablename__ = "events_permitted"

    event_id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    event_name: Mapped[str] = mapped_column(String, nullable=False)
    start_date_time: Mapped[str] = mapped_column(String, nullable=True)
    end_date_time: Mapped[str] = mapped_column(String, nullable=True)
    event_type: Mapped[str] = mapped_column(String, nullable=True)
    event_borough: Mapped[str] = mapped_column(String, nullable=True)
    event_location: Mapped[str] = mapped_column(String, nullable=True)
    zip_code: Mapped[str] = mapped_column(String, nullable=True)

class CulturalOrg(Base):
    __tablename__ = "cultural_orgs"

    org_id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_name: Mapped[str] = mapped_column(String, nullable=False)
    address: Mapped[str] = mapped_column(String, nullable=True)
    city: Mapped[str] = mapped_column(String, nullable=True)
    state: Mapped[str] = mapped_column(String, nullable=True)
    postcode: Mapped[str] = mapped_column(String, nullable=True)
    discipline: Mapped[str] = mapped_column(String, nullable=True)
    borough: Mapped[str] = mapped_column(String, nullable=True)

# 4. LOAD & CLEAN FUNCTIONS
def clean_events_data(events_df: pd.DataFrame, start_date: str = "2026-09-22") -> pd.DataFrame:
    """Cleans and filters the permitted events dataframe."""
    print("\n🧹 Cleaning Permitted Events Data...")

    # 1. Parse date column (Start Date/Time became 'start_date_time')
    if "start_date_time" in events_df.columns:
        events_df["parsed_start_date"] = pd.to_datetime(events_df["start_date_time"], errors="coerce")
        
        # Filter for dates from target start date onwards
        current_time = pd.Timestamp.now()
        cutoff_date = max(current_time, pd.to_datetime(start_date))
        events_df = events_df[events_df["parsed_start_date"] >= cutoff_date].copy()

        events_df.sort_values(by="parsed_start_date", ascending=True)
    
    # 2. Extract 5-digit zip code if location or custom zip field exists
    # If no zip code column exists in raw permitted events, we extract from event_location or leave clean
    zip_col = next((c for c in ["zip_code", "postcode", "zip"] if c in events_df.columns), None)
    if zip_col:
        events_df["zip_code"] = events_df[zip_col].astype(str).str.extract(r"(\d{5})")
    
    print(f"  ✅ Retained {len(events_df):,} upcoming event rows.")
    return events_df

def clean_orgs_data(orgs_df: pd.DataFrame) -> pd.DataFrame:
    """Cleans the cultural organizations dataframe."""
    print("\n🧹 Cleaning Cultural Organizations Data...")
    if "postcode" in orgs_df.columns:
        orgs_df["postcode"] = orgs_df["postcode"].astype(str).str.extract(r"(\d{5})")
        orgs_df = orgs_df[orgs_df["postcode"].notnull()]
    print(f"  ✅ Retained {len(orgs_df):,} organization rows.")
    return orgs_df

# 5. MAIN SEEDING PIPELINE
def run_seed():
    engine = create_engine(f"sqlite:///{DB_PATH}")
    Base.metadata.create_all(engine)

    # Ingest Events
    raw_events = read_files(EVENTS_CSV)
    if raw_events is not None:
        clean_events = clean_events_data(raw_events)
        clean_events.to_sql("events_permitted", con=engine, if_exists="replace", index=False)
        print("💾 Saved 'events_permitted' table to sqlite.db")

    # Ingest Cultural Groups
    raw_orgs = read_files(GROUPS_CSV)
    if raw_orgs is not None:
        clean_orgs = clean_orgs_data(raw_orgs)
        clean_orgs.to_sql("cultural_orgs", con=engine, if_exists="replace", index=False)
        print("💾 Saved 'cultural_orgs' table to sqlite.db")

    print("\n🎉 Seeding complete!")

if __name__ == "__main__":
    run_seed()
