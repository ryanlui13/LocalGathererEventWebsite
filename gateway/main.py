import os
import pytest 
from pathlib import Path
from ..data.seed_data import read_files, DATA_DIR, EVENTS_CSV, GROUPS_CSV
from ..services.user_service.account import (
    create_event,
    AttendeeDisplay,
    OrganizerDisplay,
    UserProfile
)

from unittest.mock import Mock, call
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

class TestSubject():
    def test_add_observer(self):
        event = create_event()
        attendee = AttendeeDisplay()
        event.add_observer(attendee)

        host = OrganizerDisplay()
        event.add_observer(host)

        assert (attendee in event.observers) 
        assert (host in event.observers)

    def test_remove_observer(self):
        event = create_event()
        attendee = AttendeeDisplay()

        event.add_observer(attendee)
        event.remove_observer(attendee)

        assert attendee not in event.observers

class TestObserver():
    def test_observer_recieves_notification(self):
        event = create_event()

        #get each observer's info
        attendee = Mock()
        host = Mock()

        event.add_observer(attendee)
        event.add_observer(host)

        #test methods from subject class 
        event.update_location("Central Prk W, New York, NY 10019", "10019")
        event.add_attendee("Bob")
        event.update_time("2026-11-21", "7:00 PM") 

        attendee.update.assert_has_calls([
            call(event),
            call(event),
            call(event)
        ])

        host.update.assert_has_calls([
            call(event),
            call(event),
            call(event)
        ])

#test zip code validation 
def test_add_zip_code():
    profile = UserProfile.__new__(UserProfile)
    profile.home_zip_code = []
    profile.desired_zip_codes = []

    # Test valid home ZIP code
    profile.add_zip_code(["10001"], "home")
    assert "10001" in profile.home_zip_code

    # Test valid desired ZIP code
    profile.add_zip_code(["11201"], "desired")
    assert "11201" in profile.desired_zip_codes

    # Test invalid NYC ZIP code
    with pytest.raises(ValueError, match="Please enter a valid NYC ZIP code"):
        profile.add_zip_code(["12345"], "home")
