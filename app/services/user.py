from pymongo import MongoClient
from fastapi import HTTPException, status
import os
from bson import ObjectId
import numpy as np
from datetime import datetime

from dotenv import load_dotenv
load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
print("MONGO_URI:", MONGO_URI)
client = MongoClient(MONGO_URI)
db = client["coughx-db"]

def login(email: str, password: str):
    user = db.users.find_one({"email": email, "password": password})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user

def to_serializable(obj):
    if isinstance(obj, ObjectId):
        return str(obj)
    if isinstance(obj, (np.float32, np.float64)):
        return float(obj)
    if isinstance(obj, (np.int32, np.int64)):
        return int(obj)
    if isinstance(obj, np.bool_):
        return bool(obj)
    if isinstance(obj, dict):
        return {k: to_serializable(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [to_serializable(v) for v in obj]
    return obj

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
