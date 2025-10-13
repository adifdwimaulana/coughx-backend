from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from .inference import Inference

class Medication(BaseModel):
    name: str
    dosage: str
    frequency: str
    start_date: datetime

class ProgressNote(BaseModel):
    date: datetime
    note: str

class TreatmentHistory(BaseModel):
    id: Optional[str] = Field(default=None, alias="_id")
    user_id: str
    user_name: Optional[str] = None  # ⬅️ tambahin ini
    status: Optional[str] = None
    screening_result: Optional[Inference] = None
    medications: Optional[list[Medication]] = []
    progress_notes: Optional[list[ProgressNote]] = []
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
