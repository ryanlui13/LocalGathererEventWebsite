#user
class UserProfile:
    def __init__(self,  name, email, home_zip_code, desired_zip_codes, bio, events_viewed, events_saved, events_attended, events_dismissed, events_rated, hobbies_rated):
        self.name = name 
        self.email = email 
        self.home_zip_code = home_zip_code 
        self.desired_zip_codes = desired_zip_codes 
        self.bio = bio 

        self.events_viewed = events_viewed or []
        self.events_saved = events_saved or []
        self.events_attended = events_attended or []
        self.events_dismissed = events_dismissed or []
        self.events_rated = events_rated or {}

        self.hobbies_rated = hobbies_rated or {}

    def edit_bio(self):
        pass 

    def rank_hobby(self):
        pass 

    def add_zip_code(self):
        pass 

    def host_event(self):
        pass 
