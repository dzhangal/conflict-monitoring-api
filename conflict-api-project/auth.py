from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
import crud
from database import SessionLocal


# ---------------------- JWT CONFIGURATION ---------------------- #

# Secret key used to sign JWT tokens (⚠ change this in production!)
SECRET_KEY = "supersecretkey123"
ALGORITHM = "HS256"
# Token expiry duration (default: 30 mins)
ACCESS_TOKEN_EXPIRE_MINUTES = 30
# Password hashing configuration using bcrypt
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
# OAuth2 scheme: expects token from /login endpoint
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


# ---------------------- PASSWORD HANDLING ---------------------- #

def get_password_hash(password):
    """
    Hash a plain-text password using bcrypt.
    Passwords are never stored or compared in plain text.
    """
    return pwd_context.hash(password)

def verify_password(plain_password, hashed_password):
    """
    Verify a provided password against its hashed value.
    Returns True if they match.
    """
    return pwd_context.verify(plain_password, hashed_password)


# ---------------------- JWT TOKEN CREATION ---------------------- #

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """
    Create a signed JWT access token containing user information.
    - 'data' should include username (sub claim)
    - Token includes expiration time (exp claim)
    """
    to_encode = data.copy()
    # Set expiration time (custom or default 15 min)
    expire = datetime.utcnow() + (expires_delta if expires_delta else timedelta(minutes=15))
    to_encode.update({"exp": expire})
    # Generate encoded JWT token
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


# ---------------------- DB DEPENDENCY ---------------------- #

def get_db():
    """
    Provides a DB session per request.
    Ensures session is closed afterwards.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ---------------------- AUTHENTICATION DEPENDENCIES ---------------------- #

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    """
    Validate the JWT token provided in the Authorization header.
    - Extracts username from token
    - Verifies token signature & expiration
    - Loads user from database
    - Raises 401 if token invalid or user not found
    """
    # Common exception used for any invalid credentials
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"}, # Required for OAuth2
    )
    try:
        # Decode and validate JWT
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub") # "sub" = user identifier
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    # Fetch the user from DB
    user = crud.get_user_by_username(db, username=username)
    if user is None:
        raise credentials_exception
    return user

def get_current_admin(current_user=Depends(get_current_user)):
    """
    Ensures that the current user has admin privileges.
    - Used for restricted endpoints (e.g., deleting conflict data)
    - Raises 403 if user is not an admin
    """
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin privileges required")
    return current_user
