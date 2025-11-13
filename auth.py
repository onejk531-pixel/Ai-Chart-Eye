from fastapi import APIRouter, HTTPException, Body
from pydantic import BaseModel, EmailStr
from ..db import get_db
from ..security import hash_password, verify_password, create_access_token, create_refresh_token, decode_token
from datetime import datetime, timedelta
import uuid

router = APIRouter()

class UserIn(BaseModel):
    email: EmailStr
    password: str

class TokenOut(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = 'bearer'

@router.post('/register')
async def register(payload: UserIn = Body(...)):
    db = get_db()
    users = db.users
    existing = await users.find_one({'email': payload.email})
    if existing:
        raise HTTPException(status_code=400, detail='User exists')
    pw = hash_password(payload.password)
    res = await users.insert_one({'email': payload.email, 'passwordHash': pw, 'createdAt': datetime.utcnow()})
    return {'id': str(res.inserted_id), 'email': payload.email}

@router.post('/login', response_model=TokenOut)
async def login(payload: UserIn = Body(...)):
    db = get_db()
    users = db.users
    user = await users.find_one({'email': payload.email})
    if not user or not verify_password(payload.password, user['passwordHash']):
        raise HTTPException(status_code=400, detail='Invalid credentials')
    user_id = str(user['_id'])
    access = create_access_token(user_id)
    refresh = create_refresh_token(user_id)
    tokens = db.refresh_tokens
    await tokens.insert_one({'userId': user_id, 'token': refresh, 'createdAt': datetime.utcnow()})
    return {'access_token': access, 'refresh_token': refresh}

@router.post('/token/refresh', response_model=TokenOut)
async def refresh_token(body: dict = Body(...)):
    token = body.get('refresh_token')
    if not token:
        raise HTTPException(status_code=400, detail='refresh_token required')
    payload = decode_token(token)
    if not payload or payload.get('type') != 'refresh':
        raise HTTPException(status_code=401, detail='Invalid refresh token')
    user_id = payload.get('sub')
    db = get_db()
    tokens = db.refresh_tokens
    found = await tokens.find_one({'userId': user_id, 'token': token})
    if not found:
        raise HTTPException(status_code=401, detail='Refresh token revoked')
    access = create_access_token(user_id)
    refresh = create_refresh_token(user_id)
    await tokens.delete_many({'userId': user_id})
    await tokens.insert_one({'userId': user_id, 'token': refresh, 'createdAt': datetime.utcnow()})
    return {'access_token': access, 'refresh_token': refresh}

@router.post('/request-reset')
async def request_reset(body: dict = Body(...)):
    email = body.get('email')
    if not email:
        raise HTTPException(status_code=400, detail='email required')
    db = get_db()
    user = await db.users.find_one({'email': email})
    if not user:
        return {'ok': True}
    token = str(uuid.uuid4())
    expires_at = datetime.utcnow() + timedelta(hours=1)
    await db.password_resets.insert_one({'userId': str(user['_id']), 'token': token, 'expiresAt': expires_at})
    return {'ok': True, 'reset_token': token}

@router.post('/reset-password')
async def reset_password(body: dict = Body(...)):
    token = body.get('token'); new_password = body.get('new_password')
    if not token or not new_password:
        raise HTTPException(status_code=400, detail='token and new_password required')
    db = get_db()
    rec = await db.password_resets.find_one({'token': token})
    if not rec:
        raise HTTPException(status_code=400, detail='Invalid token')
    if rec.get('expiresAt') < datetime.utcnow():
        raise HTTPException(status_code=400, detail='Token expired')
    user_id = rec.get('userId')
    await db.users.update_one({'_id': __import__('bson').ObjectId(user_id)}, {'$set': {'passwordHash': hash_password(new_password)}})
    await db.password_resets.delete_many({'userId': user_id})
    return {'ok': True}
