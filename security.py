import os, time
from passlib.context import CryptContext
import jwt
from datetime import datetime, timedelta
from typing import Optional

JWT_SECRET = os.getenv('JWT_SECRET', 'changeme')
JWT_ALGORITHM = os.getenv('JWT_ALGORITHM', 'HS256')
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv('ACCESS_TOKEN_EXPIRE_MINUTES', str(60*24)))
REFRESH_TOKEN_EXPIRE_DAYS = int(os.getenv('REFRESH_TOKEN_EXPIRE_DAYS', '30'))

pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto')

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)

def create_access_token(subject: str, expires_delta: Optional[int] = None):
    now = datetime.utcnow()
    exp = now + timedelta(minutes=(expires_delta if expires_delta is not None else ACCESS_TOKEN_EXPIRE_MINUTES))
    payload = {'sub': str(subject), 'iat': now.timestamp(), 'exp': exp.timestamp(), 'type': 'access'}
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

def create_refresh_token(subject: str):
    now = datetime.utcnow()
    exp = now + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    payload = {'sub': str(subject), 'iat': now.timestamp(), 'exp': exp.timestamp(), 'type': 'refresh'}
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

def decode_token(token: str):
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload
    except Exception:
        return None
