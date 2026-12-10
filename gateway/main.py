import os
import pytest 
import asyncio
import sqlite3
import pandas as pd 
from pathlib import Path
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch, Mock, call
from gateway.programPath import app 

from data.seed_data import read_files, DATA_DIR, GROUPS_CSV
from services.user_service.account import (
    create_event,
    AttendeeDisplay,
    OrganizerDisplay,
    UserProfile,
    EventRegistration as registration,
    EventRegistrationService as registration_service
)

from data.event_database import (
    add_user_event, 
    update_event_name, 
    get_event, 
    update_start_date_time, 
    update_end_date_time, 
    update_event_location, 
    update_event_description, 
    update_event_capacity, 
    delete_event,
    get_all_events
)
from services.user_service import account
from services.event_recommendations.eventRecommendation import RecommendationEngine

from .programPath import get_user_profile

#test database files load correctly
def test_data_directory_exists():
    """Verify that the data directory and CSV files are present in the repository."""
    assert DATA_DIR.exists(), "Data directory does not exist!"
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

#profile test
username = "Ryan"
user_id = 1
user_email = "ryan@gmail.com"
home_zip = 11301
desired_zip_code_list = [11229, 11230, 10010, 11368, 11367, 10301]
user_bio = "karoke and film"
events_view_list = [""]
event_save_list = []
event_attend_list = []
event_dismissed_list = []
event_rated_dict = {}
hobby_rated_list = {"Film": 10, "Sports": 9, "Theater": 10, "Hiking": 7, "Nature": 8}
User = UserProfile(user_id, username, user_email, home_zip, desired_zip_code_list, user_bio, events_view_list, event_save_list, event_attend_list, event_dismissed_list, event_rated_dict, hobby_rated_list)

print("User hobbies:", User.hobbies_rated)
print("desired zip codes:", User.desired_zip_codes)
print("home zip code:", User.home_zip_code)

async def test_profile_api():
    retrieved_profile = await get_user_profile(User.user_id)
    print("Retrieved profile:", retrieved_profile)

asyncio.run(test_profile_api())

#test add event
event_id = add_user_event(
    event_name="Python Networking Workshop",
    start_date_time="2026-12-15 14:00",
    organizer_id=1,
    max_capacity=30,
    end_date_time="2026-12-15 16:00",
    event_location="Hunter College",
    zip_code="10065",
    borough="Manhattan",
    description="A workshop for students interested in Python and software development."
)

print("Created event ID:", event_id)

#get event daya
# Get event data
event_data = get_event(event_id)
print(event_data)

organizer = event_data["organizer_id"]

# Update event name
result = update_event_name(event_id, "Tech Mixer", organizer)
print(result)

# Update start date/time
result = update_start_date_time(event_id, "2026-12-15 10:00", organizer)
print(result)

# Update end date/time
result = update_end_date_time(event_id, "2026-12-15 16:00", organizer)
print(result)

# Update event location
result = update_event_location(
    event_id,
    "Brooklyn College",
    organizer,
    new_borough="Brooklyn",
    new_zip_code="11229"
)
print(result)

# Update description
result = update_event_description(
    event_id,
    "new_description",
    organizer
)
print(result)

# Retrieve updated event
event_data = get_event(event_id)
print("Updated event:", event_data)

def test_update_event_capacity(test_event):
    print("Before update:", get_event(test_event)["max_capacity"])

    result = update_event_capacity(test_event, 50, 1)
    print("Update result:", result)

    updated_event = get_event(test_event)
    print("After update:", updated_event["max_capacity"])
    print("Full event:", updated_event)

    assert result == "updated"
    assert updated_event["max_capacity"] == 50

print(test_update_event_capacity(event_id))


def test_update_capacity_wrong_organizer(test_event):
    result = update_event_capacity(test_event, 50, 9999)

    assert result == "forbidden"
    assert get_event(test_event)["max_capacity"] == 50

print(test_update_capacity_wrong_organizer(event_id))


def test_update_capacity_event_not_found():
    result = update_event_capacity(999999, 50, 1001)

    assert result == "not_found"

test_update_capacity_event_not_found()

def test_delete_event_wrong_organizer(test_event):
    result = delete_event(test_event, 9999)

    assert result == "forbidden"
    assert get_event(test_event) is not None
print(test_delete_event_wrong_organizer(event_id))

def test_delete_event(test_event):
    result = delete_event(test_event, 1)

    assert result == "deleted"
    assert get_event(test_event) is None

