from fastapi import APIRouter, HTTPException, Query

from app.models.treatment import TreatmentHistory, TreatmentHistoryUpdate
from app.models.common import PaginateTreatmentHistory, MessageResponse
from app.services.treatment import generate_treatment_heatmap_points, get_all_treatment_histories, get_treatment_history_by_user_id, save_treatment_history, update_treatment_history

router = APIRouter(
    prefix="/treatments",
    tags=["treatments"],
)

@router.get("/{user_id}", response_model=list[TreatmentHistory])
def get_user_treatment_history(user_id: str):
    history = get_treatment_history_by_user_id(user_id)
    if not history:
        raise HTTPException(status_code=404, detail="No history found for this user")
    return history

@router.get("/", response_model=PaginateTreatmentHistory)
def get_all_treatments(page: int = 1, limit: int = 10):
    return get_all_treatment_histories(page, limit)

@router.post("/", response_model=MessageResponse)
def create_treatment_history(treatment_history: TreatmentHistory):
    return save_treatment_history(treatment_history)

@router.put("/{treatment_id}", response_model=MessageResponse)
def modify_treatment_history(treatment_id: str, treatment_history: TreatmentHistoryUpdate):
    return update_treatment_history(treatment_id, treatment_history)

@router.get("/heat-maps")
def get_heatmap_points(limit: int = Query(1000, ge=1, le=5000)):
    """
    Generate heatmap points from treatment histories
    """
    return generate_treatment_heatmap_points(limit=limit)
