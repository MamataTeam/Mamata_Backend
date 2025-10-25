from fastapi import FastAPI ,Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from .database import engine, Base, get_db, SessionLocal
from . import models
from .routers import user
import json
import os


#Create tables if they dont exist
Base.metadata.create_all(bind=engine)

app=FastAPI(title="Pregnancy Application API")


# CORS 
origins=[
  "*",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

#routers
app.include_router(user.router)


@app.get("/")
def root():
  return {"message":"Pregnancy Application API is running"}


@app.get("/users")
def get_users(db:Session=Depends(get_db)):
  users = db.query(models.User).all()
  return users

