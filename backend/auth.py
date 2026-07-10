import os
from datetime import datetime,timedelta,timezone

import bcrypt
import jwt
from fastapi import Header, HTTPException

SECRET_KEY = os.getenv("JWT_SECRET","secret")

def hash_password(password):
    return bcrypt.hashpw(
        password.encode(),
        bcrypt.gensalt()
    ).decode()
    
def varify_password(password,hashed_password):
    return bcrypt.checkpw(
        password.encode(),
        hashed_password.encode()
        
    )
def create_token(user_id):
    payload = {
        "user_id": user_id,
        "exp": datetime.now(timezone.utc) + timedelta(days=1)
        
    }
    return jwt.encode(
        payload,
        SECRET_KEY,
        algorithm = "HS256"
        
    )
def get_user_id(authorization:str = Header(None)):
    if not authorization:
        raise HTTPException(
            status_code= 401,
            detail= "Token required"
            
        )
    if not authorization.startswith("Bearer"):
        raise HTTPException(
            status_code= 401,
            detail="Invalid auth header"
            
        )
    try:
        token = authorization.split(" ",1)[1]
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms = ["HS256"]
        )
        return payload["user_id"]
    except Exception:
        raise HTTPException(
            status_code= 401,
            detail= "Invalid token"
        )
    