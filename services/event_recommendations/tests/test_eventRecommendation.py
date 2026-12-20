from types import SimpleNamespace

import pandas as pd
import pytest

from services.event_recommendations import eventRecommendation as engine_mod
from data.event_database import get_all_events

# =====================================================================
# Helpers
# =====================================================================
def make_user(hobbies, home="11301", desired=()):
    """Simple stand-in for UserProfile with only the fields the engine reads."""
    return SimpleNamespace(
        hobbies_rated=hobbies,
        home_zip_code=home,
        desired_zip_codes=list(desired),
    )


events = get_all_events()
events_df = pd.DataFrame(events)

def test_no_rated_hobbies_returns_zero_scores():
    user_profile = make_user(None)
    engine = engine_mod.RecommendationEngine(user_profile, events_df)

    scores = engine.calculate_hobby_scores()

    assert scores == [0.0] * len(events_df)

def make_events(descriptions, zips=None):
    """Build an events DataFrame with the columns the engine expects."""
    n = len(descriptions)
    return pd.DataFrame({
        "event_id": list(range(1, n + 1)),
        "event_name": [f"Event {i}" for i in range(1, n + 1)],
        "event_type": ["Misc"] * n,
        "description": descriptions,
        "zip_code": zips if zips is not None else ["11301"] * n,
        "event_location": ["Somewhere"] * n,
    })

@pytest.fixture
def fake_db(monkeypatch):
    """
    Simulates the event database.
    By default every event exists, has no capacity limit, and has 0 RSVPs.
    Tests change these dictionaries to set up a specific case.
    """
    db = {
        "capacity": {},     # event_id -> max_capacity
        "rsvps": {},        # event_id -> approved RSVP count
        "missing": set(),   # event_ids that don't exist
    }

    def fake_get_event(event_id):
        if event_id in db["missing"]:
            return None
        return {"max_capacity": db["capacity"].get(event_id)}

    def fake_get_approved_rsvp_count(event_id):
        return db["rsvps"].get(event_id, 0)

    monkeypatch.setattr(engine_mod, "get_event", fake_get_event)
    monkeypatch.setattr(engine_mod, "get_approved_rsvp_count", fake_get_approved_rsvp_count)
    return db


def isolate_scores(monkeypatch, engine, scores):
    """Replace TF-IDF scoring with fixed numbers so zip tests only test zip logic."""
    monkeypatch.setattr(engine, "calculate_hobby_scores", lambda: scores)


# =====================================================================
# Unit 1: calculate_hobby_scores
# =====================================================================

def test_empty_hobbies_returns_zeros():
    # Arrange
    engine = engine_mod.RecommendationEngine(
        make_user({}),
        make_events(["sports game"])
    )

    # Act
    scores = engine.calculate_hobby_scores()

    # Assert
    assert scores == [0.0]


def test_zero_ratings_return_zeros():
    # Arrange
    engine = engine_mod.RecommendationEngine(
        make_user({"Sports": 0}),
        make_events(["sports game"])
    )

    # Act
    scores = engine.calculate_hobby_scores()

    # Assert
    assert scores == [0.0]


def test_negative_rating_is_ignored():
    # Arrange
    events = make_events(["sports game", "theater show"])
    with_negative = engine_mod.RecommendationEngine(make_user({"Sports": 5, "Theater": -10}), events)
    sports_only = engine_mod.RecommendationEngine(make_user({"Sports": 5}), events)
    # Act
    scores = with_negative.calculate_hobby_scores()
    # Assert
    assert scores == pytest.approx(sports_only.calculate_hobby_scores())


def test_matching_hobby_scores_above_zero():
    # Arrange
    engine = engine_mod.RecommendationEngine(make_user({"Sports": 5}),
                                  make_events(["sports game", "theater show"]))
    # Act
    scores = engine.calculate_hobby_scores()
    # Assert
    assert scores[0] > 0


