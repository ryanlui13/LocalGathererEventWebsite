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

