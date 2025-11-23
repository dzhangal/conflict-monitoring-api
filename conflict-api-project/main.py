from fastapi import FastAPI, Depends, HTTPException, status, BackgroundTasks
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
import pandas as pd
import models, schemas, crud as crud, auth as auth
from database import engine, SessionLocal, Base
import asyncio


# -------------- DATABASE INITIALIZATION --------------

# Create DB tables from SQLAlchemy models if they do not exist
Base.metadata.create_all(bind=engine)

# Initialize FastAPI application
app = FastAPI(title="Conflict Monitoring API")


# Import password hashing function to create default admin
from auth import get_password_hash


def create_default_admin():
    """
    Creates a default admin user the first time the DB is created.
    - Username: admin
    - Password: admin123
    Only created if it doesn't already exist.
    """
    db = SessionLocal()
    admin = db.query(models.User).filter(models.User.username == "admin").first()
    if not admin:
        admin = models.User(
            username="admin",
            hashed_password=get_password_hash("admin123"),
            is_admin=1
        )
        db.add(admin)
        db.commit()
        print("✅ Default admin created -> username='admin', password='admin123'")
    db.close()

# Call function at app startup
create_default_admin()

# Dependency used in routes to create DB session per request
def get_db():
    """
    Provides a database session to FastAPI endpoints.
    Ensures the session is properly closed after request.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# -------------- LOAD CSV DATA ON STARTUP --------------

@app.on_event("startup")
def load_csv_data():
    """
    Reads sample_data.csv and inserts its contents into DB
    if no ConflictData exists yet. Used to auto-populate demo data.
    """
    db = SessionLocal()

    # Load data only if the table is currently empty
    if db.query(models.ConflictData).first() is None:
        df = pd.read_csv("sample_data.csv")

        # Iterate through CSV rows and populate the table
        for _, row in df.iterrows():
            conflict = models.ConflictData(
                country=row['country'],
                admin1=row['admin1'],
                population=row['population'] if not pd.isna(row['population']) else None,
                events=int(row['events']),
                score=float(row['score'])
            )
            db.add(conflict)
        db.commit()
    db.close()


# -------------- AUTHENTICATION ENDPOINTS --------------

@app.post("/register", response_model=schemas.Token)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    """
    Registers a new user.
    Returns an authentication token on success.
    """
    existing_user = crud.get_user_by_username(db, user.username)
    if existing_user:
        raise HTTPException(status_code=400, detail="Username already exists")
    # Create user in DB and return JWT token
    user_obj = crud.create_user(db, user.username, user.password)
    access_token = auth.create_access_token(data={"sub": user_obj.username})
    return {"access_token": access_token, "token_type": "bearer"}


@app.post("/login", response_model=schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """
    Authenticates an existing user and returns a token.
    Uses OAuth2PasswordRequestForm to read form input.
    """
    user = crud.authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = auth.create_access_token({"sub": user.username})
    return {"access_token": token, "token_type": "bearer"}


# -------------- DATA ENDPOINTS --------------

@app.get("/conflictdata", response_model=list[schemas.ConflictDataOut])
def list_conflict_data(skip: int = 0, limit: int = 20, db: Session = Depends(get_db)):
    """
    Paginated endpoint to list conflict data.
    skip = how many rows to skip
    limit = max rows returned
    """
    return crud.get_conflict_data(db, skip, limit)


@app.get("/conflictdata/{country}", response_model=list[schemas.ConflictDataOut])
def get_country_data(country: str, db: Session = Depends(get_db)):
    """
    Returns conflict data for one or multiple countries (comma-separated).
    Example: /conflictdata/Kenya,Uganda
    """
    countries = [c.strip() for c in country.split(",")]
    data = crud.get_conflict_by_country(db, countries)
    if not data:
        raise HTTPException(status_code=404, detail="Country not found")
    return data


@app.get("/conflictdata/{country}/riskscore")
async def country_avg_risk_score(country: str, db: Session = Depends(get_db)):
    """
    Computes average risk scores for one or multiple countries.
    Uses async tasks to compute scores concurrently.
    """
    # split multiple countries
    countries = [c.strip() for c in country.split(",")]
    result = {}

    loop = asyncio.get_event_loop()

    async def compute_avg_async(country_name: str):
        # run sync DB function in threadpool
        avg = await loop.run_in_executor(
            None, lambda: crud.get_avg_risk_score(db, country_name)
        )
        return country_name, avg

    # schedule tasks for all countries
    tasks = [compute_avg_async(c) for c in countries]

    # run them concurrently
    for coro in asyncio.as_completed(tasks):
        country_name, avg = await coro
        result[country_name] = avg

    return {
        "message": "completed",
        "result": result
    }


@app.post("/conflictdata/{admin1}/userfeedback", response_model=schemas.FeedbackOut)
def add_user_feedback(admin1: str, feedback: schemas.FeedbackCreate, db: Session = Depends(get_db), current_user=Depends(auth.get_current_user)):
    """
    Adds authenticated user feedback for a specific Admin1 region.
    """
    conflict = db.query(models.ConflictData).filter(models.ConflictData.admin1==admin1).first()
    if not conflict:
        raise HTTPException(status_code=404, detail="Admin1 not found")
    return crud.add_feedback(db, current_user.id, conflict.id, feedback.feedback)


@app.delete("/conflictdata")
def delete_conflict(country: str, admin1: str, db: Session = Depends(get_db), current_admin=Depends(auth.get_current_admin)):
    """
    Deletes a conflict entry, but only if the user is an admin.
    Query parameters:
      - country
      - admin1
    """
    success = crud.delete_conflict(db, country, admin1)
    if not success:
        raise HTTPException(status_code=404, detail="Entry not found")
    return {"detail": "Entry deleted"}
