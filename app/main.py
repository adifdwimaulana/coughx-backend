import uvicorn
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.encoders import jsonable_encoder
from contextlib import asynccontextmanager

from app.machine_learning.inference_model import model, scaler, encoders, num_cols, cnn, X_mean, X_std

from app.routers.user import router as user_router
from app.routers.treatment import router as treatment_router
from app.routers.screening import router as screening_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

API_PREFIX = "/api/v1"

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

app.router.include_router(user_router, prefix=API_PREFIX)
app.router.include_router(treatment_router, prefix=API_PREFIX)
app.router.include_router(screening_router, prefix=API_PREFIX)


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
