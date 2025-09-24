from fastapi import APIRouter, Body, Path, Header, HTTPException
from app.core.db import get_cursor
from app.crud import user as crud_user
from app.services import auth as auth_service

router = APIRouter()

# Register / store
@router.post("/register")
def register(username: str = Body(...), password: str = Body(...), email: str = Body(...)):
    with get_cursor() as cursor:
        return crud_user.create_user(cursor, username, password, email)

# Login
@router.post("/login")
def login(username: str = Body(...), password: str = Body(...)):
    with get_cursor() as cursor:
        user = crud_user.authenticate_user(cursor, username, password)
        if not user:
            raise HTTPException(status_code=401, detail="Invalid username or password")
        access_token = auth_service.create_access_token({"sub": user["username"]})
        refresh_token = auth_service.create_refresh_token({"sub": user["username"]})
        return {"access_token": access_token, "refresh_token": refresh_token, "token_type": "bearer"}

# Refresh token
@router.post("/refresh")
def refresh(refresh_token: str = Body(...)):
    username = auth_service.verify_token(refresh_token)
    if not username:
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    access_token = auth_service.create_access_token({"sub": username})
    return {"access_token": access_token, "token_type": "bearer"}

# Me (current user)
@router.get("/me")
def get_me(authorization: str = Header(...)):
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid token")
    token = authorization.split(" ")[1]
    username = auth_service.verify_token(token)
    if not username:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    with get_cursor() as cursor:
        cursor.execute("SELECT id, username, email FROM users WHERE username = %s", (username,))
        user = cursor.fetchone()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return user

# Index / list all users
@router.get("/")
def list_users():
    with get_cursor() as cursor:
        return crud_user.list_users(cursor)

# Update user
@router.put("/{user_id}")
def update_user(user_id: int = Path(...), username: str = Body(...), email: str = Body(...)):
    with get_cursor() as cursor:
        return crud_user.update_user(cursor, user_id, username, email)

# Delete user
@router.delete("/{user_id}")
def delete_user(user_id: int = Path(...)):
    with get_cursor() as cursor:
        return crud_user.delete_user(cursor, user_id)
