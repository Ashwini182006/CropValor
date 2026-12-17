"""
CropValor authentication module.

Location: backend/auth.py
User schemas: backend/schemas/user.py

Authentication and analysis data use the same SQLite database:
    backend/database/agro_residue.db

This module does not create, read, or migrate backend/users.db.
"""

import os
import sqlite3
from pathlib import Path
from datetime import datetime, timedelta, timezone
from contextlib import closing

from dotenv import load_dotenv
from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pwdlib import PasswordHash
from jose import jwt, JWTError

from backend.schemas.user import SignupData, LoginData
from backend.database.database import DATABASE_PATH


# ============================================================
# CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
BACKEND_DIR = Path(__file__).resolve().parent

load_dotenv(PROJECT_ROOT / ".env")

SECRET_KEY = os.getenv("AGRORESIDUE_SECRET_KEY")
if not SECRET_KEY:
    raise RuntimeError(
        "AGRORESIDUE_SECRET_KEY missing in project-root .env"
    )

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 120

# Use the exact same path constant as the analysis database module.
# This prevents auth.py and database.py from accidentally opening different files.
DB_PATH = Path(DATABASE_PATH).resolve()

MAX_PHOTO_SIZE = 2 * 1024 * 1024
ALLOWED_PHOTO_TYPES = {"image/jpeg", "image/png"}

try:
    ADMIN_USER_ID = int(os.getenv("AGRORESIDUE_ADMIN_USER_ID", "1"))
except ValueError as exc:
    raise RuntimeError(
        "AGRORESIDUE_ADMIN_USER_ID must be a positive integer."
    ) from exc

if ADMIN_USER_ID <= 0:
    raise RuntimeError(
        "AGRORESIDUE_ADMIN_USER_ID must be a positive integer."
    )


# ============================================================
# ROUTER AND SECURITY
# ============================================================

router = APIRouter(prefix="/api/auth", tags=["Authentication"])
password_hash = PasswordHash.recommended()
bearer_scheme = HTTPBearer(auto_error=False)


# ============================================================
# DATABASE CONNECTION
# ============================================================

def connect_db():
    """Return a connection to the shared CropValor database."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(str(DB_PATH), timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout = 30000")
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def _table_columns(conn, table_name: str) -> set[str]:
    """Return column names for an existing SQLite table."""
    return {
        row["name"]
        for row in conn.execute(
            f'PRAGMA table_info("{table_name}")'
        ).fetchall()
    }


# ============================================================
# DATABASE INITIALIZATION
# ============================================================

def init_auth_db():
    """
    Ensure the users table exists in the shared database and add
    missing profile columns. No separate users.db is used.
    """
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    print(f"[CropValor] Authentication database: {DB_PATH}")

    with closing(connect_db()) as conn:
        with conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email TEXT NOT NULL UNIQUE COLLATE NOCASE,
                    password_hash TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    role TEXT NOT NULL DEFAULT 'user',
                    profile_photo BLOB,
                    profile_photo_type TEXT
                )
            """)

            columns = _table_columns(conn, "users")

            if "role" not in columns:
                conn.execute("""
                    ALTER TABLE users
                    ADD COLUMN role TEXT NOT NULL DEFAULT 'user'
                """)

            if "profile_photo" not in columns:
                conn.execute("""
                    ALTER TABLE users
                    ADD COLUMN profile_photo BLOB
                """)

            if "profile_photo_type" not in columns:
                conn.execute("""
                    ALTER TABLE users
                    ADD COLUMN profile_photo_type TEXT
                """)


# ============================================================
# SAFE USER RESPONSE
# ============================================================

def serialize_user(user):
    """Return public user fields without password or photo bytes."""
    if user is None:
        return None

    user_id = int(user["id"])
    return {
        "id": user_id,
        "name": user["name"],
        "email": user["email"],
        "created_at": user["created_at"],
        "role": "admin" if user_id == ADMIN_USER_ID else "user",
    }


# ============================================================
# JWT TOKEN
# ============================================================

def create_access_token(user_id: int):
    """Create a signed JWT for an authenticated user."""
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(int(user_id)),
        "iat": now,
        "exp": now + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


# ============================================================
# CURRENT AUTHENTICATED USER
# ============================================================

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
):
    """Validate the JWT and confirm that the user still exists."""
    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Please log in to access this resource.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        payload = jwt.decode(
            credentials.credentials,
            SECRET_KEY,
            algorithms=[ALGORITHM],
        )
        subject = payload.get("sub")
        if subject is None:
            raise ValueError("Token subject is missing")

        user_id = int(subject)
        if user_id <= 0:
            raise ValueError("Invalid user ID")

    except (JWTError, ValueError, TypeError):
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    with closing(connect_db()) as conn:
        user = conn.execute("""
            SELECT id, name, email, created_at
            FROM users
            WHERE id = ?
        """, (user_id,)).fetchone()

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="User account not found.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return serialize_user(user)


# ============================================================
# ADMIN ACCESS CONTROL
# ============================================================

def require_admin(current_user: dict = Depends(get_current_user)):
    """Allow access only to the configured admin account."""
    if int(current_user["id"]) != ADMIN_USER_ID:
        raise HTTPException(
            status_code=403,
            detail="Admin access required.",
        )
    return current_user


# ============================================================
# SIGNUP / REGISTER
# ============================================================

@router.post("/signup", status_code=201)
@router.post("/register", status_code=201)
def signup(data: SignupData):
    """Register a new user in the shared database."""
    name = data.name.strip()
    email = str(data.email).strip().lower()

    if len(name) < 2:
        raise HTTPException(
            status_code=400,
            detail="Please enter a valid name.",
        )

    hashed_password = password_hash.hash(data.password)

    try:
        with closing(connect_db()) as conn:
            with conn:
                cursor = conn.execute("""
                    INSERT INTO users (
                        name, email, password_hash, created_at, role
                    )
                    VALUES (?, ?, ?, ?, 'user')
                """, (
                    name,
                    email,
                    hashed_password,
                    datetime.now(timezone.utc).isoformat(),
                ))
                user_id = cursor.lastrowid
                print("[SIGNUP] Database path:", DB_PATH.resolve())

        return {
            "message": "Account created successfully.",
            "user_id": user_id,
        }

    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="An account with this email already exists.",
        )

print("[SIGNUP] User inserted into:", DB_PATH.resolve())
# ============================================================
# LOGIN
# ============================================================

@router.post("/login")
def login(data: LoginData):
    """Verify credentials and return a JWT."""
    email = str(data.email).strip().lower()

    with closing(connect_db()) as conn:
        user = conn.execute("""
            SELECT id, name, email, password_hash, created_at
            FROM users
            WHERE email = ?
        """, (email,)).fetchone()

    if user is None or not password_hash.verify(
        data.password,
        user["password_hash"] if user is not None else "",
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password.",
        )

    current_user = serialize_user(user)
    access_token = create_access_token(current_user["id"])

    return {
        "message": "Login successful.",
        "access_token": access_token,
        "token_type": "bearer",
        "user": current_user,
    }


# ============================================================
# CURRENT USER PROFILE
# ============================================================

@router.get("/me")
def get_my_profile(current_user: dict = Depends(get_current_user)):
    """Return the logged-in user's public profile."""
    return {"success": True, "user": current_user}


# ============================================================
# INITIALIZE AUTH DATABASE
# ============================================================

init_auth_db()
