from bson import ObjectId
import uvicorn

from fastapi import FastAPI, HTTPException, Query, UploadFile, File, Form
from contextlib import asynccontextmanager
import logging
import numpy as np
from app.utils import db
from app.utils.common import PaginateTreatmentHistory, PaginatedUserHistory
from tensorflow.keras.models import load_model
from pathlib import Path
from .models.agent import AgentProfile, AgentRegistry
from .models.inference import Inference
from .models.user import UserHistory, User
from .models.treatment import TreatmentHistory, TreatmentHistoryUpdate
from .models.common import MessageResponse
from fastapi.middleware.cors import CORSMiddleware
from typing import Any
from fastapi.encoders import jsonable_encoder

from .services.user import get_all_user_histories, get_user_history_by_user_id, get_all_user, get_user_profile_by_id
from .services.inference import infer_symptoms
from .services.treatment import generate_treatment_heatmap_points, get_all_treatment_histories, get_treatment_history_by_user_id, save_treatment_history, update_treatment_history
from .services.agent import get_agent_by_type, get_agent_registry, list_agents

from .machine_learning.inference_model import model, scaler, encoders, num_cols, cnn, X_mean, X_std

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


inference_model = {}
@asynccontextmanager
async def lifespan(app: FastAPI):  # pyright: ignore[reportUnusedParameter]
    logger.info("Starting application...")
    # Load Model and stats
    inference_model["cnn"] = cnn
    inference_model["X_mean"] = X_mean
    inference_model["X_std"] = X_std
    inference_model["model"] = model
    inference_model["scaler"] = scaler
    inference_model["encoders"] = encoders
    inference_model["num_cols"] = num_cols
    logger.info("ML model successfully loaded")
    
    yield
    logger.info("Shutting down application")
    inference_model.clear()

app = FastAPI(lifespan=lifespan)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # izinkan semua domain
    allow_credentials=True,
    allow_methods=["*"],  # izinkan semua method
    allow_headers=["*"],  # izinkan semua header
)

# Routes
@app.get("/health")
def health_check():
    return {"status": "UP"}

# Agents


@app.get("/api/v1/agents", response_model=list[AgentProfile])
def get_agents():
    agents = list_agents()
    if not agents:
        raise HTTPException(status_code=404, detail="No agents configured")
    return agents


@app.get("/api/v1/agents/{agent_type}", response_model=AgentProfile)
def get_agent(agent_type: str):
    agent = get_agent_by_type(agent_type)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    return agent


@app.get("/api/v1/agents/registry", response_model=AgentRegistry)
def get_agent_registry_payload():
    registry = get_agent_registry()
    if not registry.agents:
        raise HTTPException(status_code=404, detail="No agents configured")
    return registry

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

@app.get("/api/v1/histories", response_model=PaginatedUserHistory)
def get_all_histories():
    histories = get_all_user_histories()
    if not histories:
        raise HTTPException(status_code=404, detail="No histories found")
    return histories

# Patient Treatment History
@app.get("/api/v1/treatments/{user_id}", response_model=list[TreatmentHistory])
def get_user_treatment_history(user_id: str):
    history = get_treatment_history_by_user_id(user_id)
    if not history:
        raise HTTPException(status_code=404, detail="No history found for this user")
    return history

@app.get("/api/v1/treatments", response_model=PaginateTreatmentHistory)
def get_all_treatments(page: int = 1, limit: int = 10):
    return get_all_treatment_histories(page, limit)

@app.post("/api/v1/treatments", response_model=MessageResponse)
def create_treatment_history(treatment_history: TreatmentHistory):
    return save_treatment_history(treatment_history)

@app.put("/api/v1/treatments/{treatment_id}", response_model=MessageResponse)
def modify_treatment_history(treatment_id: str, treatment_history: TreatmentHistoryUpdate):
    return update_treatment_history(treatment_id, treatment_history)

@app.get("/api/v1/profile/{user_id}")
def get_user_profile(user_id: str):
    profile = get_user_profile_by_id(user_id)
    if not profile:
        raise HTTPException(status_code=404, detail="User not found")
    return profile

@app.get("/heat-maps")
def get_heatmap_points(limit: int = Query(1000, ge=1, le=5000)):
    """
    Generate heatmap points from treatment histories
    """
    return generate_treatment_heatmap_points(limit=limit)


@app.options("/{rest_of_path:path}")
async def preflight_handler():
    return {"status": "ok"}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
