from datetime import datetime, timedelta

from jose import jwt

from app.core.config import get_config


def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=get_config().auth.access_token_expire_minutes)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, get_config().auth.secret_key, algorithm=get_config().auth.algorithm)

def decode_token(token: str):
    try:
        return jwt.decode(token, get_config().auth.secret_key, algorithms=[get_config().auth.algorithm])
    except Exception:
        return None
