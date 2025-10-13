from bson import ObjectId
from fastapi import HTTPException, status

from ..models.treatment import TreatmentHistory, Medication, ProgressNote
from ..models.common import MessageResponse

from ..utils.db import db
from ..utils.common import to_serializable
import logging
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

def get_treatment_history_by_user_id(user_id: str) -> list:
    try:
        object_id = ObjectId(user_id)
    except Exception:
        logger.warning(f"Invalid ObjectId format: {user_id}")
        raise HTTPException(status_code=400, detail="Invalid user ID format")

    # Fetch user info
    user_info = db.users.find_one({"_id": object_id})
    logger.info(f"Fetched user info: {user_info}")

    if not user_info:
        raise HTTPException(status_code=404, detail="User not found")

    user_name = user_info.get("name")
    logger.info(f"User name resolved: {user_name}")

    # Fetch treatment histories (convert to list)
    treatment_histories = list(db.treatment_history.find({"user_id": user_id}))
    logger.info(f"Fetched {len(treatment_histories)} treatment histories for {user_name}")

    if not treatment_histories:
        raise HTTPException(status_code=404, detail="No treatment history found for the user")

    results = []
    for t in treatment_histories:
        history_data = to_serializable(t)
        history_data["user_name"] = user_name or "Unknown"
        results.append(history_data)

    logger.info(f"Returning treatment history: {results}")
    return results

def save_treatment_history(treatment_history: TreatmentHistory):
    treatment_history_dict = treatment_history.dict()
    treatment_history_dict['status'] = 'waiting_for_treatment'
    db.treatment_history.insert_one(treatment_history_dict)
    return MessageResponse(message=f"Treatment history saved")

def update_treatment_history(treatment_id: str, treatment_history: TreatmentHistory):
    treatment_history_dict = treatment_history.dict()

    existing_history = db.treatment_history.find_one({"_id": treatment_id})
    if not existing_history:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Treatment history not found"
        )
    treatment_history_dict['status'] = 'under_treatment'
    db.treatment_history.update_one({"_id": treatment_id}, {"$set": treatment_history_dict})
    return MessageResponse(message=f"Treatment history updated")
