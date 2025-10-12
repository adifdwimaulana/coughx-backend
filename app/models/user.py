from pydantic import BaseModel

class UserHistory(BaseModel):
    user_id: str
    label: str
    probability: float
    clinical_info: dict