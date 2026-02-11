from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def get_password_hash(plain_password: str) -> str:
    """平文パスワードを安全にハッシュ化して返す"""
    return pwd_context.hash(plain_password)


pw = get_password_hash("Example@123")
