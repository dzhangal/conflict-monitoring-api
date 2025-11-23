from pydantic import BaseModel, constr
from typing import List, Optional


# ---------------------- USER SCHEMAS ---------------------- #

class UserCreate(BaseModel):
    """
    Schema for creating a new user (registration endpoint).
    Fields:
    - username: required string
    - password: required string
    """
    username: str
    password: str

class UserLogin(BaseModel):
    """
    Schema for user login.
    Matches expected input for authentication endpoints.
    """
    username: str
    password: str

class Token(BaseModel):
    """
    Schema for returning JWT tokens.
    - access_token: the JWT token string
    - token_type: usually "bearer"
    """
    access_token: str
    token_type: str


# ---------------------- CONFLICT DATA SCHEMAS ---------------------- #

class ConflictDataBase(BaseModel):
    """
    Base schema for conflict data (shared by input and output models).
    Fields:
    - country: country name
    - admin1: sub-national region
    - population: optional integer
    - events: number of conflict events
    - score: risk/severity score
    """
    country: str
    admin1: str
    population: Optional[int] = None
    events: int
    score: float

class ConflictDataOut(ConflictDataBase):
    """
    Schema for returning conflict data in API responses.
    Includes database ID.
    """
    id: int
    class Config:
        orm_mode = True


# ---------------------- USER FEEDBACK SCHEMAS ---------------------- #

class FeedbackCreate(BaseModel):
    """
    Schema for creating user feedback.
    - Enforces min/max length constraints on feedback text.
    """
    feedback: constr(min_length=10, max_length=500)

class FeedbackOut(BaseModel):
    """
    Schema for returning user feedback in API responses.
    Includes database ID and linked user/conflict IDs.
    """
    id: int
    feedback: str
    user_id: int
    conflict_id: int
    class Config:
        orm_mode = True
