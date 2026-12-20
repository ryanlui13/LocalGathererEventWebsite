import os
import sys
import types

# Let the tests find eventRecommendation.py in the folder above
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


# ---- Fake services.user_service.account ----
class UserProfile:
    """Stand-in so the test block in eventRecommendation.py can still build one."""
    def __init__(self, *args, **kwargs):
        pass


class EventItem:
    """Stand-in parent class for RecommendationEngine."""
    pass


account = types.ModuleType("services.user_service.account")
account.UserProfile = UserProfile
account.EventItem = EventItem

# "services" must stay a real package (it has an __init__.py chain that pytest imports),
# so point the stand-in at the real folder. Only user_service.account is faked below.
services_pkg = types.ModuleType("services")
services_pkg.__path__ = [os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))]
sys.modules["services"] = services_pkg
sys.modules["services.user_service"] = types.ModuleType("services.user_service")
sys.modules["services.user_service.account"] = account


# ---- Fake data.event_database (replaced per test by the fake_db fixture) ----
database = types.ModuleType("data.event_database")
database.get_event = lambda event_id: None
database.get_approved_rsvp_count = lambda event_id: 0
database.get_all_events = lambda: []

sys.modules["data"] = types.ModuleType("data")
sys.modules["data.event_database"] = database
