from fastapi import Header, HTTPException
from typing import Optional
from .security import decode_token

def get_current_user(authorization: Optional[str] = Header(None)):
    if not authorization:
        raise HTTPException(status_code=401, detail='Authorization header missing')
    parts = authorization.split()
    if len(parts) != 2 or parts[0].lower() != 'bearer':
        raise HTTPException(status_code=401, detail='Invalid auth header')
    token = parts[1]
    payload = decode_token(token)
    if not payload or payload.get('type') != 'access':
        raise HTTPException(status_code=401, detail='Invalid token')
    return payload.get('sub')