def test_unrelated_event_scores_zero():
    # Arrange
    engine = engine_mod.RecommendationEngine(make_user({"Sports": 5}),
                                  make_events(["sports game", "theater show"]))
    # Act
    scores = engine.calculate_hobby_scores()
    # Assert
    assert scores[1] == 0


def test_scores_never_exceed_one():
    # Arrange
    engine = engine_mod.RecommendationEngine(make_user({"Sports": 10, "Theater": 10}),
                                  make_events(["sports theater", "sports", "theater"]))
    # Act
    scores = engine.calculate_hobby_scores()
    # Assert
    assert all(s <= 1.0 + 1e-9 for s in scores)


def test_no_events_raises_value_error():
    # Arrange
    engine = engine_mod.RecommendationEngine(make_user({"Sports": 5}), make_events([]))
    # Act / Assert
    with pytest.raises(ValueError):
        engine.calculate_hobby_scores()

def test_missing_description_scores_zero():
    # Arrange
    engine = engine_mod.RecommendationEngine(make_user({"Sports": 5}), make_events(["sports game", None]))
    # Act
    scores = engine.calculate_hobby_scores()
    # Assert
    assert scores[1] == 0


def test_hobby_match_ignores_case():
    # Arrange
    engine = engine_mod.RecommendationEngine(make_user({"SPORTS": 5}), make_events(["sports game"]))
    # Act
    scores = engine.calculate_hobby_scores()
    # Assert
    assert scores[0] > 0

# =====================================================================
# Unit 2: zip_code_based (uses fake_db, TF-IDF replaced with fixed scores)
# =====================================================================

def test_home_zip_score_is_doubled(fake_db, monkeypatch):
    # Arrange
    engine = engine_mod.RecommendationEngine(make_user({"Sports": 5}, home="11301"),
                                  make_events(["x"], zips=["11301"]))
    isolate_scores(monkeypatch, engine, [0.5])
    # Act
    results = engine.zip_code_based()
    # Assert
    assert results[0][0] == -1.0   # 0.5 * 2, stored negative for the max-heap


def test_desired_zip_score_is_unchanged(fake_db, monkeypatch):
    # Arrange
    engine = engine_mod.RecommendationEngine(make_user({"Sports": 5}, home="11301", desired=["10010"]),
                                  make_events(["x"], zips=["10010"]))
    isolate_scores(monkeypatch, engine, [0.5])
    # Act
    results = engine.zip_code_based()
    # Assert
    assert results[0][0] == -0.5


def test_event_at_capacity_excluded(fake_db, monkeypatch):
    # Arrange
    fake_db["capacity"][1] = 10
    fake_db["rsvps"][1] = 10
    engine = engine_mod.RecommendationEngine(make_user({"Sports": 5}), make_events(["x"]))
    isolate_scores(monkeypatch, engine, [0.5])
    # Act
    results = engine.zip_code_based()
    # Assert
    assert results == []


def test_event_below_capacity_included(fake_db, monkeypatch):
    # Arrange
    fake_db["capacity"][1] = 10
    fake_db["rsvps"][1] = 9
    engine = engine_mod.RecommendationEngine(make_user({"Sports": 5}), make_events(["x"]))
    isolate_scores(monkeypatch, engine, [0.5])
    # Act
    results = engine.zip_code_based()
    # Assert
    assert len(results) == 1


def test_zero_capacity_event_excluded(fake_db, monkeypatch):
    # Arrange
    fake_db["capacity"][1] = 0
    engine = engine_mod.RecommendationEngine(make_user({"Sports": 5}), make_events(["x"]))
    isolate_scores(monkeypatch, engine, [0.5])
    # Act
    results = engine.zip_code_based()
    # Assert
    assert results == []


def test_no_capacity_limit_included(fake_db, monkeypatch):
    # Arrange
    fake_db["capacity"][1] = None
    fake_db["rsvps"][1] = 500
    engine = engine_mod.RecommendationEngine(make_user({"Sports": 5}), make_events(["x"]))
    isolate_scores(monkeypatch, engine, [0.5])
    # Act
    results = engine.zip_code_based()
    # Assert
    assert len(results) == 1


