from pathlib import Path
import joblib
from tensorflow.keras.models import load_model
import numpy as np

models_dir = Path(__file__).parent / "models"
model = joblib.load(models_dir / "tb_clinical_model.pkl")
scaler = joblib.load(models_dir / "tb_scaler.pkl")
encoders = joblib.load(models_dir / "tb_encoders.pkl")
num_cols = joblib.load(models_dir / "tb_num_cols.pkl")
cnn = load_model(f"{models_dir}/cnn_coughx_v1.h5", compile=False)
stats = np.load(f"{models_dir}/cnn_coughx_v1_norm_stats.npz")
X_mean = stats["mean"]
X_std = stats["std"]