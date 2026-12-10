from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import heapq 
import pandas as pd 

from services.user_service.account import UserProfile, EventItem
from data.event_database import get_event, get_approved_rsvp_count, get_all_events

#inherit from event class 
class RecommendationEngine():
    def __init__(self, user_profile, events_df):
        self.user_profile = user_profile 
        self.events_df = events_df  

        # TF-IDF settings
        self.vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2)
        )

        self.event_vectors = None 

    #take in text input from df
    def prepare_tfidf(self):
        required_columns = ["event_type", "description"]

        for column in required_columns:
            if column not in self.events_df.columns:
                raise ValueError(f"Dataset must have a {column} column")

        event_text = (
            self.events_df["event_type"].fillna("").astype(str)
            + " "
            + self.events_df["description"].fillna("").astype(str)
        )

        self.event_vectors = self.vectorizer.fit_transform(event_text)

        return self.event_vectors

    #cimpare hobby w description
    def hobby_similarity(self, hobby):

        if self.event_vectors is None:
            self.prepare_tfidf()

        # Convert the hobby into a vector using the event vocabulary
        hobby_vector = self.vectorizer.transform([hobby])

        # Compare hobby vector against every event vector
        similarity_scores = cosine_similarity(
            hobby_vector,
            self.event_vectors
        ).flatten()

        return similarity_scores

    #hobby similairity for each event
    def calculate_hobby_scores(self):
        rated_hobbies = self.user_profile.hobbies_rated
        if not rated_hobbies:
            return [0.0] * len(self.events_df)

        if self.event_vectors is None:
            self.prepare_tfidf()

        #store total weighted similarity for each event
        event_scores = [0.0] * len(self.events_df)

        total_hobby_weight = sum(max(0, rating) for rating in rated_hobbies.values())
        if total_hobby_weight == 0:
            return event_scores

        #compare hobby against every event
        for hobby, rating in rated_hobbies.items():
            if rating <= 0:
                continue 
            
            similarities = self.hobby_similarity(hobby)
            for i, similarity in enumerate(similarities):
                event_scores[i] += similarity * rating 

        #normalize scores 
        event_scores = [
            score / total_hobby_weight
            for score in event_scores
        ]

        return event_scores 

    # zip code based
    
    # ZIP code based
    def zip_code_based(self):
        #print("User hobbies:", self.user_profile.hobbies_rated)
        #print("TF-IDF vocabulary:", self.vectorizer.get_feature_names_out()[:30])

        #event_text = (
        #    self.events_df["event_type"].fillna("").astype(str)
        #    + " "
        #    + self.events_df["description"].fillna("").astype(str)
        #)

        #print("Sample event text:", event_text.iloc[0])

        event_scores = self.calculate_hobby_scores()
        event_zip_heap = []

        # Convert ZIP codes before looping through events
        home_zip = str(self.user_profile.home_zip_code)
        desired_zips = [str(zip_code) for zip_code in self.user_profile.desired_zip_codes]

        # Loop through events
        for i in range(len(self.events_df)):
            event_id = self.events_df.iloc[i]["event_id"]
            event = get_event(event_id)

            print("Event ID:", event_id)
            print("Database event:", event)

            if event is None:
                continue

            capacity_limit = event["max_capacity"]
            current_capacity = get_approved_rsvp_count(event_id)

            if capacity_limit is not None and current_capacity >= capacity_limit:
                continue

            event_name = self.events_df.iloc[i]["event_name"]
            zip_value = self.events_df.iloc[i]["zip_code"]
            location = self.events_df.iloc[i]["event_location"]

            # Skip events without a ZIP code
            if pd.isna(zip_value):
                continue

            zip_code = str(zip_value)

            if zip_code == home_zip:
                multiplier = 2
            elif zip_code in desired_zips:
                multiplier = 1
            else:
                continue

            score = event_scores[i] * multiplier

            heapq.heappush(
                event_zip_heap,
                (-score, event_name, zip_code, location)
            )

        # Get the top 10 events AFTER evaluating all events
        zip_code_events = []

        for _ in range(10):
            if not event_zip_heap:
                break

            zip_code_events.append(heapq.heappop(event_zip_heap))

        return zip_code_events

    #hobby based (use ranking from user profile
    def hobby_based(self):
        # Calculate hobby similarity scores for every event
        event_scores = self.calculate_hobby_scores()

        # Store eligible events in a heap
        hobbies_heap = []

        # Loop through events
        for i in range(len(self.events_df)):
            event_id = self.events_df.iloc[i]["event_id"]
            event = get_event(event_id)

            print("Event ID:", event_id)
            print("Database event:", event)

            if event is None:
                continue

            # Check event capacity
            capacity_limit = event["max_capacity"]
            current_capacity = get_approved_rsvp_count(event_id)

            if capacity_limit is not None and current_capacity >= capacity_limit:
                continue

            # Retrieve event information
            event_name = self.events_df.iloc[i]["event_name"]
            zip_code = self.events_df.iloc[i]["zip_code"]
            location = self.events_df.iloc[i]["event_location"]

            # Get hobby similarity score
            score = event_scores[i]

            heapq.heappush(
                hobbies_heap,
                (-score, event_name, zip_code, location)
            )

        # Get the top 10 events
        hobbies_events = []

        for _ in range(10):
            if not hobbies_heap:
                break

            hobbies_events.append(heapq.heappop(hobbies_heap))

        return hobbies_events

