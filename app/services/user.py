from fastapi.encoders import jsonable_encoder
from pymongo import MongoClient
from fastapi import HTTPException, status
from datetime import datetime

from app.models.user import Location, UserHistory


from ..utils.db import db
from ..utils.common import to_serializable
from bson import ObjectId

import logging
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

def to_serializable(doc):
    """convert ObjectId and datetime to JSON-friendly"""
    if not doc:
        return doc
    if isinstance(doc, list):
        return [to_serializable(d) for d in doc]
    if isinstance(doc, dict):
        for k, v in doc.items():
            if isinstance(v, ObjectId):
                doc[k] = str(v)
            elif isinstance(v, (list, dict)):
                doc[k] = to_serializable(v)
        return doc
    return doc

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
    user_info = db.users.find_one({"_id": ObjectId(user_id)})
    if not user_info:
        raise HTTPException(status_code=404, detail="User not found")

    user_name = user_info.get("name", "Unknown")
    nearest_primary_care = user_info.get("nearest_primary_care", "Unknown")
    loc = user_info.get("location") or {}

    lat = loc.get("lat")
    lng = loc.get("lng")

    # ambil semua history user
    history_docs = list(db.history.find({"user_id": str(user_id)}))
    if not history_docs:
        raise HTTPException(status_code=404, detail="No history found for this user")

    results = []
    for h in history_docs:
        doc = to_serializable(h)

        # convert location ke model Location
        doc["location"] = Location(
            address=loc.get("address", "Unknown"),
            city=loc.get("city", "Unknown"),
            province=loc.get("province", "Unknown"),
            lat=float(lat) if lat is not None else None,
            lng=float(lng) if lng is not None else None
        )

        doc["user_name"] = user_name
        doc["nearest_primary_care"] = nearest_primary_care

        # cast jadi model UserHistory biar FastAPI validasi pass
        results.append(UserHistory(**doc))

    logger.info(f"Fetched {len(results)} histories for {user_name}")
    return results

def get_user_profile_by_id(user_id: str):
    # find user
    try:
        object_id = ObjectId(user_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid user ID format")

    user = db.users.find_one({"_id": object_id})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # find histories (handle both str/ObjectId user_id)
    histories = list(
        db.history.find({
            "$or": [
                {"user_id": user_id},
                {"user_id": object_id}
            ]
        }).sort("created_at", -1)
    )

    # ✅ Convert semua ObjectId → str
    user = to_serializable(user)
    histories = to_serializable(histories)

    return {
        "user": user,
        "histories": histories
    }
    
def get_all_user_histories(page: int = 1, limit: int = 10):
    skip = (page - 1) * limit

    pipeline = [
        {"$sort": {"_id": -1}},
        {"$skip": skip},
        {"$limit": limit},
        {
            "$lookup": {
                "from": "users",
                "localField": "user_id",
                "foreignField": "_id",
                "as": "user_info"
            }
        },
        {
            "$addFields": {
                "user_name": {"$arrayElemAt": ["$user_info.name", 0]},
                "nearest_primary_care": {"$arrayElemAt": ["$user_info.nearest_primary_care", 0]},
                "location": {"$arrayElemAt": ["$user_info.location", 0]}
            }
        },
        {"$project": {"user_info": 0}}
    ]

    results = list(db.history.aggregate(pipeline))
    total = db.history.count_documents({})

    for d in results:
        d["_id"] = str(d["_id"])

    return {
        "page": page,
        "limit": limit,
        "total": total,
        "total_pages": (total + limit - 1) // limit,
        "data": results
    }


def get_all_user_histories(page: int = 1, limit: int = 10):
    skip = (page - 1) * limit

    pipeline = [
        {"$sort": {"_id": -1}},
        {"$skip": skip},
        {"$limit": limit},
        {
            "$lookup": {
                "from": "users",
                "let": {"uid": "$user_id"},
                "pipeline": [
                    {
                        "$match": {
                            "$expr": {
                                "$eq": [{"$toString": "$_id"}, "$$uid"]
                            }
                        }
                    },
                    {
                        "$project": {
                            "name": 1,
                            "nearest_primary_care": 1,
                            "location": 1
                        }
                    }
                ],
                "as": "user_info"
            }
        },
        {
            "$addFields": {
                "user_name": {"$arrayElemAt": ["$user_info.name", 0]},
                "nearest_primary_care": {"$arrayElemAt": ["$user_info.nearest_primary_care", 0]},
                "location": {"$arrayElemAt": ["$user_info.location", 0]}
            }
        },
        {"$project": {"user_info": 0}}
    ]

    results = list(db.history.aggregate(pipeline))
    total = db.history.count_documents({})

    # Convert ObjectId ke string biar JSON-serializable
    for d in results:
        d["_id"] = str(d["_id"])
        d["user_id"] = str(d["user_id"])
        # handle nested ObjectId di location kalau ada
        if "location" in d and isinstance(d["location"], dict):
            d["location"]["lat"] = float(d["location"].get("lat", 0))
            d["location"]["lng"] = float(d["location"].get("lng", 0))

    return {
        "page": page,
        "limit": limit,
        "total": total,
        "total_pages": (total + limit - 1) // limit,
        "data": results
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
