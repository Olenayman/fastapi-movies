from fastapi import HTTPException
from data.mock_users import users, get_next_user_id
from utils.security import hash_password, verify_password, create_token

async def signup(username: str, password: str):
    """Sign up a new user"""
    if not username or not password:
        raise HTTPException(status_code=400, detail="Username and password required")
    
    existing = next((u for u in users if u["username"] == username), None)
    if existing:
        raise HTTPException(status_code=409, detail="Username already taken")
    
    password_hash = hash_password(password)
    
    new_user = {
        "id": get_next_user_id(),
        "username": username,
        "password_hash": password_hash
    }
    
    users.append(new_user)
    print(f"Users now: {users}")
    
    return {"id": new_user["id"], "username": new_user["username"]}

async def login(username: str, password: str):
    """Login user and return JWT token"""
    if not username or not password:
        raise HTTPException(status_code=400, detail="Username and password required")
    
    user = next((u for u in users if u["username"] == username), None)
    if not user:
        raise HTTPException(status_code=401, detail="No user with that username. Please sign up.")
    
    if not verify_password(password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Wrong credentials")
    
    token = create_token(user["id"], user["username"])
    
    return {"token": token, "username": user["username"]}