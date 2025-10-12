from pydantic import BaseModel

class ClinicalInfo(BaseModel):
    hiv_positive: bool
    hiv_unknown: bool
    fever: bool
    temperature: float
    heart_rate: int
    weight_loss: bool
    night_sweat: bool
    hemoptysis: bool
    reported_cough_duration: float

class InferenceResponse(BaseModel):
    label: str
    probability: float
    clinical_info: ClinicalInfo
    summary: str | None = None
