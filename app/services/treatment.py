import datetime
from bson import ObjectId
from fastapi import HTTPException, status

from ..models.treatment import TreatmentHistory, Medication, ProgressNote, TreatmentHistoryUpdate
from ..models.common import MessageResponse

from ..utils.db import db
from ..utils.common import to_serializable
import logging
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


def get_all_treatment_histories(page: int = 1, limit: int = 10):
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
                    {"$addFields": {"id_str": {"$toString": "$_id"}}},
                    {"$match": {"$expr": {"$eq": ["$id_str", "$$uid"]}}},
                    {"$project": {"name": 1, "nearest_primary_care": 1, "location": 1}}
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

    results = list(db.treatment_histories.aggregate(pipeline))
    total = db.treatment_histories.count_documents({})

    for d in results:
        d["_id"] = str(d["_id"])
        d["user_id"] = str(d["user_id"])

    return {
        "page": page,
        "limit": limit,
        "total": total,
        "total_pages": (total + limit - 1) // limit,
        "data": results
    }

def get_treatment_history_by_user_id(user_id: str) -> list:
    # validasi ObjectId
    try:
        object_id = ObjectId(user_id)
    except Exception:
        logger.warning(f"Invalid ObjectId format: {user_id}")
        raise HTTPException(status_code=400, detail="Invalid user ID format")

    # ambil data user
    user_info = db.users.find_one({"_id": object_id})
    logger.info(f"Fetched user info: {user_info}")

    if not user_info:
        raise HTTPException(status_code=404, detail="User not found")

    user_name = user_info.get("name", "Unknown")
    nearest_primary_care = user_info.get("nearest_primary_care", None)
    location = user_info.get("location", None)

    # ambil treatment histories
    # coba cari berdasarkan ObjectId DAN fallback ke string
    treatment_histories = list(
        db.treatment_histories.find({
            "$or": [
                {"user_id": object_id},
                {"user_id": user_id}
            ]
        })
    )

    if not treatment_histories:
        raise HTTPException(status_code=404, detail="No treatment history found for the user")

    # format hasil
    results = []
    for treatment_history in treatment_histories:
        history_data = to_serializable(treatment_history)
        history_data["user_name"] = user_name
        history_data["nearest_primary_care"] = nearest_primary_care
        history_data["location"] = location
        results.append(history_data)

    return results

def save_treatment_history(treatment_history: TreatmentHistory):
    treatment_history_dict = treatment_history.dict()
    treatment_history_dict['status'] = 'waiting_for_treatment'
    db.treatment_histories.insert_one(treatment_history_dict)
    return MessageResponse(message=f"Treatment history saved")

def update_treatment_history(treatment_id: str, treatment_history: TreatmentHistoryUpdate):
    treatment_history_dict = treatment_history.dict(exclude_unset=True)

    # ✅ convert string ke ObjectId
    existing_history = db.treatment_histories.find_one({"_id": ObjectId(treatment_id)})
    if not existing_history:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Treatment history not found"
        )

    # set status & updated_at
    treatment_history_dict["status"] = "under_treatment"

    # ✅ update pakai ObjectId juga
    db.treatment_histories.update_one(
        {"_id": ObjectId(treatment_id)},
        {"$set": treatment_history_dict}
    )

    return {"message": "Treatment history updated successfully"}