# utils/db.py
from pymongo import MongoClient
import os

def get_db():
    """Connect to MongoDB and return database object."""
    # You can move this to .env later
    client = MongoClient("mongodb://localhost:27017/")
    db = client["SDT_DB"]
    return db
