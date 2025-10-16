from sqlalchemy import Column, Integer, String, Float, Date, Text, TIMESTAMP, func, ForeignKey, Boolean
from .database import Base
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

# maps to "users" table in PostgreSQL
class User(Base):
    __tablename__ = "users"  # representation of users table in the db

    id = Column(Integer, primary_key=True, index=True)  
    full_name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    first_day_of_last_period = Column(Date, nullable=False)
    due_date = Column(Date, nullable=True)
    password_hash = Column(Text, nullable=False)
    photo_url = Column(Text, nullable=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())  

class Address(Base):
    __tablename__ = "address_table"

    id = Column(Integer, primary_key=True, index=True)  
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)  
    longitude = Column(Float, nullable=False)
    is_default = Column(Boolean, default=False)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    # relationship
    user = relationship("User", backref="addresses")  
    