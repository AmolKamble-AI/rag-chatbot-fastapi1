from datetime import datetime, timedelta, timezone
from jose import jwt

SECRET_KEY = "supersecretkey"
ALGORITHM = "HS256"

def create_token(data: dict,):
    payload = data.copy()
    payload["exp"] = datetime.now(timezone.utc) + timedelta(hours=1)
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

def decode_token(token: str):
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    return payload.get("sub")