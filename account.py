#user
class UserProfile:
    def __init__(self,  name, email, home_zip_code, desired_zip_codes, bio, events_viewed, events_saved, events_attended, events_dismissed, events_rated, hobbies_rated):
        self.name = name 
        self.email = email 
        self.bio = bio 

        self.home_zip_code = home_zip_code 
        self.desired_zip_codes = desired_zip_codes 

        self.events_viewed = events_viewed or []
        self.events_saved = events_saved or []
        self.events_attended = events_attended or []
        self.events_dismissed = events_dismissed or []
        self.events_rated = events_rated or {}

        self.hobbies_rated = hobbies_rated or {}

    def edit_profile(self, name, email, bio):
        self.name = name 
        self.email = email 
        self.bio = bio 

    def rank_hobby(self, hobby, ranking):
        self.hobbies_rated.update({hobby: ranking})

    def display_hobbies(self, hobbies_rated):
        pass 

    def add_event(self, event, event_list):
        if event_list == "view":
            self.events_viewed.append(event)
        elif event_list == "save":
            self.events_saved.append(event)
        elif event_list == "attend":
            self.events_attended.append(event)
        elif event_list == "dismiss":
            self.events_dismissed.append(event)
    
    def add_zip_code(self, zip_codes, zip_code_list):
        if zip_code_list == "home":
            self.home_zip_code.append(zip_codes)
        elif zip_code_list == "desired":
            self.desired_zip_codes.append(zip_codes)
        else:
            print("enter home or desired!")

class EventItem:
    def __init__(self, Id, Title, Date, Time, ZipCode, Description, UserID) -> None:
        self.Id = Id 
        self.Title = Title
        self.Date = Date 
        self.Time = Time   
        self.ZipCode = ZipCode
        self.Description = Description  #disciple col in nyc permitted events data (hobbies for event go here)
        self.UserId = UserID 
   
