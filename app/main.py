from fastapi import FastAPI
from app.api.routers import user

app = FastAPI(title="FastAPI MySQL Connector JWT Example")

@app.get("/status")
def status():
    return {"message": "Success"}
    
app.include_router(user.router, prefix="/users", tags=["Users"])