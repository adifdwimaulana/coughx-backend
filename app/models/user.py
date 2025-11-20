from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime
from enum import Enum

class UserRole(str, Enum):
    PATIENT = "PATIENT"
    DOCTOR = "DOCTOR"
    NURSE = "NURSE"
    COMMUNITY = "COMMUNITY"

class Location(BaseModel):
    address: Optional[str] = None
    city: Optional[str] = None
    province: Optional[str] = None
    district: Optional[str] = None          # 🆕 optional
    region: Optional[str] = None            # 🆕 optional
    postal_code: Optional[str] = None       # 🆕 optional
    lat: Optional[float] = None
    lng: Optional[float] = None


class User(BaseModel):
    id: str = Field(alias="_id")
    name: str
    email: str
    role: UserRole
    age: Optional[int] = None               # 🆕 optional
    gender: Optional[str] = None            # 🆕 optional
    nearest_primary_care: Optional[str] = None
    created_at: Optional[datetime] = None   # 🆕 optional
    updated_at: Optional[datetime] = None   # 🆕 optional
    location: Optional[Location] = None


class UserHistory(BaseModel):
    id: str = Field(alias="_id")
    user_id: str
    label: str
    probability: float
    hiv_status: Optional[str] = Field(default="unknown")   # 🆕 optional
    treatment_status: Optional[str] = None                 # 🆕 optional
    clinical_info: Dict[str, Any]
    summary: str
    user_name: Optional[str] = None
    nearest_primary_care: Optional[str] = Field(
        default=None,
        description="Nama faskes terdekat, mis. RS Medika BSD"
    )
    location: Optional[Location] = None
    created_at: Optional[datetime] = Field(default_factory=datetime.utcnow)  # 🆕 optional

    model_config = {
        "populate_by_name": True,
        "arbitrary_types_allowed": True,
        "extra": "ignore"
    }
