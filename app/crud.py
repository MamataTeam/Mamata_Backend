from sqlalchemy.orm import Session
from . import models
from typing import Dict, Any

# Function to get a user by email
def get_user_by_email(db: Session, email: str):
    """Retrieves a user object by email."""
    return db.query(models.User).filter(
        models.User.email == email
    ).first()

def update_user_profile(
        db:Session,
        db_user:models.User,
        updates:Dict[str,Any]
):
    for key,value in updates.items():
        setattr(db_user,key,value)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user