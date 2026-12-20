import os
import io
import certifi
import uuid
from pathlib import Path
from typing import Optional
import pandas as pd
import geopandas as gpd
import requests
from sqlalchemy import create_engine, String, Integer, DateTime
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

#testing recs
from services.event_recommendations.eventRecommendation import RecommendationEngine
from services.user_service.account import UserProfile
from data.event_database import insert_parks_events

# 1. SETUP PATHS
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = Path(__file__).resolve().parent

#EVENTS_CSV = DATA_DIR / #replace w/ new data: https://data.cityofnewyork.us/City-Government/NYC-Parks-Public-Events-Upcoming-14-Days/w3wp-dpdi/data_preview
GROUPS_CSV = DATA_DIR / "dcla_cultural_orgs.csv"
PARKS_EVENTS_URL = "https://data.cityofnewyork.us/resource/w3wp-dpdi.json"
ZIP_BOUNDARIES_URL = "https://data.cityofnewyork.us/resource/35j5-n34v.geojson"
ZIP_BOUNDARIES_FILE = DATA_DIR / "zip_boundaries.geojson"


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
import time

MAX_ATTEMPTS = 5
RETRY_DELAY = 2


def fetch_park_events():
    for attempt in range(MAX_ATTEMPTS):
        try:
            response = requests.get(
                PARKS_EVENTS_URL,
                params={"$limit": 100},
                timeout=60
            )

            print("API status code:", response.status_code)
            print("API response:", response.text[:500])

            response.raise_for_status()

            return pd.DataFrame(response.json())

        except requests.exceptions.HTTPError as e:
            if response.status_code != 503:
                raise

            print(
                f"API unavailable. Attempt {attempt + 1}/{MAX_ATTEMPTS}"
            )

        except requests.exceptions.RequestException as e:
            print(f"Request failed: {e}")

        if attempt < MAX_ATTEMPTS - 1:
            delay = RETRY_DELAY * (2 ** attempt)
            print(f"Retrying in {delay} seconds...")
            time.sleep(delay)

    raise RuntimeError(
        f"NYC Parks API unavailable after {MAX_ATTEMPTS} attempts."
    )


#old
#def fetch_park_events():
#    response = requests.get(PARKS_EVENTS_URL, params={"$limit": 10},timeout=60)
#    response.raise_for_status()

#    return pd.DataFrame(response.json())

def download_zip_boundaries():
    response = requests.get(
        ZIP_BOUNDARIES_URL,
        timeout=60,
        verify=certifi.where()
    )
    response.raise_for_status()

    ZIP_BOUNDARIES_FILE.parent.mkdir(parents=True, exist_ok=True)
    ZIP_BOUNDARIES_FILE.write_bytes(response.content)

    print("ZIP boundaries downloaded successfully!")

def load_zip_boundaries():
    zip_boundaries = gpd.read_file(ZIP_BOUNDARIES_FILE)
    return zip_boundaries

def add_event_zip_codes(events_df, boundaries):
    events_df = events_df.copy()

    # Split coordinate strings into latitude and longitude
    coordinates = events_df["coordinates"].str.split(
        ",", n=1, expand=True
    )

    events_df["latitude"] = pd.to_numeric(
        coordinates.iloc[:, 0].str.strip(), errors="coerce"
    )

    events_df["longitude"] = pd.to_numeric(
        coordinates.iloc[:, 1].str.strip(), errors="coerce"
    )

    print("Split coordinate columns:")
    print(coordinates.head())

    print("Latitude:")
    print(events_df["latitude"].head())

    print("Longitude:")
    print(events_df["longitude"].head())

    # Create geographic points
    events_gdf = gpd.GeoDataFrame(
        events_df,
        geometry=gpd.points_from_xy(
            events_df["longitude"],
            events_df["latitude"]
        ),
        crs="EPSG:4326"
    )

    # Match event points to ZIP-code polygons
    matched_events = gpd.sjoin(
        events_gdf,
        boundaries[["zcta5", "geometry"]],
        how="left",
        predicate="within"
    )
    print("ZIP matching results:")
    print(matched_events[["zcta5"]].head(10))

    print("Events matched to ZIP codes:", matched_events["zcta5"].notna().sum())
    print("Events without ZIP codes:", matched_events["zcta5"].isna().sum())

    # Add ZIP code to each event
    matched_events["zip_code"] = matched_events["zcta5"]

    # Remove temporary columns
    matched_events = matched_events.drop(
        columns=[
            "geometry", "index_right", "zcta5",
            "latitude", "longitude"
        ],
        errors="ignore"
    )

    return pd.DataFrame(matched_events)

