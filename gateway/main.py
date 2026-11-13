import os
from pathlib import Path
from seed_data import read_files, DATA_DIR, EVENTS_CSV, GROUPS_CSV

#test database files load correctly
def test_data_directory_exists():
    """Verify that the data directory and CSV files are present in the repository."""
    assert DATA_DIR.exists(), "Data directory does not exist!"
    assert EVENTS_CSV.exists(), "nyc_permitted_events.csv is missing!"
    assert GROUPS_CSV.exists(), "dcla_cultural_orgs.csv is missing!"

#clean data + check to see if it works
def test_read_files_csv():
    "make sure the files load dataframe + clean columns"
    df = read_files(GROUPS_CSV) 

    assert df is not None, "read_files should return None for the groups csv"
    assert not df.empty, "Cultural Organizations DataFrame is empty!"

    for col in df.columns:
        assert " " not in col, f"Column name '{col}' has spaces."
        assert col == col.lower(), f"Column name '{col}' is not formatter correctly"

        if col != col.lower():
            col = col.lower()
            assert f"{col} is formatted correctly now!"
