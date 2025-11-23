from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship
from database import Base


# ---------------------- USER MODEL ---------------------- #

class User(Base):
    """
    Represents an application user who can log in.
    Admins can delete data, normal users can submit feedback.
    """

    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    is_admin = Column(Integer, default=0)  # 0=False, 1=True
    
    feedback = relationship("UserFeedback", back_populates="user")


# ---------------------- CONFLICT DATA MODEL ---------------------- #

class ConflictData(Base):
    """
    Stores conflict-related metrics for specific geographical areas.
    Data is typically imported from a CSV.
    """
        
    __tablename__ = "conflict_data"
    
    id = Column(Integer, primary_key=True, index=True)
    country = Column(String, index=True)
    admin1 = Column(String, index=True)
    population = Column(Integer, nullable=True)
    events = Column(Integer)
    score = Column(Float)
    
    feedback = relationship("UserFeedback", back_populates="conflict")


# ---------------------- USER FEEDBACK MODEL ---------------------- #

class UserFeedback(Base):
    """
    Stores feedback submitted by authenticated users on specific conflict regions.
    Each entry links both a user and a conflict dataset row.
    """
        
    __tablename__ = "user_feedback"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    conflict_id = Column(Integer, ForeignKey("conflict_data.id"))
    feedback = Column(String)
    
    user = relationship("User", back_populates="feedback")
    conflict = relationship("ConflictData", back_populates="feedback")
