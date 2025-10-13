from enum import Enum
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime, timedelta
from .inference import Inference

class TreatmentStatus(str, Enum):
    waiting_for_treatment = "waiting_for_treatment"  # belum mulai pengobatan
    in_treatment = "in_treatment"                    # sedang dalam pengobatan
    completed = "completed"                          # pengobatan selesai / sembuh

class Medication(BaseModel):
    name: str
    dosage: str
    frequency: str
    duration_days: int = Field(..., gt=0)
    start_date: datetime
    end_date: Optional[datetime] = None
    estimated_cost: Optional[float] = None
    notes: Optional[str] = None

    def compute_end_date(self):
        if not self.end_date:
            self.end_date = self.start_date + timedelta(days=self.duration_days)
        return self


class ProgressNote(BaseModel):
    date: datetime
    note: str


class TreatmentHistory(BaseModel):
    id: Optional[str] = Field(default=None, alias="_id")
    user_id: Optional[str] = None  # <— ubah ini
    user_name: Optional[str] = None
    status: TreatmentStatus = TreatmentStatus.waiting_for_treatment  # ✅ default enum
    screening_result: Optional[Inference] = None
    medications: List[Medication] = Field(default_factory=list)
    progress_notes: List[ProgressNote] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    def compute_medication_end_dates(self):
        for med in self.medications:
            med.compute_end_date()
        return self

class TreatmentHistoryUpdate(BaseModel):
    status: Optional[TreatmentStatus] = None
    medications: Optional[List[Medication]] = None
    progress_notes: Optional[List[ProgressNote]] = None
    updated_at: datetime = Field(default_factory=datetime.utcnow)