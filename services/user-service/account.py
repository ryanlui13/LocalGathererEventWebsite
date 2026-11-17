from abc import ABC, abstractmethod 
from unittest.mock import Mock, call
from copy import deepcopy

class Observer(ABC):
    @abstractmethod
    def update(self, event):
        self.state = deepcopy(event.getState())

class Subject(ABC):
    def __init__(self):
        self.observers = []

    def add_observer(self, observer):
        self.observers.append(observer)

    def remove_observer(self, observer):
        for observer in self.observers:
            self.observers.remove(observer)

    #keep all observers updated 
    def notify_observers(self):
        for observer in self.observers:
            observer.update(self) 

    def getState(self):
        return self     

#user
class UserProfile:
    def __init__(self, user_id, name, email, home_zip_code, desired_zip_codes, bio, events_viewed, events_saved, events_attended, events_dismissed, events_rated, hobbies_rated):
        self.user_id = user_id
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

    def lookup_profile(self, user_id, profiles):
        for profile in profiles:
            if profile.user_id == user_id:
                return profile 
        return None 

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

#what each event needs
class EventItem(Subject):
    def __init__(self, host_name, host_email, Id, Title, Date, Time, ZipCode, Address, Description, attendees, waiting_list, current_capacity, max_capacity, open_registration, UserID):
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
        self.attendees = attendees or []
        self.waiting_list = waiting_list or []
        self.current_capacity = current_capacity
        self.max_capacity = max_capacity 

        self.open_registration = open_registration
        self.UserId = UserID 

    def add_attendee(self, attendee):
        self.attendees.append(attendee)
        self.notify_observers()

    #notify observer
    def update_location(self, new_address, new_zip):
        self.Address = new_address
        self.ZipCode = new_zip
        self.notify_observers() 

    def update_time(self, Date, Time):
        self.Date = Date 
        self.Time = Time
        self.notify_observers()

    def getState(self):
        return {
            "Title": self.Title,
            "Date": self.Date,
            "Time": self.Time,
            "ZipCode": self.ZipCode,
            "Address": self.Address,
            "Description": self.Description,
            "Attendees": self.attendees,
            "Capacity": self.current_capacity,
            "Max_capacity": self.max_capacity,
            "Open_registration": self.open_registration,
        }

def create_event():
    return EventItem(host_name= "Ryan", 
        host_email="ryan@email.com",
        Id=1,
        Title="Tech Meetup",
        Date="2026-11-20",
        Time="6:00 PM",
        ZipCode="10001",
        Address="New York",
        Description="A networking event",
        attendees=[],
        waiting_list=[],
        current_capacity=0,
        max_capacity=50,
        open_registration=True,
        UserID=123
    )


#attendee can only see event name, zip code, location, date, description 
class AttendeeDisplay(Observer):
    def __init__(self):
        self.state = {}
        
    def update(self, event):
        #get the updated data
        self.state = deepcopy(event.getState())
        self.display()
    
    def display(self):
        print(self.state["Title"])
        print(self.state["ZipCode"])
        print(self.state["Address"])
        print(self.state["Date"])
        print(self.state["Description"])

    def get_attendee(self, username):
        pass 

    def get_registration_info(self):
        pass 

    #check if this is implemented somewhere else. if not implement
    def find_friends_from_attendee_list(self):
        pass 

#oragnizer sees everything attendee sees but also list of attendees
class OrganizerDisplay(Observer):
    def __init__(self) -> None:
        self.state = {}
    
    def update(self, event):
        self.state = deepcopy(event.getState())
        self.display()
        
    def display(self):
        print(self.state["Title"])
        print(self.state["ZipCode"])
        print(self.state["Address"])
        print(self.state["Date"])
        print(self.state["Description"])
        print(self.state["Attendees"])
        print(self.state["Capacity"])
        print(self.state["Max_capacity"])
        print(self.state["Open_registration"])
   

#implement later if not already implemented
class Registration:
    def __init__(self) -> None:
        pass

#implement later if not already implemented
class EventRegistrationService:
    def __init__(self, attendee_id, event_id, registration_status) -> None:
        self.attendee_id = attendee_id
        self.event_id = event_id
        self.registration_status = registration_status or "rejected"

    #approve people on attendee list. capacity
    def check_capacity(self, event):
        event_capacity = event.current_capcity 
        capacity_limit = event.max_capacity
        if event_capacity <= capacity_limit:
            return True
        else:
            return False  
            
    def approve_waiting_list(self, wait_list, approval_list):
        pass 

def host_event(
    host_name, host_email, event_id, title, date, time,
    zip_code, address, description, max_capacity, user_id,
    attendees=None, waiting_list=None,
    current_capacity=0, open_registration=True
):#create the event
    new_event = EventItem(host_name, host_email, event_id, title, date, time, zip_code, address, description, attendees, waiting_list, current_capacity, max_capacity, open_registration, user_id)

    return new_event


#personal profile test
username = "Ryan"
user_id = 1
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
User = UserProfile(user_id, username, user_email, home_zip, desired_zip_code_list, user_bio, events_view_list, event_save_list, event_attend_list, event_dismissed_list, event_rated_dict, hobby_rated_list)

#event test -> subject class 
host_name = "Ryan"
host_email = "ryan@gmail.com"
id = 1
event_title = "baseketball meetup"
event_date = "11/20/2026"
event_time = "2:00PM"
event_zip_code = "10010"
event_Address = "100 Central Park"
event_description = "Friendly basketball tournament"
event_attendees_list = []
event_waiting_list = []
event_current_capacity = 10
event_max_capacity = 100
open_registration = True 
user_id = 1

event = EventItem(
    host_name, host_email, id, event_title,
    event_date, event_time, event_zip_code,
    event_Address, event_description,
    event_attendees_list, event_waiting_list,
    event_current_capacity, event_max_capacity,
    open_registration, user_id
)
#alice and bob see 
person1_display = AttendeeDisplay()
person2_display = AttendeeDisplay()

#host
host_display = OrganizerDisplay()

#add observers
event.add_observer(person1_display)
event.add_observer(person2_display)
event.add_attendee(host_display)

#notify observers to change display 
event.notify_observers()

#display observer class 
#attendee

person = "Bob"
person2 = "alice"
event.add_attendee(person)

event.add_attendee(person2)

def main():
    event = create_event()

    attendee_display = AttendeeDisplay()
    host_display = OrganizerDisplay()

    event.add_observer(attendee_display)
    event.add_observer(host_display)

    print("\n--- Adding an attendee ---")
    event.add_attendee("Bob")
    attendee_display.display()
    host_display.display()

    print("\n--- Updating event location ---")
    event.update_location(
        "Central Park W, New York, NY 10019",
        "10019"
    )

    print("\n--- Updating event time ---")
    event.update_time("2026-11-21", "7:00 PM")

if __name__ == "__main__":
    main()
