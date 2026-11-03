import httpx
from fastapi import FastAPI, HTTPException

app = FastAPI()
USER_SERVICE_URL = "http://localhost:8080"  # or your deployed C# service URL

app.post("/api/signup")
async def register_user(payload: dict):
    async with httpx.AsyncClient() as client:
        #send request body to microservice 
        response = await client.post(f"{USER_SERVICE_URL}/signup", json=payload)

        #check if error occurs
        if response.status_code != 200:
            raise HTTPException(status_code=response.status_code, detail = response.text)

        #return the response to frontend
        return response.json()

app.post("/api/login")
async def create_login(payload: dict):
    async with httpx.AsyncClient() as client:
        response = await client.post(f"{USER_SERVICE_URL}/login", json=payload)
        if response.status_code != 200:
            raise HTTPException(status_code=response.status_code, detail="Login failed")
        return response.json()

#get profile
app.get("/api/profiles/{user_id}")
async def get_userPorfile(user_id: int):
    async with httpx.AsyncClient() as client:
        #get the response 
        response = await client.get(f"{USER_SERVICE_URL}/profiles/{user_id}")

        #check response status 
        if response.status_code != 200:
            raise HTTPException(status_code=response.status_code, detail=response.text)
        
        return response.json()

#post password change
app.post("/api/change-password/")
async def change_password(payload: dict):
    async with httpx.AsyncClient() as client:
        response = await client.post(f"{USER_SERVICE_URL}/change-password", json=payload)

        if response.status_code != 200:
            raise HTTPException(status_code=response.status_code, detail=response.text)

        return {"message": "Password was changed!"}

#update profile display
app.put("/api/profiles/{user_id}")
async def update_profileDisplay(user_id: int, payload: dict):
    async with httpx.AsyncClient() as client:
        response = await client.put(f"{USER_SERVICE_URL}/profiles", json=payload)

        #check status code
        if response.status_code != 200:
            raise HTTPException(status_code=response.status_code, detail=response.text)

        #check if theres data to return
        if response.content:
            return response.json()

        return {"message": "Profile updated!"}

#create event re-authenticate path
app.post("/api/events/{user_id}")
async def post_event(user_id: int, payload: dict):
    async with httpx.AsyncClient() as client:
        #check api route
        response = await client.post(f"{USER_SERVICE_URL}/events/{user_id}", json=payload)

        #if valid, create the event
        if response.status_code != 200:
            raise HTTPException(status_code=response.status_code, detail=response.text)

        return response.json()