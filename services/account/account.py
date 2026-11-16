from abc import ABC, abstractmethod 

class Observer(ABC):
    @abstractmethod
    def update(self, event):
        pass 

class Subject(ABC):
    def __init__(self):
        self.observers = []

    def add_observer(self, observer):
        self.observers.append(observer)

    def remove_observer(self, observer):
        self.observers.remove(observer)

    #keep all observers updated 
    def notify_observer(self):
        for observer in self.observers:
            observer.update(self)    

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
        sorted_hobbies = sorted(hobbies_rated.items(), key = lambda item: item[1], reverse=True)
        hobbies_rated = sorted_hobbies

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

class EventItem(Subject):
    def __init__(self, host_name, host_email, Id, Title, Date, Time, ZipCode, Address, Description, waiting_list, capacity, open_registration, UserID) -> None:
        super().__init__()

        self.Id = Id 
        self.host = host_name 
        self.host_email = host_email 
        self.Title = Title
        self.Date = Date 
        self.Time = Time   
        self.ZipCode = ZipCode
        self.Address = Address
        self.Description = Description  #disciple col in nyc permitted events data (hobbies for event go here)
        self.waiting_list = waiting_list or []
        self.capacity = capacity
        self.open_registration = open_registration
        self.UserId = UserID 

    def add_attendee(self, attendee):
        self.Attendees.append(attendee)
        self.notify_observers()


#attendee can only see event name, zip code, location, date, description 
class AttendeeDisplay(Observer):
    def update(self, event, registration_status):
        event_name = event.Title 
        event_zip_code = event.ZipCode 
        event_location = event.Address 
        event_date = event.Date 
        description = event.Description 

        #event approval? 
        self.registration_status = registration_status

        print(event.Title)
        print(event.ZipCode)
        print(event.Address)
        print(event.Date)
        print(event.Description)


#oragnizer sees everything attendee sees but also list of attendees
class OrganizerDisplay(Observer):
    def update(self, event, wait_list, approval_list):
        event_name = event.Title 
        event_zip_code = event.ZipCode 
        event_location = event.Address 
        event_date = event.Date 
        description = event.Description 
        attendees = event.Attendees

        self.wait_list = wait_list or []
        self.approval_list = approval_list or []

        print(event.Title)
        print(event.ZipCode)
        print(event.Address)
        print(event.Date)
        print(event.Description)
        print(event.Attendees)

    #approve people on attendee list

    

def host_event(host_name, host_email, event_id, title, date, time, zip_code, address, description, user_id):
    #create the event
    new_event = EventItem(host_name, host_email, event_id, title, date, time, zip_code, address, description, user_id)
    return new_event

attendee_display = AttendeeDisplay()
organizer_display = OrganizerDisplay()

username = "Ryan"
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


User = UserProfile(username, user_email, home_zip, desired_zip_code_list, user_bio, events_view_list, event_save_list, event_attend_list, event_dismissed_list, event_rated_dict, hobby_rated_list)
event = host_event(username, user_email, 1, "baseketball meetup", "11/20/2026", "2:00PM", "10010", "86 Central Park", "Friendly basketball tournament", 2)
event.add_observer(attendee_display)
event.add_observer(organizer_display)
