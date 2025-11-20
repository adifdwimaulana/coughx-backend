from pydantic import BaseModel
from typing import List

from app.models.treatment import TreatmentHistory
from app.models.user import UserHistory

class MessageResponse(BaseModel):
    message: str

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
