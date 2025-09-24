import hashlib
from fastapi import HTTPException

# Register user / store
def create_user(cursor, username: str, password: str, email: str):
    cursor.execute("SELECT * FROM users WHERE username = %s OR email = %s", (username, email))
    if cursor.fetchone():
        raise HTTPException(status_code=400, detail="Username or email already exists")
    
    hashed_password = hashlib.sha256(password.encode()).hexdigest()
    cursor.execute(
        "INSERT INTO users (username, password, email) VALUES (%s, %s, %s)",
        (username, hashed_password, email)
    )
    return {"username": username, "email": email}

# Authenticate user (login)
def authenticate_user(cursor, username: str, password: str):
    hashed_password = hashlib.sha256(password.encode()).hexdigest()
    cursor.execute(
        "SELECT * FROM users WHERE username = %s AND password = %s",
        (username, hashed_password)
    )
    return cursor.fetchone()

# Index / list all users
def list_users(cursor):
    cursor.execute("SELECT id, username, email FROM users")
    return cursor.fetchall()

# Update user
def update_user(cursor, user_id: int, username: str, email: str):
    cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
    if not cursor.fetchone():
        raise HTTPException(status_code=404, detail="User not found")
    
    cursor.execute(
        "UPDATE users SET username = %s, email = %s WHERE id = %s",
        (username, email, user_id)
    )
    return {"id": user_id, "username": username, "email": email}

# Delete user
def delete_user(cursor, user_id: int):
    cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
    if not cursor.fetchone():
        raise HTTPException(status_code=404, detail="User not found")
    
    cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
    return {"detail": f"User {user_id} deleted"}