print(test_delete_event(event_id))

def test_delete_event_not_found():
    result = delete_event(999999, 1001)

    assert result == "not_found"
test_delete_event_not_found()

#rsvp tests
#event registration tests (attendee) 
def test_submit_rsvp_event_not_found(monkeypatch):
    monkeypatch.setattr(registration, "get_event", lambda event_id: None)
    rsvp = registration(1, 10, 25, "Alex")

    assert rsvp.submit_rsvp() == "event_not_found"

def test_submit_rsvp_user_not_found(monkeypatch):
    monkeypatch.setattr(
        registration,
        "get_event",
        lambda event_id: {"open_registration": True}
    )
    monkeypatch.setattr(registration, "get_user", lambda user_id: None)

    rsvp = registration(1, 10, 25, "Alex")

    assert rsvp.submit_rsvp() == "user_not_found"

def test_submit_rsvp_success(monkeypatch):
    monkeypatch.setattr(
        account,
        "get_event",
        lambda event_id: {"open_registration": True}
    )
    monkeypatch.setattr(
        account,
        "get_user",
        lambda user_id: {"user_id": user_id}
    )
    monkeypatch.setattr(
        account,
        "add_rsvp",
        lambda event_id, user_id: "pending"
    )

    rsvp = registration(1, 10, 25, "Alex")

    assert rsvp.submit_rsvp() == "pending"

#event registration service (host)
def make_service():
    return registration_service(
        host_id=1,
        attendee_id=25,
        event_id=10,
        registration_status="pending"
    )

def test_approve_rsvp_forbidden(monkeypatch):
    #set test
    monkeypatch.setattr(
        registration,
        "get_event",
        lambda event_id: {"organizer_id": 2, "max_capacity": 30}
    )

    #use tested event registration 
    service = make_service()
    result = service.approve_waiting_list(10, 1, 25, "approved")
    assert result == "forbidden"

def test_approve_rsvp_event_full(monkeypatch):
    monkeypatch.setattr(
        registration,
        "get_event",
        lambda event_id: {"organizer_id": 1, "max_capacity": 30}
    )
    monkeypatch.setattr(
        registration,
        "get_approved_rsvp_count",
        lambda event_id: 30
    )

    service = make_service()
    result = service.approve_waiting_list(10, 1, 25, "approved")
    assert result == "event_full"

def test_reject_rsvp_success(monkeypatch):
    monkeypatch.setattr(
        registration,
        "get_event",
        lambda event_id: {"organizer_id": 1, "max_capacity": 30}
    )
    monkeypatch.setattr(
        registration,
        "update_rsvp_status",
        lambda event_id, user_id, decision: "updated"
    )

    service = make_service()
    result = service.approve_waiting_list(10, 1, 25, "rejected")
    assert result == "updated"

#recommendation tests
client = TestClient(app)
def test_get_recommendation_profile():
    mock_profile = {
        "user_id": 6,
        "name": "Ryan",
        "email": "ryan@gmail.com",
        "home_zip_code": "11301",
        "desired_zip_codes": ["11229", "11230"],
        "bio": "Interested in film",
        "events_viewed": [],
        "events_saved": [],
        "events_attended": [],
        "events_dismissed": [],
        "events_rated": {},
        "hobbies_rated": {
            "Film": 10,
            "Sports": 9,
            "Theater": 10
        }
    }

    mock_response = AsyncMock()
    mock_response.json.return_value = mock_profile

    with patch(
        "gateway.programPath.call_service",
        new_callable=AsyncMock,
        return_value=mock_response
    ), patch("gateway.programPath.check"):

        response = client.get("/api/recommendations/6/profile")

    assert response.status_code == 200

    data = response.json()

    assert data["user_id"] == 6
    assert data["hobbies_rated"] == mock_profile["hobbies_rated"]
    assert data["home_zip_code"] == "11301"
    assert data["desired_zip_codes"] == ["11229", "11230"]
print(test_get_recommendation_profile())

events = get_all_events()
events_df = pd.DataFrame(events)

def test_no_rated_hobbies_returns_zero_scores():
    # Arrange
    user_profile = User
    engine = RecommendationEngine(user_profile, events_df)

    # Action
    scores = engine.calculate_hobby_scores()

    # Assert
    assert scores == [0.0] * len(events_df)

print(test_no_rated_hobbies_returns_zero_scores())
