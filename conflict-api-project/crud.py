from sqlalchemy.orm import Session
import models, schemas
from auth import get_password_hash, verify_password
from sqlalchemy import func

# ---------------------- USER CRUD OPERATIONS ---------------------- #

def create_user(db: Session, username: str, password: str, is_admin: bool = False):
    """
    Create a new user in the database.
    - Password is hashed before storage.
    - is_admin determines user permissions.
    """
    hashed_password = get_password_hash(password)
    user = models.User(username=username, hashed_password=hashed_password, is_admin=is_admin)
    db.add(user)
    db.commit()         # Save to DB
    db.refresh(user)    # Refresh with updated DB values (e.g. assigned ID)
    return user

def authenticate_user(db: Session, username: str, password: str):
    """
    Validate user login credentials.
    - Retrieve user by username
    - Compare hashed password with input
    Returns user object on success, False otherwise.
    """
    user = get_user_by_username(db, username)
    if not user or not verify_password(password, user.hashed_password):
        return False
    return user

def get_user_by_username(db: Session, username: str):
    """
    Retrieve a user record by username.
    Returns None if user does not exist.
    """
    return db.query(models.User).filter(models.User.username==username).first()


# ---------------------- CONFLICT DATA CRUD ---------------------- #

def get_conflict_data(db: Session, skip: int = 0, limit: int = 20):
    """
    Retrieve a paginated list of conflict data records.
    - skip: how many rows to skip
    - limit: number of rows to return
    """
    return db.query(models.ConflictData).offset(skip).limit(limit).all()

def get_conflict_by_country(db: Session, country_list: list):
    """
    Retrieve conflict data for one or more countries.
    - country_list may contain multiple country names.
    """
    return db.query(models.ConflictData).filter(models.ConflictData.country.in_(country_list)).all()

def get_avg_risk_score(db: Session, country: str):
    """
    Compute the average risk score for a given country.
    Uses SQL aggregate function AVG.
    Returns a float or None if no records exist.
    """
    return db.query(func.avg(models.ConflictData.score)).filter(models.ConflictData.country==country).scalar()


# ---------------------- USER FEEDBACK CRUD ---------------------- #

def add_feedback(db: Session, user_id: int, conflict_id: int, feedback: str):
    """
    Add user feedback on a specific conflict entry.
    - user_id: ID of authenticated user
    - conflict_id: ID of conflict dataset row
    - feedback: text comment from user
    """
    fb = models.UserFeedback(user_id=user_id, conflict_id=conflict_id, feedback=feedback)
    db.add(fb)
    db.commit()     # Save to DB
    db.refresh(fb)  # Refresh with new ID
    return fb


# ---------------------- DELETE CONFLICT ENTRY ---------------------- #

def delete_conflict(db: Session, country: str, admin1: str):
    """
    Delete a conflict entry ONLY if it matches both:
    - country
    - admin1 region

    Used by admin-only endpoint.
    Returns True if deleted, False if not found.
    """
    entry = db.query(models.ConflictData).filter(models.ConflictData.country==country, models.ConflictData.admin1==admin1).first()
    if entry:
        db.delete(entry)
        db.commit()
        return True
    return False
