import uvicorn

from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging
import numpy as np
from tensorflow.keras.models import load_model
from pathlib import Path
from .models.inference import ClinicalInfo, InferenceResponse
from .models.user import UserHistory
from .utils.audio import inference_short_audio
import shutil
import json

from .services.user import save_user_history, get_user_history_by_user_id

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

inference_model = {}
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting application...")
    # Load Model and stats
    BASE_DIR = Path(__file__).parent
    ML_MODEL_DIR = BASE_DIR / "ml-models"
    cnn = load_model(f"{ML_MODEL_DIR}/cnn_coughx_v1.h5", compile=False)
    stats = np.load(f"{ML_MODEL_DIR}/cnn_coughx_v1_norm_stats.npz")

    inference_model["cnn"] = cnn
    inference_model["X_mean"] = stats["mean"]
    inference_model["X_std"] = stats["std"]
    logger.info("ML model successfully loaded")
    
    yield
    logger.info("Shutting down application")
    inference_model.clear()

app = FastAPI(lifespan=lifespan)

# Routes
@app.get("/health")
def health_check():
    return {"status": "UP"}

@app.post(path="/api/v1/screening", response_model=InferenceResponse)
def screening(file: UploadFile = File(...), data: str = Form(...)):
    if not file.filename.endswith(".wav"):
        return JSONResponse({"error": "Only .wav files allowed"}, status_code=400)

    try:
        clinical_data = json.loads(data)
        clinical_info = ClinicalInfo(**clinical_data)
    except (json.JSONDecodeError, ValueError) as e:
        return JSONResponse({"error": f"Invalid clinical data format: {str(e)}"}, status_code=400)

    # Save the uploaded file temporarily
    temp_audio_path = f"/tmp/{file.filename}"
    with open(temp_audio_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    probability, label = inference_short_audio(
        inference_model["cnn"],
        temp_audio_path,
        inference_model["X_mean"],
        inference_model["X_std"],
    )

    save_user_history(
        user_id='68eb4c1432b1d19f14ce5f47',
        label=label,
        probability=probability,
        clinical_info=clinical_info.dict()
    )

    return InferenceResponse(
        label=label,
        probability=probability,
        clinical_info=clinical_info
    )


@app.get("/api/v1/histories/{user_id}", response_model=list[UserHistory])
def get_user_history(user_id: str):
    history = get_user_history_by_user_id(user_id)
    if not history:
        raise HTTPException(status_code=404, detail="No history found for this user")
    return history

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
