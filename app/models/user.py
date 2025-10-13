from pydantic import BaseModel, Field
from typing import Optional, Dict, Any

class UserHistory(BaseModel):
    id: str = Field(alias="_id")
    user_id: str
    label: str
    probability: float
    clinical_info: Dict[str, Any]
    summary: str
    user_name: Optional[str] = None
    nearest_primary_care: Optional[str] = Field(
        default=None,
        description="Nama faskes terdekat, mis. RS Medika BSD"
    )
    # ✅ Ganti address jadi location dict
    location: Optional[Dict[str, Optional[str]]] = Field(
        default=None,
        description="Informasi lokasi user: address, city, province"
    )

    # biar gak error walau ada extra field
    model_config = {
        "populate_by_name": True,
        "arbitrary_types_allowed": True,
        "extra": "ignore"
    }

class User(BaseModel):
    id: str = Field(alias="_id")
    name: str
    email: str
    role: str
