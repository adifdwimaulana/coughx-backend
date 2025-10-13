from fastapi import UploadFile, File, Form
import requests
from fastapi.responses import JSONResponse
import shutil
import json
import pandas as pd

from ..models.inference import ClinicalInfo, Inference
from ..utils.audio import inference_short_audio
from ..services.user import save_user_history
from ..machine_learning.inference import predict_tb_status

url = "https://coughx.monago.io/webhook/screening"
def get_recommendation_form_webhook(inference: Inference):
    headers = {
        "Content-Type": "application/json"
    }

    response = requests.post(url, json=inference.dict(), headers=headers)
    response.raise_for_status()

    return response.json()

def inference_symptoms():

    pass

def infer_symptoms(file: UploadFile = File(...), data: str = Form(...), inference_model: dict = {}):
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

    audio_prob, _ = inference_short_audio(
        inference_model["cnn"],
        temp_audio_path,
        inference_model["X_mean"],
        inference_model["X_std"],
    )

    anamnesis_data = {
        "reported_cough_dur": clinical_info.reported_cough_duration,
        "tb_prior": clinical_info.tb_prior,
        "hemoptysis": clinical_info.hemoptysis,
        "heart_rate": clinical_info.heart_rate,
        "temperature": clinical_info.temperature,
        "weight_loss": clinical_info.weight_loss,
        "smoke_lweek": clinical_info.smoke_lweek,
        "fever": clinical_info.fever,
        "night_sweats": clinical_info.night_sweat
    }

    anamnesis_prob, label = infer_anamnesis(anamnesis_data, inference_model)
    probability, label = combine_probabilities(anamnesis_prob, audio_prob)

    inference = Inference(
        label=label,
        probability=probability,
        clinical_info=clinical_info
    )
    recommendation = get_recommendation_form_webhook(inference)
    summary = recommendation.get("summary", "")

    save_user_history(
        user_id='68f11a3b32b1d19f14ce5f48',
        label=label,
        probability=probability,
        clinical_info=clinical_info.dict(),
        summary=summary
    )

    print("🔍 Anamnesis result:", {"label": label, "probability": round(float(anamnesis_prob), 4)})
    print("🔍 Audio result:", {"label": label, "probability": round(float(audio_prob), 4)})
    print("🔍 Inference result:", inference)

    inference.summary = summary
    return inference


def infer_anamnesis(data: dict, inference_model: dict = {}):
    df = pd.DataFrame([data])

    encoders = inference_model["encoders"]
    scaler = inference_model["scaler"]
    model = inference_model["model"]
    num_cols = inference_model["num_cols"]

    # Encode categorical fields
    for c, le in encoders.items():
        if c in df:
            df[c] = le.transform(df[c])

    # Normalize numeric fields
    df[num_cols] = scaler.transform(df[num_cols])

    prob = model.predict_proba(df)[:, 1][0]
    label = "TB+" if prob >= 0.5 else "TB-"

    return prob, label

def combine_probabilities(p_clinical, p_audio, w_clinical=0.7, w_audio=0.3):
    p_final = w_clinical * p_clinical + w_audio * p_audio
    label = "TB+" if p_final >= 0.5 else "TB-"
    return p_final, label
