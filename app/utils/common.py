from bson import ObjectId
import numpy as np

from pydantic import BaseModel
from typing import List
from app.models.treatment import TreatmentHistory
from app.models.user import UserHistory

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


class PaginatedUserHistory(BaseModel):
    page: int
    limit: int
    total: int
    total_pages: int
    data: List[UserHistory]

class PaginateTreatmentHistory(BaseModel):
    page: int
    limit: int
    total: int
    total_pages: int
    data: List[TreatmentHistory]
