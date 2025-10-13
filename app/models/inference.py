from pydantic import BaseModel

class ClinicalInfo(BaseModel):
    fever: bool
    temperature: float
    heart_rate: int
    weight_loss: bool
    night_sweat: bool
    hemoptysis: bool
    reported_cough_duration: float
    smoke_lweek: bool
    tb_prior: bool


class Inference(BaseModel):
    label: str
    probability: float
    clinical_info: ClinicalInfo
    summary: str | None = None
