from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from ..utils.security import SECRET_KEY, ALGORITHM 

# This defines where the client should send the login request to get a token.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="users/token") 

def get_current_user_email(token: str = Depends(oauth2_scheme)) -> str:
   
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        # Decode the token using the secret key and algorithm
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        
        # The 'sub' claim holds the email (set in security.py)
        email: str = payload.get("sub")
        
        if email is None:
            raise credentials_exception
            
    except JWTError:
        # Raised if the token is expired, invalid, or tampered with
        raise credentials_exception
        
    return email

    