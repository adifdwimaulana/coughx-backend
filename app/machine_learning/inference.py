#!/usr/bin/env python3
"""
inference.py — TB Classification Inference
------------------------------------------
Loads trained model, encoders, and scaler to predict TB status (TB+/TB-)
based on clinical data (without demographics).
"""

import pandas as pd
import joblib
from pathlib import Path

# -----------------------------
# Load Pretrained Artifacts
# -----------------------------
print("🔄 Loading model and preprocessors...")
# Get the models directory path
models_dir = Path(__file__).parent / "models"
model = joblib.load(models_dir / "tb_clinical_model.pkl")
scaler = joblib.load(models_dir / "tb_scaler.pkl")
encoders = joblib.load(models_dir / "tb_encoders.pkl")
num_cols = joblib.load(models_dir / "tb_num_cols.pkl")
print("✅ Model, scaler, and encoders loaded successfully!")

# -----------------------------
# Prediction Function
# -----------------------------
def predict_tb_status(new_data: dict):
    """
    Predict TB status from a patient's clinical information.
    Args:
        new_data (dict): patient clinical data
    Returns:
        dict: {'prediction': 'TB+' or 'TB-', 'probability': float}
    """
    df = pd.DataFrame([new_data])

    # Encode categorical fields
    for c, le in encoders.items():
        if c in df:
            df[c] = le.transform(df[c])

    # Normalize numeric fields
    df[num_cols] = scaler.transform(df[num_cols])

    prob = model.predict_proba(df)[:, 1][0]
    label = "TB+" if prob >= 0.5 else "TB-"

    return prob, label


# -----------------------------
# Example Inference
# -----------------------------
if __name__ == "__main__":
    sample = {
        "reported_cough_dur": 45,
        "tb_prior": False,
        "hemoptysis": False,
        "heart_rate": 92,
        "temperature": 37.5,
        "weight_loss": True,
        "smoke_lweek": False,
        "fever": True,
        "night_sweats": True
    }

    print("🩺 Running inference on sample data...")
    result = predict_tb_status(sample)
    print("🔍 Inference result:", result)
