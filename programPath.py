import asyncio
import os

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# Address of the C# user service. Override with the USER_SERVICE_URL env var
# (for example the public AWS address) without editing the code.
USER_SERVICE_URL = os.getenv("USER_SERVICE_URL", "http://localhost:5109")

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


async def call_service(method: str, path: str, json=None):
    """Call the user service with a timeout and retries.

    Connection failures are retried for every method because the request never
    reached the service. A read timeout is only retried for GET, so a slow
    POST is never sent twice (for example creating an account twice).
    """
    url = f"{USER_SERVICE_URL}{path}"
    last_error = None

    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS) as client:
                return await client.request(method, url, json=json)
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
    if response.status_code != 200:
        raise HTTPException(
            status_code=response.status_code,
            detail=detail or response.text,
        )


@app.post("/api/signup")
async def register_user(payload: dict):
    response = await call_service("POST", "/signup", json=payload)
    check(response)
    return response.json()


@app.post("/api/login")
async def create_login(payload: dict):
    response = await call_service("POST", "/login", json=payload)
    check(response, detail="Login failed")
    return response.json()


@app.get("/api/profiles/{user_id}")
async def get_user_profile(user_id: int):
    response = await call_service("GET", f"/profiles/{user_id}")
    check(response)
    return response.json()


@app.post("/api/change-password")
async def change_password(payload: dict):
    response = await call_service("POST", "/change-password", json=payload)
    check(response)
    return {"message": "Password was changed!"}


@app.put("/api/profiles/{user_id}")
async def update_profile_display(user_id: int, payload: dict):
    response = await call_service("PUT", f"/profiles/{user_id}", json=payload)
    check(response)
    if response.content:
        return response.json()
    return {"message": "Profile updated!"}


# Re-authentication: the service checks the password before creating the event.
@app.post("/api/events/{user_id}")
async def post_event(user_id: int, payload: dict):
    response = await call_service("POST", f"/events/{user_id}", json=payload)
    check(response)
    return response.json()
