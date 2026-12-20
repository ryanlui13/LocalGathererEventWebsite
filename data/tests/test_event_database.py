import uuid
import pytest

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


# ============================================================
# Fixtures
# ============================================================

@pytest.fixture
def test_event():
    """Create a temporary event for each test and clean it up afterward."""

    event_id = str(uuid.uuid4().int)
    organizer_id = 1

    add_user_event(
        event_id=event_id,
        event_name="Python Networking Workshop",
        start_date_time="2026-12-15 14:00",
        organizer_id=organizer_id,
        max_capacity=30,
        end_date_time="2026-12-15 16:00",
        event_location="Hunter College",
        zip_code="10065",
        borough="Manhattan",
        description="A workshop for students interested in Python."
    )

    yield event_id

    # Cleanup after the test
    delete_event(event_id, organizer_id)


# ============================================================
# Unit 1: Add and retrieve events
# ============================================================

def test_add_and_get_event(test_event):
    event_data = get_event(test_event)

    assert event_data is not None
    assert event_data["event_id"] == test_event
    assert event_data["event_name"] == "Python Networking Workshop"
    assert event_data["organizer_id"] == 1


def test_get_all_events(test_event):
    events = get_all_events()

    assert any(event["event_id"] == test_event for event in events)


# ============================================================
# Unit 2: Update event information
# ============================================================

def test_update_event_information(test_event):
    organizer = get_event(test_event)["organizer_id"]

    assert update_event_name(test_event, "Tech Mixer", organizer) == "updated"

    assert update_start_date_time(
        test_event, "2026-12-15 10:00", organizer
    ) == "updated"

    assert update_end_date_time(
        test_event, "2026-12-15 16:00", organizer
    ) == "updated"

    assert update_event_location(
        test_event,
        "Brooklyn College",
        organizer,
        new_borough="Brooklyn",
        new_zip_code="11229"
    ) == "updated"

    assert update_event_description(
        test_event, "New event description", organizer
    ) == "updated"

    updated_event = get_event(test_event)

    assert updated_event["event_name"] == "Tech Mixer"
    assert updated_event["start_date_time"] == "2026-12-15 10:00"
    assert updated_event["event_location"] == "Brooklyn College"
    assert updated_event["borough"] == "Brooklyn"
    assert updated_event["zip_code"] == "11229"
    assert updated_event["description"] == "New event description"


# ============================================================
# Unit 3: Update event capacity
# ============================================================

def test_update_event_capacity(test_event):
    result = update_event_capacity(test_event, 50, 1)

    updated_event = get_event(test_event)

    assert result == "updated"
    assert updated_event["max_capacity"] == 50


def test_update_capacity_wrong_organizer(test_event):
    result = update_event_capacity(test_event, 50, 9999)

    assert result == "forbidden"
    assert get_event(test_event)["max_capacity"] == 30


def test_update_capacity_event_not_found():
    result = update_event_capacity("999999999", 50, 1)

    assert result == "not_found"


# ============================================================
# Unit 4: Delete events
# ============================================================

def test_delete_event_wrong_organizer(test_event):
    result = delete_event(test_event, 9999)

    assert result == "forbidden"
    assert get_event(test_event) is not None


def test_delete_event(test_event):
    result = delete_event(test_event, 1)

    assert result == "deleted"
    assert get_event(test_event) is None


def test_delete_event_not_found():
    result = delete_event("999999999", 1)

    assert result == "not_found"