def clean_parks_events(events_df, start_date):
    events_df = events_df.copy()

    print("\n--- EVENT CLEANING SUMMARY ---")
    print("Initial events:", len(events_df))

    # 1. Remove events without registration links
    events_df["registration_url"] = (
        events_df["registration_url"].fillna("").astype(str).str.strip()
    )

    events_df = events_df[
        events_df["registration_url"] != ""
    ].copy()

    print("After registration filter:", len(events_df))

    # 2. Replace missing contact phone numbers
    events_df["contact_phone"] = (
        events_df["contact_phone"]
        .fillna("Private or Undisclosed")
        .replace("", "Private or Undisclosed")
    )

    # 3. Clean text fields
    text_columns = [
        "title", "description", "registration_description",
        "parknames", "location", "categories"
    ]

    for column in text_columns:
        events_df[column] = (
            events_df[column].fillna("").astype(str).str.strip()
        )

    # 4. Parse dates
    events_df["parsed_start_date"] = pd.to_datetime(
        events_df["starttime"], errors="coerce"
    )
    events_df["parsed_end_date"] = pd.to_datetime(
        events_df["endtime"], errors="coerce"
    )

    # 5. Filter upcoming events
    current_time = pd.Timestamp.now()
    cutoff_date = max(current_time, pd.to_datetime(start_date))

    events_df = events_df[
        events_df["parsed_start_date"] >= cutoff_date
    ].copy()

    print("After upcoming events filter:", len(events_df))
    print("Current time:", current_time)
    print("Cutoff date:", cutoff_date)

    # After filtering events without registration URLs
    print("After registration URL filter:", len(events_df))

    # After filtering events by upcoming start date
    print("After upcoming events filter:", len(events_df))

    # At the very end, before returning
    print("Final cleaned events:", len(events_df))

    print("After date filter:", len(events_df))
    print("Current time:", current_time)
    print("Cutoff date:", cutoff_date)
    print(events_df[["starttime", "parsed_start_date"]].head())

    # 6. Sort events by start date, earliest first
    events_df = events_df.sort_values(
        by="parsed_start_date",
        ascending=True
    )

    # 7. Convert dates to the backend's string format
    events_df["starttime"] = (
        events_df["parsed_start_date"].dt.strftime("%Y-%m-%d %H:%M:%S")
    )
    events_df["endtime"] = (
        events_df["parsed_end_date"].dt.strftime("%Y-%m-%d %H:%M:%S")
    )
    
    #6. add zip code data to df
    print("Events remaining before ZIP matching:", len(events_df))
    print("Coordinate values remaining:")
    print(events_df["coordinates"].head(10).to_list())

    zip_code_boundaries = load_zip_boundaries()
    events_df = add_event_zip_codes(events_df, zip_code_boundaries)
    
    # 7. Sort events by start date, earliest first
    events_df = events_df.sort_values(
        by="parsed_start_date",
        ascending=True
    )

    # 8. Rename fields
    events_df = events_df.rename(columns={
        "guid": "event_id",
        "title": "event_name",
        "categories": "event_type",
        "parknames": "park_name",
        "location": "event_location",
        "starttime": "start_date_time",
        "endtime": "end_date_time",
    })

    # 9. Keep relevant fields; exclude instructor and image
    columns_to_keep = [
        "event_id",
        "event_name",
        "description",
        "event_type",
        "registration_url",
        "registration_description",
        "parkids",
        "park_name",
        "start_date_time",
        "end_date_time",
        "contact_phone",
        "event_location",
        "zip_code",
        "link",
        "max_capacity",
        "open_registration",
        "organizer_id",
    ]

    # NYC Parks does not provide capacity or organizer IDs
    events_df["max_capacity"] = None
    events_df["organizer_id"] = None

    # Registration status is unknown; a URL does not prove registration is open
    events_df["open_registration"] = True
    print(events_df.columns.tolist())

    return events_df[columns_to_keep].copy()

def clean_orgs_data(orgs_df: pd.DataFrame) -> pd.DataFrame:
    """Cleans the cultural organizations dataframe."""
    print("\n🧹 Cleaning Cultural Organizations Data...")
    if "postcode" in orgs_df.columns:
        orgs_df["postcode"] = orgs_df["postcode"].astype(str).str.extract(r"(\d{5})")
        orgs_df = orgs_df[orgs_df["postcode"].notnull()]
    print(f"  ✅ Retained {len(orgs_df):,} organization rows.")
    return orgs_df

# 5. MAIN SEEDING PIPELINE
#def run_seed():
#    engine = create_engine(f"sqlite:///{DB_PATH}")
#    Base.metadata.create_all(engine)

    # Ingest Events
