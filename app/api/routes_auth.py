from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from app.auth.jwt_handler import create_token
from app.auth.security import hash_password, verify_password
from app.db.user_repo import create_user, get_user, log_login

router = APIRouter()

# -----------------------------
# Signup
# -----------------------------
@router.post("/signup")
def signup(username: str, password: str):
    username = username.strip()

    existing = get_user(username)
    if existing:
        return {"error": "User already exists"}

    hashed = hash_password(password)
    create_user(username, hashed)

    return {"message": "User created successfully"}

# -----------------------------
# Login
# -----------------------------
@router.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    username = form_data.username.strip()
    password = form_data.password

    user = get_user(username)

    if not user:
        log_login(username, "user_not_found")
        return {"error": "User not found"}

    if not verify_password(password, user["password_hash"]):
        log_login(username, "invalid_password")
        return {"error": "Invalid password"}

    token = create_token({"sub": username})

    log_login(username, "success")

    return {
        "access_token": token,
        "token_type": "bearer"
    }