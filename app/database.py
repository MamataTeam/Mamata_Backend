from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

#load variables from .env
load_dotenv()

#  DATABASE_URL from .env file
DATABASE_URL= os.getenv("DATABASE_URL")

#Create engine connects to PostgreSQL 
engine=create_engine(DATABASE_URL)

#SessionLocal will be used in API routes to talk to DB
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

#Base class for all models
Base = declarative_base()

#Dependency
def get_db():
  db=SessionLocal()
  try:
    yield db
  finally:
    db.close()