from pydantic import BaseModel

class UserHistory(BaseModel):
    user_id: str
    label: str
    probability: float
    clinical_info: dict
    summary: str

class User(BaseModel):
    _id: str
    name: str
    email: str
    role: str
