# utils/auth.py
from utils.db import get_db

def authenticate_user(username: str, password: str) -> bool:
    """Check MongoDB for matching username/email and password."""
    db = get_db()
    users = db["Users"]

    # Match either username OR email
    user = users.find_one({
        "$or": [
            {"username": username.strip().lower()},
            {"email": username.strip().lower()}
        ]
    })

    if user and user.get("password") == password:
        return True
    return False
