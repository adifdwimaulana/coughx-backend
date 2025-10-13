from pydantic import BaseModel, Field
from typing import Optional, Dict, Any

class UserHistory(BaseModel):
    id: str = Field(alias="_id")
    user_id: str
    label: str
    probability: float
    clinical_info: Dict[str, Any]
    summary: str
    address: Optional[str] = None
    nearest_primary_care: Optional[str] = Field(
        default=None,
        description="Nama faskes terdekat, mis. RS Medika BSD"
    )

    model_config = {
        "populate_by_name": True,
        "arbitrary_types_allowed": True
    }

class User(BaseModel):
    id: str = Field(alias="_id")
    name: str
    email: str
    role: str
