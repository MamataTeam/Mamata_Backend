from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta, date
from pydantic import BaseModel
from .. import models, schemas, crud
from ..database import get_db 
from ..utils.security import get_password_hash, verify_password, create_access_token, ACCESS_TOKEN_EXPIRE_MINUTES
from ..utils.auth import get_current_user_email 
from typing import Optional



router = APIRouter(
    prefix="/users",
    tags=["users"],
)

def calculate_pregnancy_week(first_day_of_last_period: date) -> int:
    #Calculates the current week of pregnancy based on the first day of the last menstrual period (LMP)."
    today = date.today()
    
    # Calculate the total duration in days since LMP
    duration = today - first_day_of_last_period
    total_days = duration.days
    
    # Calculate the week  
    current_week = (total_days // 7) + 1 
    
    return max(1, min(current_week, 42))

# REGISTRATION 
@router.post("/register", response_model=schemas.UserOut, status_code=status.HTTP_201_CREATED)
def register_user(
    user: schemas.UserCreate, 
    db: Session = Depends(get_db)
):
    # Check if email already exists
    existing_user = crud.get_user_by_email(db, email=user.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Calculate due date
    due_date_calc = user.due_date
    if due_date_calc is None:

        # Assuming first_day_of_last_period is a date object

        due_date_calc = user.first_day_of_last_period + timedelta(days=280)
    
    # Hashing password before saving
    hashed_password = get_password_hash(user.password)
    
    # new user model instance
    new_user = models.User(
        full_name=user.full_name,
        email=user.email,
        first_day_of_last_period=user.first_day_of_last_period,
        due_date=due_date_calc,
        password_hash=hashed_password,
        photo_url=user.photo_url
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


# LOGIN ENDPOINT 
@router.post("/token", response_model=schemas.Token)
def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(), 
    db: Session = Depends(get_db)
):
    # Find user by email
    user = crud.get_user_by_email(db, email=form_data.username)
    
    # Verify user exists and password is correct
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Create the JWT access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email}, 
        expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}


# PROFILE RETRIEVAL
@router.get(
    "/profile", 
    response_model=schemas.UserOut 
)
def read_users_profile(
    current_user_email: str = Depends(get_current_user_email), 
    db: Session = Depends(get_db)
):
   
    db_user = crud.get_user_by_email(db, email=current_user_email)
    
    if db_user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User profile not found in database.",
        )
    return db_user


#get pregnancy_week 
@router.get(
    "/pregnancy-week", 
    response_model=int, 
    summary="Get the current pregnancy week"
)
def get_current_pregnancy_week(
    current_user_email: str = Depends(get_current_user_email), 
    db: Session = Depends(get_db)
):
    # Retrieve the user profile
    db_user = crud.get_user_by_email(db, email=current_user_email)
    
    if db_user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User profile not found."
        )

    # Check if the required date is available
    if not db_user.first_day_of_last_period:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="First day of last period is not set for this user."
        )
    
    # Calculate and return the week
    current_week = calculate_pregnancy_week(db_user.first_day_of_last_period)
    return current_week

# PROFILE UPDATE 
@router.patch(
    "/profile", 
    response_model=schemas.UserOut 
)
def update_users_profile(
    user_update: schemas.UserUpdate,
    current_user_email: str = Depends(get_current_user_email), 
    db: Session = Depends(get_db)
):
    db_user = crud.get_user_by_email(db, email=current_user_email)
    
    if db_user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User profile not found."
        )

    # Converting Pydantic model to a dict
    update_data = user_update.model_dump(exclude_unset=True)
    
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields provided for update."
        )

    # Recalculate due_date if first_day_of_last_period is updated
    if 'first_day_of_last_period' in update_data and 'due_date' not in update_data:
        fldp = update_data['first_day_of_last_period']
        update_data['due_date'] = fldp + timedelta(days=280) if fldp else None
    
    updated_user = crud.update_user_profile(db, db_user, update_data)
    
    return updated_user


# Test endpoint 
@router.get("/test")
def test():
    return {"message": "User router is working with JWT and Email!"}