from account import UserProfile, EventItem

import heapq 
import pandas as pd 

#inherit from event class 
class RecommendationEngine(EventItem):
    def __init__(self, user_profile, events_df, event):
        self.user_profile = user_profile 
        self.events_df = events_df  
        self.event = event

    #zip code based
    def zip_code_based(self):
        home_zip_list = self.user_profile.home_zip_code 
        desired_zip_list = self.user_profile.desired_zip_codes
        rated_hobby_dict = self.user_profile.hobbies_rated
        
        #score for hobby is the ranking score (value) in key-value pair
        event_zip_heap = []

        #loop through events
        for i in range(len(self.events_df)):
            event_hobbies = self.events_df.iloc[i]['category'].split(",")
            event_name = self.events_df.iloc[i]['Name']
            zip_code = self.events_df.iloc[i]['zip_code']
            location = self.events_df.iloc[i]['address']
            capacity_limit = self.sevents_df.iloc[i]['capacity']
            capacity = self.current_capacity

            if capacity > capacity_limit:
                print("Event is full")
            else:
                if zip_code in home_zip_list:
                    multiplier = 2 
                elif zip_code in desired_zip_list:
                    multiplier = 1 
                else:
                    continue 

                score = 0
                #find hobbies for event 
                for hobby in rated_hobby_dict:
                    if hobby.lower() in str(event_hobbies).lower():
                        score += (rated_hobby_dict[hobby] * multiplier)

                #push to heap 
                heapq.heappush(event_zip_heap, (-1 * score, event_name, zip_code, location))

        zip_code_events = []
        k = 0
        #get top 10 events 
        while k <  10 and event_zip_heap:
            current_event = heapq.heappop(event_zip_heap)
            zip_code_events.append(current_event)
            k += 1
        
        #return top 10 events: event name, organization, hobbies, zip code and location
        return zip_code_events

    #hobby based (use ranking from user profile
    def hobby_based(self):
        rated_hobby_dict = self.user_profile.hobbies_rated

        #loop through event df
        hobbies_heap = []
        for i in range(len(self.events_df)):
            event_hobbies = self.events_df.iloc[i]['category'].split(",")
            event_name = self.events_df.iloc[i]['Name']
            zip_code = self.events_df.iloc[i]['zip_code']
            location = self.events_df.iloc[i]['address']

            score = 0
            for hobby in event_hobbies:
                if hobby.lower() in str(event_hobbies).lower():
                    score += rated_hobby_dict[hobby]

            heapq.heappush(hobbies_heap, (-score, event_name, zip_code, location))

        hobbies_events = []
        k = 0
        #get top 10 events 
        while k <  10 and hobbies_heap:
                current_event = heapq.heappop(hobbies_heap)
                hobbies_events.append(current_event)
                k += 1
            
        #return top 10 events: event name, organization, hobbies, zip code and location
        return hobbies_events


#test
username = "Ryan"
user_email = "ryan@gmail.com"
home_zip = 11301
desired_zip_code_list = [11229, 11230, 10010, 11368, 11367, 10301]
bio = "I am interested in Film."
view_list = []
save_list = []
attended_list = []
dismissed_list = []
events_rated_list = []
hobbies_rated_dict = {"Film": 10, "Sports": 9, "Theater": 10, "Hiking": 7, "Nature": 8}
events_df = "insert dataset here"

user = UserProfile(username, user_email, home_zip, desired_zip_code_list, bio, view_list, save_list, attended_list, dismissed_list, events_rated_list, hobbies_rated_dict)
recommendations = RecommendationEngine(user, events_df)

user_zip_results = recommendations.zip_code_based()
user_hobbies_results = recommendations.hobby_based()