import asyncio
import os

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from data.event_database import get_event, get_user, add_rsvp, get_rsvp_status, get_all_events
import pandas as pd
from services.user_service.account import EventRegistration, EventRegistrationService, UserProfile
from services.event_recommendations.eventRecommendation import RecommendationEngine

app = FastAPI()

# Address of the C# user service. Override with the USER_SERVICE_URL env var
# (for example the public AWS address) without editing the code.
USER_SERVICE_URL = os.getenv("USER_SERVICE_URL", "http://localhost:5109")
COMMUNITY_SERVICE_URL = os.getenv("COMMUNITY_SERVICE_URL", "http://localhost:5067") 

# Resilience settings for calls to the microservice.
TIMEOUT_SECONDS = 5.0
MAX_ATTEMPTS = 3
RETRY_DELAY_SECONDS = 0.5

# Allow the browser frontend (served from another origin) to call this gateway.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# New added headers indicate who is asking(userID), the params is saying how they want the reasult.
async def call_service(base_url: str, method: str, path: str, json=None, headers=None, params=None): 
    """Call the user service with a timeout and retries.

    Connection failures are retried for every method because the request never
    reached the service. A read timeout is only retried for GET, so a slow
    POST is never sent twice (for example creating an account twice).
    """
    url = f"{base_url}{path}"
    last_error = None

    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS) as client:
                return await client.request(method, url, json=json, headers=headers, params=params)
        except (httpx.ConnectError, httpx.ConnectTimeout) as error:
            last_error = error
        except httpx.TimeoutException as error:
            last_error = error
            if method != "GET":
                break
        except httpx.TransportError as error:
            last_error = error
            break

        if attempt < MAX_ATTEMPTS:
            await asyncio.sleep(RETRY_DELAY_SECONDS * attempt)

    raise HTTPException(
        status_code=503,
        detail=f"User service unavailable: {type(last_error).__name__}",
    )


def check(response: httpx.Response, detail=None):
    """Turn a failed service response into an HTTP error for the frontend."""
    if not response.is_success:
        raise HTTPException(
            status_code=response.status_code,
            detail=detail or response.text,
        )


#User_password authentication gateway
@app.post("/api/signup")
async def register_user(payload: dict):
    response = await call_service(USER_SERVICE_URL, "POST", "/signup", json=payload)
    check(response)
    return response.json()


@app.post("/api/login")
async def create_login(payload: dict):
    response = await call_service(USER_SERVICE_URL, "POST", "/login", json=payload)
    check(response, detail="Login failed")
    return response.json()


@app.get("/api/profiles/{user_id}")
async def get_user_profile(user_id: int):
    response = await call_service(USER_SERVICE_URL, "GET", f"/profiles/{user_id}")
    check(response)
    return response.json()

@app.post("/api/change-password")
async def change_password(payload: dict):
    response = await call_service(USER_SERVICE_URL, "POST", "/change-password", json=payload)
    check(response)
    return {"message": "Password was changed!"}


@app.put("/api/profiles/{user_id}")
async def update_profile_display(user_id: int, payload: dict):
    response = await call_service(USER_SERVICE_URL, "PUT", f"/profiles/{user_id}", json=payload)
    check(response)
    if response.content:
        return response.json()
    return {"message": "Profile updated!"}

# Re-authentication: the service checks the password before creating the event.
@app.post("/api/events/{user_id}")
async def post_event(user_id: int, payload: dict):
    response = await call_service(USER_SERVICE_URL, "POST", f"/events/{user_id}", json=payload)
    check(response)
    return response.json()


@app.get("/api/events/{event_id}")
async def get_event_route(event_id: int):
    #find event using event id. (get it from sqlite databse )
    current_event = get_event(event_id)

    if current_event is None:
        raise HTTPException(status_code= 404, detail = "Event not found")

    return current_event

# --events---

#attendee submits rsvp
@app.post("/api/events/{event_id}/rsvp")
async def submit_attendee_rsvp(event_id: int, user_id: int):
    event_service = EventRegistration(registration_id = None, event_id = event_id, user_id = user_id, user_name = None)
    attendee_status = event_service.submit_rsvp()

    return {
        "registration_id": event_service.registration_id,
        "event_id": event_service.event_id,
        "user_id": event_service.user_id,
        "user_name": event_service.user_name,
        "status": attendee_status
    }

