import firebase_admin
from firebase_admin import credentials,auth
import os 
from dotenv import load_dotenv

load_dotenv()

# Load Firebase credentials

firebase_credentials_path= os.getenv("FIREBASE_CREDENTIALS")

# Prevent multiple initializations
if not firebase_admin._apps:
  cred = credentials.Certificate(firebase_credentials_path)
  firebase_admin.initialize_app(cred)

auth=firebase_admin.auth