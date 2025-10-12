from pymongo import MongoClient
from fastapi import HTTPException, status
from datetime import datetime

from ..utils.db import db
from ..utils.common import to_serializable

def login(email: str, password: str):
    user = db.users.find_one({"email": email, "password": password})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user

def get_all_user():
    users = list(db.users.find())
    return [to_serializable(user) for user in users]

# ✅ database access
def get_user_history_by_user_id(user_id: str):
    history = list(db.history.find({"user_id": user_id}))
    # convert BSON/NumPy to clean Python types
    return [to_serializable(item) for item in history]

def save_user_history(user_id: str, label: str, probability: float, clinical_info: dict, summary: str = ""):
    if hasattr(probability, "item"):
        probability = probability.item()

    history_record = {
        "user_id": user_id,
        "label": label,
        "probability": float(probability),
        "clinical_info": clinical_info,
        "summary": summary,
        "created_at": datetime.utcnow()
    }

    result = db.history.insert_one(history_record)
    return str(result.inserted_id)
