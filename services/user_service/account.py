from abc import ABC, abstractmethod 
from unittest.mock import Mock, call
from copy import deepcopy
from data.event_database import (get_event, 
    get_user, 
    add_rsvp, 
    update_rsvp_status, 
    get_approved_rsvp_count, 
    get_rsvp_status, 
    delete_rsvp, 
    add_friend_request, 
    remove_friend_request, 
    approve_friend_requests, 
    reject_friend_request, 
    remove_friend_from_table, 
    add_friend_to_table, 
    get_friend_names,
    get_friend_ids,
    create_tables
)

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
    def __init__(self, user_id, name, email, home_zip_code, desired_zip_codes, bio, events_viewed, events_saved, events_attended, events_dismissed, events_rated, hobbies_rated, friends= None):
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
        self.friends = get_friend_names(user_id)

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

    def send_friend_request(self, friend_id):
        return add_friend_request(self.user_id, friend_id) 
    
    def accept_friend_request(self, friend_id):
        approval = approve_friend_requests(friend_id, self.user_id)

        if approval == "friend_request_approved":
            self.friends = get_friend_names(self.user_id)
        
        return approval 

    def reject_request(self, friend_id):
        return reject_friend_request(self.user_id, friend_id)

    def remove_request(self, friend_id):
        return remove_friend_request(self.user_id, friend_id)

    def add_friend(self, friend_id):
        result = add_friend_to_table(self.user_id, friend_id)

        if result == "friend_added":
            self.friends = get_friend_names(self.user_id)

        return result

    def remove_friend(self, friend_id):
        result = remove_friend_from_table(self.user_id, friend_id)

        if result == "friend_removed":
            self.friends = get_friend_names(self.user_id)

        return result

    def get_friends(self):
        return self.friends
    
    def add_zip_code(self, zip_codes, zip_code_list):
        nyc_zips = ["10001", "10002", "10003", "10004", "10005", "10006", "10007", "10009", "10010", "10011", "10012", "10013", "10014", "10016", "10017", "10018", "10019", "10021", "10022", "10023", "10024", "10025", "10026", "10027", "10028", "10029", "10030", "10031", "10032", "10033", "10034", "10035", "10036", "10037", "10038", "10039", "10040", "10044", "10065", "10069", "10075", "10128", "10280", "10282",
            "11201", "11203", "11204", "11205", "11206", "11207", "11208", "11209", "11210", "11211", "11212", "11213", "11214", "11215", "11216", "11217", "11218", "11219", "11220", "11221", "11222", "11223", "11224", "11225", "11226", "11228", "11229", "11230", "11231", "11232", "11233", "11234", "11235", "11236", "11237", "11238", "11239", "11249", "11004", "11005", "11101", "11102", "11103",
            "11104", "11105", "11106", "11109", "11354","11355", "11356", "11357", "11358", "11359", "11360", "11361", "11362", "11363", "11364", "11365", "11366", "11367", "11368", "11369", "11370", "11372", "11373", "11374", "11375", "11377", "11378", "11379", "11385", "11411", "11412", "11413", "11414", "11415", "11416", "11417", "11418", "11419", "11420", "11421", "11422", "11423", "11426", "11427", "11428", "11429", "11432", "11433", "11434", "11435", "11436", "11691", "11692", "11693", "11694", "11697",
            "10451", "10452", "10453", "10454", "10455", "10456", "10457", "10458", "10459", "10460", "10461", "10462", "10463", "10464", "10465", "10466", "10467", "10468", "10469", "10470", "10471", "10472", "10473", "10474", "10475",
            "10301", "10302", "10303", "10304", "10305", "10306", "10307", "10308", "10309", "10310", "10312", "10314"
        ]

        if len(zip_code_list) > 5:
            print("Enter up to 5 zip codes")
        else:        
            for zip_code in zip_codes:
                #check if zip code is valid 
                if zip_code in nyc_zips:
                    print("Valid Zip Code")
                    if zip_code_list == "home":
                        self.home_zip_code.append(zip_code)
                    elif zip_code_list == "desired":
                        self.desired_zip_codes.append(zip_code)
                    else:
                        print("enter home or desired!")
                else:
                    raise ValueError("Please enter a valid NYC ZIP code.")

#what each event needs
class EventItem(Subject):
    def __init__(self, host_name, host_email, Id, Title, Date, Time, ZipCode, Address, Description, attendees, waiting_list, current_capacity, max_capacity, open_registration, host_ID):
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
        self.host_Id = host_ID 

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
            "Id": self.Id,
            "HostId": self.host_Id,
            "HostName": self.host,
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
        host_ID=123
    )


#attendee can only see event name, zip code, location, date, description 
class AttendeeDisplay(Observer):
    def __init__(self, user_profile):
        self.user_profile = user_profile
        self.state = {}
        
    def update(self, event):
        #get the updated data
        self.state = deepcopy(event.getState())
        self.display(event)

    def view_friends(self, event):
        #get attendee's friend id
        attendee_list = event.attendees 
        friends = get_friend_ids(self.user_profile.user_id)

        print("Attendees:", attendee_list)
        print("Friends:", friends)
        print("Friends type:", type(friends))
        
        view = []
        for attendee in attendee_list:
            if attendee in friends:
                friend = get_user(attendee)
                if friend:
                    view.append(friend["name"])

        return view 
    
    def display(self, event):
        print(self.state["Title"])
        print(self.state["ZipCode"])
        print(self.state["Address"])
        print(self.state["Date"])
        print(self.state["Description"])
        print("Friends attending:", self.view_friends(event))      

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
   