#test
username = "Ryan"
user_email = "ryan@gmail.com"
home_zip = "11301"
desired_zip_code_list = ["11229", "11230", "10010", "11368", "11367", "10301"]
bio = "I am interested in Film."
view_list = []
save_list = []
attended_list = []
dismissed_list = []
events_rated_list = []
hobbies_rated_dict = {"Film": 10, "Sports": 9, "Theater": 10, "Hiking": 7, "Nature": 8}
events_df = "insert dataset here"

test_user_id = 6
user = UserProfile(test_user_id, username, user_email, home_zip, desired_zip_code_list, bio, view_list, save_list, attended_list, dismissed_list, events_rated_list, hobbies_rated_dict)

test_events = pd.DataFrame({
    "event_id": [101, 102, 103, 104, 105, 106],
    "event_name": [
        "Independent Film Screening",
        "Basketball Tournament",
        "Community Theater Workshop",
        "Park Cleanup",
        "Outdoor Hiking Adventure",
        "Live Theater Performance"
    ],
    "category": [
        "Film, Arts",
        "Sports",
        "Theater, Arts",
        "Nature, Hiking",
        "Hiking, Nature",
        "Theater, Arts"
    ],
    "description": [
        "Watch independent films and discuss cinematography with local filmmakers.",
        "Join local basketball teams for a community sports tournament.",
        "Participate in acting exercises and theater performances with local artists.",
        "Help volunteers clean trails and maintain a local park.",
        "Explore scenic hiking trails, discover local wildlife, and enjoy an outdoor nature adventure with other hikers.",
        "Watch a live theatrical production featuring dramatic acting, stage performances, and local theater artists."
    ],
    "zip_code": ["11301", "10010", "10010", "11301", "11230", "10301"],
    "event_location": [
        "Example Film Venue",
        "Example Basketball Center",
        "Example Theater",
        "Example Park",
        "Example Nature Trail",
        "Example Performing Arts Center"
    ],
})

#testing
#engine = RecommendationEngine(user, test_events)
#hobby_recommendations = engine.hobby_based()
#zip_recommendations = engine.zip_code_based()







#print("TF-IDF scores:", recommendations.calculate_hobby_scores())
#print("Home ZIP:", user.home_zip_code, type(user.home_zip_code))
#print("Desired ZIPs:", user.desired_zip_codes)
#print("DataFrame ZIPs:", test_events["zip_code"].tolist())
#print("DataFrame ZIP type:", test_events["zip_code"].dtype)

#user_zip_results = recommendations.zip_code_based()
#user_hobbies_results = recommendations.hobby_based()

#print("\nHobby recommendations:")
#for result in user_hobbies_results:
#    print(result)

#print("\nZIP recommendations:")
#for result in user_zip_results:
#    print(result)