from pydantic import BaseModel,Field
from typing import Optional
from datetime import date,datetime

class UserCreate(BaseModel):
  full_name:str=Field(...,max_length=100)
  email:str=Field(...,max_length=100)
  first_day_of_last_period: date
  due_date: Optional[date]=None
  password:str=Field(...,min_length=6)
  photo_url: str|None = None 

class UserLogin(BaseModel):
  email:str
  password:str

class UserUpdate(BaseModel):
  full_name: Optional[str] = None
  address: Optional[str] = None
  latitude: Optional[float] = None
  longitude: Optional[float] = None
  first_day_of_last_period: Optional[date] = None
  due_date: Optional[date] = None
  photo_url: Optional[str] = None

class UserOut(BaseModel):
  id:int
  full_name:str
  email:str
  first_day_of_last_period:date
  due_date:Optional[date]=None
  photo_url: str|None = None 
  created_at: Optional[datetime]
  updated_at: Optional[datetime] 
  address: Optional[str] = None
  latitude: Optional[float] = None
  longitude: Optional[float] = None

  class Config:
     from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None