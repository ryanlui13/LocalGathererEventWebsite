import httpx
from fastapi import FastAPI, HTTPException

app = FastAPI()
USER_SERVICE_URL = "http://localhost:8080"  # or your deployed C# service URL

app.post("/api/login")
async def proxy_login(payload: dict):
    async with httpx.AsyncClient() as client:
        response = await client.post(f"{USER_SERVICE_URL}/login", json=payload)
        if response.status_code != 200:
            raise HTTPException(status_code=response.status_code, detail="Login failed")
        return response.json()