from pydantic import BaseModel, Field

class UserHistory(BaseModel):
    id: str = Field(alias="_id")
    user_id: str
    label: str
    probability: float
    clinical_info: dict
    summary: str

class User(BaseModel):
    id: str = Field(alias="_id")
    name: str
    email: str
    role: str