#attendee cancels rsvp
@app.delete("/api/events/{event_id}/rsvp")
async def cancel_attendee_rsvp(event_id: int, user_id: int):
    event_service = EventRegistration(registration_id = None, event_id = event_id, user_id = user_id, user_name = None)
    attendee_status = event_service.cancel_rsvp(event_service.event_id, event_service.user_id)

    return {"attendee rsvp canceled": attendee_status}

#host approves each attendee

@app.patch("/api/events/{event_id}/rsvps/{user_id}")
async def host_approves_attendee_rsvp(event_id: int, user_id: int, host_id: int, decision: str):
    registration_status = get_rsvp_status(event_id, user_id)
    #approve waiting list
    registration_service = EventRegistrationService(host_id, user_id, event_id, registration_status)
    host_set_attendee_status = registration_service.approve_waiting_list(event_id, host_id, user_id, decision)

    return {"status": host_set_attendee_status}

# -- friends ---- 
#get friends 
@app.get("/api/users/{user_id}/friends")
async def get_user_friends(user_id: int):
    user_profile = UserProfile(user_id)
    user_friends = user_profile.get_friends()
    
    return {"friends": user_friends} 

#remove friend 
@app.delete("/api/users/{user_id}/friends/{friend_id}")
async def remove_user_friend(user_id: int, friend_id: int):
    user_profile = UserProfile(user_id)
    removed_friend = user_profile.remove_friend(friend_id)

    return {"status": removed_friend}

#send request
@app.post("/api/users/{sender_id}/friend-requests/{receiver_id}")
async def send_user_friend_request(sender_id: int, receiver_id: int):
    user_profile = UserProfile(sender_id)
    sent_request = user_profile.send_friend_request(receiver_id)

    return {"status": sent_request}

#withdraw request
@app.delete("/api/users/{receiver_id}/friend-requests/{sender_id}")
async def withdraw_user_friend_request(sender_id: int, receiver_id: int):
    user_profile = UserProfile(sender_id)
    withdrawed_request = user_profile.remove_request(receiver_id)

    return {"status": withdrawed_request}

#accept request
@app.patch("/api/users/{receiver_id}/friend-requests/{sender_id}/accept")
async def accept_user_friend_request(sender_id: int, receiver_id: int):
    user_profile = UserProfile(receiver_id)
    accepted_request = user_profile.accept_friend_request(sender_id)

    return {"status": accepted_request}

# Reject friend request
@app.patch("/api/users/{receiver_id}/friend-requests/{sender_id}/reject")
async def reject_user_friend_request(sender_id: int, receiver_id: int):
    user_profile = UserProfile(receiver_id)
    rejected_request = user_profile.reject_request(sender_id)

    return {"status": rejected_request}

# ---------- Community service ----------
# Known limitation: the user ID comes from the URL, so the gateway trusts the browser.
# See README "Known limitations".

def body_or(response: httpx.Response, fallback: dict):
    return response.json() if response.content else fallback


@app.post("/api/users/{user_id}/groups")
async def create_group(user_id: int, payload: dict):
    response = await call_service(COMMUNITY_SERVICE_URL, "POST", "/groups", json=payload, headers={"X-User-Id": str(user_id)})
    check(response)
    return response.json()


@app.get("/api/users/{user_id}/groups")
async def list_groups(user_id: int, eventId: int | None = None):
    params = {"eventId": eventId} if eventId is not None else None
    response = await call_service(COMMUNITY_SERVICE_URL, "GET", "/groups", headers={"X-User-Id": str(user_id)}, params=params)
    check(response)
    return response.json()


@app.post("/api/users/{user_id}/groups/{group_id}/join")
async def join_group(user_id: int, group_id: int):
    response = await call_service(COMMUNITY_SERVICE_URL, "POST", f"/groups/{group_id}/join", headers={"X-User-Id": str(user_id)})
    check(response)
    return body_or(response, {"message": "Joined group"})