class EventRegistration:
    def __init__(self, registration_id, event_id, user_id, user_name) -> None:
        self.registration_id = None 
        self.event_id = event_id
        self.user_id = user_id
        self.user_name = None
        self.status = "pending"

    def get_user(self):
        return self.user_id
    
    def cancel_rsvp(self, event_id, user_id):
        current_event = get_event(event_id)

        if current_event is None:
            return "event_not_found"

        current_status = get_rsvp_status(event_id, user_id)
        if current_status is None:
            return "rsvp_not_found"

        if current_status == "rejected":
            return "cannot_cancel"
        
        return delete_rsvp(event_id, user_id)

    def submit_rsvp(self):
        #verify the event + user exist
        current_event = get_event(self.event_id)
        if current_event is None:
            return "event_not_found"

        current_user = get_user(self.user_id)
        if current_user is None:
            return "user_not_found"

        #is regsitration open?
        if not current_event["open_registration"]:
            return "registration_closed"
        
        self.registration_id = add_rsvp(self.event_id, self.user_id)
        if self.registration_id == "duplicate_rsvp":
            return "duplicate_rsvp"

        #update current registration status
        return self.status

class EventRegistrationService:
    def __init__(self, host_id, attendee_id, event_id, registration_status) -> None:
        self.host_id = host_id
        self.attendee_id = attendee_id
        self.event_id = event_id
        self.registration_status = registration_status or "pending"

    #approve people on attendee list. capacity
    def check_capacity(self, event):
        event_capacity = event.current_capacity 
        capacity_limit = event.max_capacity
        if event_capacity < capacity_limit:
            return True
        else:
            return False  

    def approve_waiting_list(self, event_id, organizer_id, user_id, decision):
        current_event = get_event(event_id)

        if current_event is None:
            return "event_not_found"

        if current_event["organizer_id"] != organizer_id:
            return "forbidden"

        #check status
        if decision not in ("approved", "rejected"):
            return "invalid_status"

        user_rsvp_status = get_rsvp_status(event_id, user_id)
        if user_rsvp_status is None:  
            return "rsvp_not_found"

        if user_rsvp_status != "pending":
            return "already_processed"

        #check capacity if approved
        if decision == "approved":
            approved_count = get_approved_rsvp_count(event_id)
            if approved_count >= current_event["max_capacity"]:
                return "event_full"

        return update_rsvp_status(event_id, user_id, decision)

def host_event(
    host_name, host_email, event_id, title, date, time,
    zip_code, address, description, max_capacity, user_id,
    attendees=None, waiting_list=None,
    current_capacity=0, open_registration=True
):#create the event
    new_event = EventItem(host_name, host_email, event_id, title, date, time, zip_code, address, description, attendees, waiting_list, current_capacity, max_capacity, open_registration, user_id)

    return new_event

def main():
    create_tables()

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

    ryan = UserProfile(
        4, "Ryan", "ryan45@gmail.com", 11301,
        [11229, 11230, 10010], "karaoke and film",
        [], [], [], [], {}, 
        {"Film": 10, "Sports": 9, "Theater": 10},
        ["Bob", "Alice"]
    )

    # Bob's profile
    bob = UserProfile(
        2, "Bob", "bob@gmail.com", 11229,
        [11229, 10010], "Basketball and hiking",
        [], [], [], [], {},
        {"Sports": 10, "Hiking": 8},
        ["Ryan", "Alice"]
    )

    # Alice's profile
    alice = UserProfile(
        3, "Alice", "alice@gmail.com", 10010,
        [10010, 11368], "Film and theater",
        [], [], [], [], {},
        {"Film": 9, "Theater": 10},
        ["Ryan", "Bob"]
    )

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
    user_id = User.user_id

    event = EventItem(
        host_name, host_email, id, event_title,
        event_date, event_time, event_zip_code,
        event_Address, event_description,
        event_attendees_list, event_waiting_list,
        event_current_capacity, event_max_capacity,
        open_registration, user_id
    )
    #alice and bob see 
    ryan_display = AttendeeDisplay(ryan)
    bob_display = AttendeeDisplay(bob)
    alice_display = AttendeeDisplay(alice)

    #host
    host_display = OrganizerDisplay()

    #add observers
    event.add_observer(ryan_display)
    event.add_observer(bob_display)
    event.add_observer(alice_display)

    #notify observers to change display 
    event.notify_observers()

    #display observer class 
    #attendee

    person = "Bob"
    person2 = "alice"
    event.add_attendee(bob.user_id)
    event.add_attendee(alice.user_id)
    event.add_observer(host_display)

    event = create_event()
    print("event is: ", event)
    print("Ryan sends bob a request:")
    print(ryan.send_friend_request(bob.user_id))
    print(bob.accept_friend_request(ryan.user_id))
    print("Bob's friends are: ", bob.get_friends())
    print("Ryan's friends are: ", ryan.get_friends())
    
    attendee_display = AttendeeDisplay(ryan)
    host_display = OrganizerDisplay()

    event.add_observer(attendee_display)
    event.add_observer(host_display)

    print("\n--- Adding an attendee ---")
    event.add_attendee(bob.user_id)
    event.add_attendee(alice.user_id)

    host_display.display()

    print("Ryan's friends:", get_friend_ids(4))
    print("Bob's friends:", get_friend_ids(2))
    print("Alice's friends:", get_friend_ids(3))

    print("\n--- Updating event location ---")
    event.update_location(
        "Central Park W, New York, NY 10019",
        "10019"
    )

    print("\n--- Updating event time ---")
    event.update_time("2026-11-21", "7:00 PM")

if __name__ == "__main__":
    main()
