from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import status
from fastapi.responses import JSONResponse
from jose import jwt  # type: ignore
from passlib.context import CryptContext  # type: ignore

from app.application.dtos.base_response import ErrorResponseDto, MessageDto
from app.core.config import get_config

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=get_config().auth.access_token_expire_minutes)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, get_config().auth.secret_key, algorithm=get_config().auth.algorithm)

def decode_access_token(token: str):
    try:
        payload = jwt.decode(token, get_config().auth.secret_key, algorithms=[get_config().auth.algorithm])
        return payload
    except jwt.ExpiredSignatureError:
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content=ErrorResponseDto(
                code="401",
                messages=[MessageDto(message="Token has expired")]
            ).dict(),
        )
    except jwt.JWTError:
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content=ErrorResponseDto(
                code="401",
                messages=[MessageDto(message="Invalid token")]
            ).dict(),
        )