@app.post("/api/users/{user_id}/groups/{group_id}/leave")
async def leave_group(user_id: int, group_id: int):
    response = await call_service(COMMUNITY_SERVICE_URL, "POST", f"/groups/{group_id}/leave", headers={"X-User-Id": str(user_id)})
    check(response)
    return body_or(response, {"message": "Left group"})


@app.post("/api/users/{user_id}/groups/{group_id}/messages")
async def send_message(user_id: int, group_id: int, payload: dict):
    response = await call_service(COMMUNITY_SERVICE_URL, "POST", f"/groups/{group_id}/messages", json=payload, headers={"X-User-Id": str(user_id)})
    check(response)
    return response.json()


@app.get("/api/users/{user_id}/groups/{group_id}/messages")
async def get_messages(user_id: int, group_id: int, before: str | None = None, limit: int | None = None):
    params = {}
    if before is not None:
        params["before"] = before
    if limit is not None:
        params["limit"] = limit
    response = await call_service(COMMUNITY_SERVICE_URL, "GET", f"/groups/{group_id}/messages", headers={"X-User-Id": str(user_id)}, params=params)
    check(response)
    return response.json()

#recommendation engine paths
#load 
async def load_recommendation_profile(user_id: int):
    response = await call_service(
        USER_SERVICE_URL,
        "GET",
        f"/profiles/{user_id}"
    )
    check(response)

    profile_data = response.json()

    user_profile =  UserProfile(
        user_id=profile_data["user_id"],
        name=profile_data["name"],
        email=profile_data["email"],
        home_zip_code=profile_data["home_zip_code"],
        desired_zip_codes=profile_data["desired_zip_codes"],
        bio=profile_data["bio"],
        events_viewed=profile_data.get("events_viewed", []),
        events_saved=profile_data.get("events_saved", []),
        events_attended=profile_data.get("events_attended", []),
        events_dismissed=profile_data.get("events_dismissed", []),
        events_rated=profile_data.get("events_rated", {}),
        hobbies_rated=profile_data.get("hobbies_rated", {})
    )

    #test
    events = get_all_events()
    events_df = pd.DataFrame(events)

    return user_profile, events_df

#get
@app.get("/api/recommendations/{user_id}/profile")
async def get_recommendation_profile(user_id: int):
    user_profile, events_df = await load_recommendation_profile(user_id)

    return {
        "user_id": user_profile.user_id,
        "name": user_profile.name,
        "email": user_profile.email,
        "home_zip_code": user_profile.home_zip_code,
        "desired_zip_codes": user_profile.desired_zip_codes,
        "bio": user_profile.bio,
        "events_viewed": user_profile.events_viewed,
        "events_saved": user_profile.events_saved,
        "events_attended": user_profile.events_attended,
        "events_dismissed": user_profile.events_dismissed,
        "events_rated": user_profile.events_rated,
        "hobbies_rated": user_profile.hobbies_rated
    }

@app.get("/api/users/{user_id}/recommendations/hobbies")
async def get_hobby_recommendations(user_id: int):
    user_profile, events_df = await load_recommendation_profile(user_id)

    engine = RecommendationEngine(user_profile, events_df)
    recommendations = engine.hobby_based()

    return {
        "user_id": user_id,
        "recommendations": [
            {
                "score": float(-score),
                "event_name": event_name,
                "zip_code": None if pd.isna(zip_code) else zip_code,
                "event_location": None if pd.isna(location) else location,
                "start_date_time": None if pd.isna(start_date_time) else start_date_time
            }
            for score, event_name, zip_code, location, start_date_time in recommendations
        ]
    }

@app.get("/api/users/{user_id}/recommendations/location")
async def get_location_recommendations(user_id: int):
    user_profile, events_df = await load_recommendation_profile(user_id)

    engine = RecommendationEngine(user_profile, events_df)
    recommendations = engine.zip_code_based()

    return {
        "user_id": user_id,
        "recommendations": [
            {
                "score": float(-score),
                "event_name": event_name,
                "zip_code": None if pd.isna(zip_code) else zip_code,
                "event_location": None if pd.isna(location) else location,
                "start_date_time": None if pd.isna(start_date_time) else start_date_time
            }
            for score, event_name, zip_code, location, start_date_time in recommendations
        ]
    }

#asyncio.run(test_profile())