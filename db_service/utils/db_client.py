from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise ValueError("DATABASE_URL environment variable not set")
engine = create_engine(DATABASE_URL)#create engine to connect to db
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)#make session to db
Base = declarative_base()#base used to define models blueprint

def get_db():
    '''Gives a DB session for each request, and safely closes it after use.'''
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()