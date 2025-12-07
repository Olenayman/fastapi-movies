from fastapi import Header, HTTPException
from utils.security import verify_token

async def authenticate_token(authorization: str = Header(None)):
    """Middleware to verify JWT bearer token"""
    if not authorization:
        raise HTTPException(status_code=401, detail="No authorization header")
    
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Malformed authorization header")
    
    token = authorization[7:]  # Remove "Bearer " prefix
    
    try:
        decoded_user = verify_token(token)
        return decoded_user  # Returns {"id": ..., "username": ..., "exp": ...}
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))