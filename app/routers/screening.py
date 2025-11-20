from fastapi import APIRouter, UploadFile, File, Form

from app.machine_learning import inference_model
from app.models.inference import Inference
from app.services.inference import infer_symptoms

router = APIRouter(
    prefix="/screening",
    tags=["screening"],
)

@router.post("/", response_model=Inference)
def screening(file: UploadFile = File(...), data: str = Form(...)):
    return infer_symptoms(file=file, data=data, inference_model=inference_model)
