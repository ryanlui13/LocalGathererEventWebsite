# Testing

The automated unit test suite this group added from Engineering Software
Products ch. 9, and the continuous integration that runs it.

## Units Tested

- **`calculate_hobby_scores`** (class: RecommendationEngine): scores how well each event's description matches the hobbies the user rated, returning one score between 0 and 1 per event. https://github.com/CSCI-40500-77100-Fall-2026/se-project-group-2/blob/7cc41ed46165dfb2af119454f964c199bfb43bd2/services/event_recommendations/eventRecommendation.py#L59-L90
- **`zip_code_based`** (class: RecommendationEngine): recommends up to 10 events in the user's home or desired zip codes, skipping events that are full or missing, doubling the score of home-zip events, and ranking the results from best to worst. https://github.com/CSCI-40500-77100-Fall-2026/se-project-group-2/blob/7cc41ed46165dfb2af119454f964c199bfb43bd2/services/event_recommendations/eventRecommendation.py#L94-L163

## Test Design
Instead of using the real database, the tests use a fake database (`fake_db`) that controls whether an event exists, its capacity, and its RSVP count. Users and events are created with small helper functions (`make_user`, `make_events`), and the `zip_code_based` tests replace the hobby scores with a fixed value. This isolates each unit, so a failing test can only be caused by the method being tested, not by the database or other code.

#### `calculate_hobby_scores`

| Partition | Example input | Expected result | Test(s) |
|---|---|---|---|
| Hobbies not set | `hobbies_rated = None` | return 0.0 | `test_none_hobbies_returns_zeros` |
| No hobbies rated | `hobbies_rated = {}` | return 0.0| `test_empty_hobbies_returns_zeros` |
| All ratings are 0 | `{"Sports": 0}` | return 0.0 | `test_zero_ratings_return_zeros` |
| Negative ratings mixed with positive ones | `{"Sports": 5, "Theater": -10}` | Negative rating ignored; return 5 | `test_negative_rating_is_ignored` |
| Hobby word appears in the description | `{"Sports": 5}`, "sports game" | Score above 0 | `test_matching_hobby_scores_above_zero` |
| Hobby word does not appear in the description | `{"Sports": 5}`, "theater show" | Score of 0 | `test_unrelated_event_scores_zero` |
| Hobby written in different letter case | `{"SPORTS": 5}`, "sports game" | Score above 0 (matching ignores case) | `test_hobby_match_ignores_case` |
| Several hobbies with high ratings | `{"Sports": 10, "Theater": 10}` | Every score is at most 1 (scores are normalized) | `test_scores_never_exceed_one` |
| Event with no description | Description is `None` | Score of 0 for that event | `test_missing_description_scores_zero` |
| No events at all | Empty event table | Raises `ValueError` | `test_no_events_raises_value_error` |

- **Edge cases:** `test_scores_never_exceed_one` (upper limit of the score)
- **Forced errors:** `test_no_events_raises_value_error`
- **Null / zero / empty:** `test_none_hobbies_returns_zeros` (null), `test_missing_description_scores_zero` (null), `test_zero_ratings_return_zeros` (zero), `test_empty_hobbies_returns_zeros` (empty), `test_no_events_raises_value_error` (empty)

#### `zip_code_based`

These tests replace the database with a fake (`fake_db`) and replace the hobby scores with a fixed value of 0.5, so they only test the location, capacity and ranking logic.

| Partition | Example input | Expected result | Test(s) |
|---|---|---|---|
| Event in the user's home zip | Home `11301`, event in `11301` | Event included | `test_home_zip_event_included` |
| Score of a home-zip event | Hobby score 0.5 | Score doubled to 1.0 | `test_home_zip_score_is_doubled` |
| Event in one of the user's desired zips | Desired `["10010"]`, event in `10010` | Score unchanged at 0.5 | `test_desired_zip_score_is_unchanged` |
| Event in a zip the user didn't list | Event in `99999` | Event excluded | `test_other_zip_event_excluded` |
| Same zip listed as home and desired | Home `11301`, desired `["11301"]` | Treated as home, score doubled | `test_home_zip_wins_when_also_desired` |
| Zip stored as a number instead of text | Home `11301` (int), event `"11301"` | Still matches, event included | `test_int_zip_matches_string_zip` |
| Event near full capacity | 9, 10 and 11 RSVPs with capacity 10 | Included at 9; excluded at 10 and 11 | `test_event_below_capacity_included`, `test_event_at_capacity_excluded`, `test_over_capacity_event_excluded` |
| Capacity of 0 | Capacity 0, 0 RSVPs | Event excluded | `test_zero_capacity_event_excluded` |
| No capacity limit | Capacity `None`, 500 RSVPs | Event included | `test_no_capacity_limit_included` |
| Event not found in the database | `get_event` returns `None` | Event excluded | `test_missing_event_excluded` |
| More than 10 matching events | 15 events | Only the top 10 returned | `test_returns_at_most_ten` |
| Exactly 10 matching events | 10 events | All 10 returned | `test_exactly_ten_events_all_returned` |
| No events at all | Empty event table | Empty list | `test_no_events_returns_empty_list` |

- **Edge cases:** `test_event_below_capacity_included`, `test_event_at_capacity_excluded`, `test_over_capacity_event_excluded` (capacity limit), `test_exactly_ten_events_all_returned` (10-result limit), `test_home_zip_wins_when_also_desired` (zip in both lists)
- **Forced errors:** None. This method is designed to skip invalid events rather than raise errors. Also the null tests below show that it handles these without crashing.
- **Null / zero / empty:** `test_no_capacity_limit_included` (null), `test_missing_event_excluded` (null), `test_zero_capacity_event_excluded` (zero), `test_no_events_returns_empty_list` (empty)

## Tests

- Test file: "test_eventRecommendation.py" https://github.com/CSCI-40500-77100-Fall-2026/se-project-group-2/blob/b3a07f0f786cce64f0af1ee40521318d2deeca05/services/event_recommendations/test/test_eventRecommendation.py
- Test setup: "conftest.py" https://github.com/CSCI-40500-77100-Fall-2026/se-project-group-2/blob/7cc41ed46165dfb2af119454f964c199bfb43bd2/services/event_recommendations/test/conftest.py
- "conftest.py" is used to replaces real database with fakes_db before the tests load, so the tests run without the rest of the project or a database.

## Continuous Integration

- Passing run: https://github.com/CSCI-40500-77100-Fall-2026/se-project-group-2/actions/runs/48475648940
- Failing run: https://github.com/CSCI-40500-77100-Fall-2026/se-project-group-2/actions/runs/48475895615

## How to Run the Tests

From the root of the repository:

```bash
python -m venv .venv
..venv\Scripts\Activate.ps1
python -m pip install -r .\services\event_recommendations\test\requirements.txt
python -m pytest -v .\services\event_recommendations\test
```

The tests use fakes in place of the database, so no database setup is needed.
