from pymongo import MongoClient
from fastapi import HTTPException, status
from datetime import datetime

from ..utils.db import db
from ..utils.common import to_serializable
from bson import ObjectId
from fastapi.encoders import jsonable_encoder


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

def get_user_profile_by_id(user_id: str):
    user = db.users.find_one({"_id": ObjectId(user_id)})
    if not user:
        return None

    histories = list(db.user_histories.find({"user_id": user_id}).sort("created_at", -1))

    # clean up ObjectId
    user["_id"] = str(user["_id"])
    for h in histories:
        h["_id"] = str(h["_id"])

    return jsonable_encoder({
        "user": user,
        "histories": histories
    })

def get_all_user_histories(page: int = 1, limit: int = 10):
    skip = (page - 1) * limit
    cursor = db.user_histories.find().skip(skip).limit(limit)
    total = db.user_histories.count_documents({})
    data = list(cursor)

    # convert ObjectId -> str biar gak error di pydantic
    for d in data:
        if isinstance(d["_id"], ObjectId):
            d["_id"] = str(d["_id"])

    return {
        "page": page,
        "limit": limit,
        "total": total,
        "total_pages": (total + limit - 1) // limit,
        "data": data
    }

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
