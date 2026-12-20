from services.user_service import account
from services.user_service.account import (
    EventRegistration as registration,
    EventRegistrationService as registration_service
)


# Event registration tests (attendee)

def test_submit_rsvp_event_not_found(monkeypatch):
    monkeypatch.setattr(account, "get_event", lambda event_id: None)

    rsvp = registration(1, 10, 25, "Alex")

    assert rsvp.submit_rsvp() == "event_not_found"


def test_submit_rsvp_user_not_found(monkeypatch):
    monkeypatch.setattr(
        account,
        "get_event",
        lambda event_id: {"open_registration": True}
    )
    monkeypatch.setattr(account, "get_user", lambda user_id: None)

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


# Event registration service tests (host)

def make_service():
    return registration_service(
        host_id=1,
        attendee_id=25,
        event_id=10,
        registration_status="pending"
    )


def test_approve_rsvp_forbidden(monkeypatch):
    monkeypatch.setattr(
        account,
        "get_event",
        lambda event_id: {"organizer_id": 2, "max_capacity": 30}
    )

    service = make_service()
    result = service.approve_waiting_list(10, 1, 25, "approved")

    assert result == "forbidden"


def test_approve_rsvp_event_full(monkeypatch):
    monkeypatch.setattr(
        account,
        "get_event",
        lambda event_id: {"organizer_id": 1, "max_capacity": 30}
    )
    monkeypatch.setattr(
        account,
        "get_rsvp_status",
        lambda event_id, user_id: "pending"
    )
    monkeypatch.setattr(
        account,
        "get_approved_rsvp_count",
        lambda event_id: 30
    )

    service = make_service()
    result = service.approve_waiting_list(10, 1, 25, "approved")

    assert result == "event_full"


def test_reject_rsvp_success(monkeypatch):
    monkeypatch.setattr(
        account,
        "get_event",
        lambda event_id: {"organizer_id": 1, "max_capacity": 30}
    )
    monkeypatch.setattr(
        account,
        "get_rsvp_status",
        lambda event_id, user_id: "pending"
    )
    monkeypatch.setattr(
        account,
        "update_rsvp_status",
        lambda event_id, user_id, decision: "updated"
    )

    service = make_service()
    result = service.approve_waiting_list(10, 1, 25, "rejected")

    assert result == "updated"