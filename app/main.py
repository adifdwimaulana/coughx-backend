import uvicorn

from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from contextlib import asynccontextmanager
import logging
import numpy as np
from tensorflow.keras.models import load_model
from pathlib import Path
from .models.inference import Inference
from .models.user import UserHistory, User
from .models.treatment import TreatmentHistory
from .models.common import MessageResponse

from .services.user import get_user_history_by_user_id, get_all_user
from .services.inference import infer_symptoms
from .services.treatment import get_treatment_history_by_user_id, save_treatment_history, update_treatment_history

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

# Inference
@app.post(path="/api/v1/screening", response_model=Inference)
def screening(file: UploadFile = File(...), data: str = Form(...)):
    return infer_symptoms(file=file, data=data, inference_model=inference_model)


# Patient
@app.get("/api/v1/users", response_model=list[User])
def get_all_users():
    users = get_all_user()
    if not users:
        raise HTTPException(status_code=404, detail="No users found")
    return users

@app.get("/api/v1/histories/{user_id}", response_model=list[UserHistory])
def get_user_history(user_id: str):
    history = get_user_history_by_user_id(user_id)
    if not history:
        raise HTTPException(status_code=404, detail="No history found for this user")
    return history


# Patient Treatment History
@app.get("/api/v1/treatments/{user_id}", response_model=list[TreatmentHistory])
def get_user_treatment_history(user_id: str):
    history = get_treatment_history_by_user_id(user_id)
    if not history:
        raise HTTPException(status_code=404, detail="No history found for this user")
    return history

@app.post("/api/v1/treatments", response_model=MessageResponse)
def create_treatment_history(treatment_history: TreatmentHistory):
    return save_treatment_history(treatment_history)

@app.put("/api/v1/treatments/{treatment_id}", response_model=MessageResponse)
def modify_treatment_history(treatment_id: str, treatment_history: TreatmentHistory):
    return update_treatment_history(treatment_id, treatment_history)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
