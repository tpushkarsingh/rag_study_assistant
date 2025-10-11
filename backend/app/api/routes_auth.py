from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from datetime import datetime, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext
import os
import psycopg2
import hashlib
from ..services.rag_pipeline_phase2 import SessionDetails,init_session, save_session_to_db,get_session_details_for_session
import uuid
from fastapi import Request, Depends

router = APIRouter()
SECRET_KEY = os.getenv("JWT_SECRET", "supersecret")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 *24  # 1 day
pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")

# --- Postgres Connection ---
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_USER = os.getenv("POSTGRES_USER", "postgres")
DB_PASSWORD = os.getenv("POSTGRES_PASSWORD", "password")
DB_NAME = os.getenv("POSTGRES_DB", "myragdb")

def get_db_conn():
    return psycopg2.connect(
        host="localhost",
        user=DB_USER,
        password=DB_PASSWORD,
        dbname=DB_NAME
    )

class UserRegister(BaseModel):
    username: str
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


def get_current_user(request: Request):
    """
    Extracts and verifies the current user from the JWT token in the Authorization header.
    """
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid Authorization header")

    token = auth_header.split(" ")[1]

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        user_id: int = payload.get("user_id")

        if username is None or user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token payload")

        return {"username": username, "user_id": user_id}

    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

# --- Utils ---
def create_access_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


@router.post("/register", response_model=dict)
def register_user(user: UserRegister):
    conn = get_db_conn()
    cur = conn.cursor()
    
    # Check if user already exists
    cur.execute("SELECT id FROM users WHERE username = %s", (user.username,))
    if cur.fetchone():
        conn.close()
        raise HTTPException(status_code=400, detail="Username already exists")

    hashed_pw = hash_password(user.password)
    cur.execute("INSERT INTO users (username, password) VALUES (%s, %s) RETURNING id", (user.username, hashed_pw))
    user_id = cur.fetchone()[0]
    conn.commit()
    conn.close()

    token = create_access_token({"sub": user.username, "user_id": user_id})
    return {"access_token": token, "token_type": "bearer"}


@router.post("/login", response_model=TokenResponse)
def login_user(user: UserLogin):
    conn = get_db_conn()
    cur = conn.cursor()
    cur.execute("SELECT id, password FROM users WHERE username = %s", (user.username,))
    row = cur.fetchone()
    conn.close()

    if not row:
        raise HTTPException(status_code=401, detail="Invalid username or password")

    user_id, hashed_pw = row
    if not verify_password(user.password, hashed_pw):
        raise HTTPException(status_code=401, detail="Invalid username or password")

    token = create_access_token({"sub": user.username, "user_id": user_id})
    return {"access_token": token, "token_type": "bearer"}


# routes_pdf.py
@router.post("/start-session")
async def start_session_endpoint(current_user: dict = Depends(get_current_user)):
    """
    Creates a new session for the logged-in user.
    """
    session_id = str(uuid.uuid4())
    init_session(session_id)
    save_session_to_db(session_id, current_user["user_id"])
    return {"session_id": session_id}

# --- API route ---
@router.get("/session/{session_id}", response_model=SessionDetails)
def get_session_details(session_id: str, current_user: dict = Depends(get_current_user)):
    user_id = current_user["user_id"]
    return get_session_details_for_session(session_id, user_id)