#    raw_events = read_files(EVENTS_CSV)
#    if raw_events is not None:
#        clean_events = clean_events_data(raw_events)
#        clean_events.to_sql("events_permitted", con=engine, if_exists="replace", index=False)
#        print("💾 Saved 'events_permitted' table to sqlite.db")

    # Ingest Cultural Groups
#    raw_orgs = read_files(GROUPS_CSV)
#    if raw_orgs is not None:
#        clean_orgs = clean_orgs_data(raw_orgs)
#        clean_orgs.to_sql("cultural_orgs", con=engine, if_exists="replace", index=False)
#        print("💾 Saved 'cultural_orgs' table to sqlite.db")

#    print("\n🎉 Seeding complete!")

if __name__ == "__main__":
    raw_events = fetch_park_events()
    print("Total events:", len(raw_events))
    print("Missing GUIDs:", raw_events["guid"].isna().sum())
    print("Duplicate GUIDs:", raw_events["guid"].duplicated().sum())

    #print("Coordinate column exists:", "coordinates" in raw_events.columns)
    #print("Coordinate values:")
    #print(raw_events["coordinates"].head(10).to_list())
    #print("Coordinate data types:")
    #print(raw_events["coordinates"].isna().sum())
    #print(raw_events["coordinates"].dtype)

    start_date = "2026-12-08"
    print("Raw events fetched:", len(raw_events))
    clean_events = clean_parks_events(raw_events, start_date)
    print(clean_events.columns.tolist())
    print(clean_events[["event_name", "event_type"]].head())
    
    #insert_parks_events(clean_events)
    print("Clean events ready for insertion:", len(clean_events))
    
    # TEST HOBBY-BASED RECOMMENDATIONS
    # Test recommendation engine using Ryan's existing profile
    test_user = UserProfile(
        1,
        "Ryan",
        "ryan@gmail.com",
        11301,
        [11229, 11230, 10010, 11368, 11367, 10301],
        "karaoke and film",
        [""],
        [],
        [],
        [],
        {},
        {
            "Film": 10,
            "Sports": 9,
            "Theater": 10,
            "Hiking": 7,
            "Nature": 8
        }
    )

    print("\nColumns passed to recommendation engine:")
    print(raw_events.columns.tolist())

    print("\nDoes event_type exist?")
    print("event_type" in raw_events.columns)

    print("\nDoes description exist?")
    #print("description" in raw_events.columns)

    print("\nCleaned event dataset")
    print(clean_events.columns.tolist())
    
    # Initialize recommendation engine with profile and cleaned events
    recommendation_engine = RecommendationEngine(test_user, clean_events)
    print("\nEvents passed to engine:", len(recommendation_engine.events_df))
    
    #test sample text is completed
    #print("\nSample event text:")
    #for _, event in recommendation_engine.events_df.head(3).iterrows():
    #    print("Event type:", event["event_type"])
    #    print("Description:", str(event["description"])[:150], "...")

    #print("\nTF-IDF vocabulary:")
    #print(recommendation_engine.vectorizer.fit(
    #    recommendation_engine.events_df["event_type"].fillna("").astype(str)
    #    + " "
    #    + recommendation_engine.events_df["description"].fillna("").astype(str)
    #).vocabulary_)

    print("\nHobby scores:")
    print(recommendation_engine.calculate_hobby_scores())

    print("\nNumber of hobby scores:",
        len(recommendation_engine.calculate_hobby_scores()))
    # Test both recommendation methods
    zip_recommendations = recommendation_engine.zip_code_based()
    hobby_recommendations = recommendation_engine.hobby_based()

    print("\nZIP-based recommendations:")
    for recommendation in zip_recommendations:
        print(recommendation)

    #print("\nHobby-based recommendations:")
    #for recommendation in hobby_recommendations:
    #    print(recommendation)

    #print("checking for duplicates: ", clean_events["event_id"].duplicated().sum())
    #print("inspecting for duplicated event:", 
    #    clean_events[
    #        clean_events["event_name"] == "A Christmas Carol at the Merchant's House"
    #    ][["event_id", "event_name", "start_date_time", "event_location"]]
    #)

    #print("is this a duplicated event?: ", 
    #    clean_events[
    #        clean_events["event_name"] == "A Christmas Carol at the Merchant's House"
    #    ][["event_id", "event_name", "start_date_time", "end_date_time"]]
    #)

    #print(clean_events[["event_name", "zip_code"]])
    #print("Final event count:", len(clean_events))

    #print(clean_events[["event_name", "event_location", "zip_code"]].head(10))
    #print("Total events:", len(clean_events))
    #print("Events with ZIP codes:", clean_events["zip_code"].notna().sum())
    #print("Events without ZIP codes:", clean_events["zip_code"].isna().sum())
