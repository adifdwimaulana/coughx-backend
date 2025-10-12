from fastapi import HTTPException, status

from ..models.treatment import TreatmentHistory, Medication, ProgressNote
from ..models.common import MessageResponse

from ..utils.db import db
from ..utils.common import to_serializable

def get_treatment_history_by_user_id(user_id: str) -> list[TreatmentHistory]:
    treatment_histories = db.treatment_history.find({"user_id": user_id})

    if not treatment_histories:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No treatment history found for the user"
        )

    # Placeholder: Fetch treatment history from the database
    return [to_serializable(treatment_history) for treatment_history in treatment_histories]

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