def test_missing_event_excluded(fake_db, monkeypatch):
    # Arrange
    fake_db["missing"].add(1)
    engine = engine_mod.RecommendationEngine(make_user({"Sports": 5}), make_events(["x"]))
    isolate_scores(monkeypatch, engine, [0.5])
    # Act
    results = engine.zip_code_based()
    # Assert
    assert results == []


def test_int_zip_matches_string_zip(fake_db, monkeypatch):
    # Arrange
    engine = engine_mod.RecommendationEngine(make_user({"Sports": 5}, home=11301),
                                  make_events(["x"], zips=["11301"]))
    isolate_scores(monkeypatch, engine, [0.5])
    # Act
    results = engine.zip_code_based()
    # Assert
    assert len(results) == 1

def test_over_capacity_event_excluded(fake_db, monkeypatch):
    # Arrange
    fake_db["capacity"][1] = 10
    fake_db["rsvps"][1] = 11
    engine = engine_mod.RecommendationEngine(make_user({"Sports": 5}), make_events(["x"]))
    isolate_scores(monkeypatch, engine, [0.5])
    # Act
    results = engine.zip_code_based()
    # Assert
    assert results == []


def test_exactly_ten_events_all_returned(fake_db, monkeypatch):
    # Arrange
    engine = engine_mod.RecommendationEngine(make_user({"Sports": 5}), make_events(["x"] * 10))
    isolate_scores(monkeypatch, engine, [0.5] * 10)
    # Act
    results = engine.zip_code_based()
    # Assert
    assert len(results) == 10


def test_no_events_returns_empty_list(fake_db, monkeypatch):
    # Arrange
    engine = engine_mod.RecommendationEngine(make_user({"Sports": 5}), make_events([]))
    isolate_scores(monkeypatch, engine, [])
    # Act
    results = engine.zip_code_based()
    # Assert
    assert results == []


def test_home_zip_wins_when_also_desired(fake_db, monkeypatch):
    # Arrange
    engine = engine_mod.RecommendationEngine(make_user({"Sports": 5}, home="11301", desired=["11301"]),
                                  make_events(["x"], zips=["11301"]))
    isolate_scores(monkeypatch, engine, [0.5])
    # Act
    results = engine.zip_code_based()
    # Assert
    assert results[0][0] == -1.0


# =====================================================================
# Unit 1: calculate_hobby_scores
# =====================================================================

def test_none_hobbies_returns_zeros():
    # Arrange
    engine = engine_mod.RecommendationEngine(make_user(None), make_events(["sports game"]))
    # Act
    scores = engine.calculate_hobby_scores()
    # Assert
    assert scores == [0.0]


# =====================================================================
# Unit 2: zip_code_based (uses fake_db, TF-IDF replaced with fixed scores)
# =====================================================================

def test_home_zip_event_included(fake_db, monkeypatch):
    # Arrange
    engine = engine_mod.RecommendationEngine(make_user({"Sports": 5}, home="11301"),
                                  make_events(["x"], zips=["11301"]))
    isolate_scores(monkeypatch, engine, [0.5])
    # Act
    results = engine.zip_code_based()
    # Assert
    assert len(results) == 1


def test_other_zip_event_excluded(fake_db, monkeypatch):
    # Arrange
    engine = engine_mod.RecommendationEngine(make_user({"Sports": 5}, home="11301", desired=["10010"]),
                                  make_events(["x"], zips=["99999"]))
    isolate_scores(monkeypatch, engine, [0.5])
    # Act
    results = engine.zip_code_based()
    # Assert
    assert results == []

def test_returns_at_most_ten(fake_db, monkeypatch):
    # Arrange
    engine = engine_mod.RecommendationEngine(make_user({"Sports": 5}), make_events(["x"] * 15))
    isolate_scores(monkeypatch, engine, [0.5] * 15)
    # Act
    results = engine.zip_code_based()
    # Assert
    assert len(results) == 10