from fastapi import UploadFile, File, Form
import requests
from fastapi.responses import JSONResponse
import shutil
import json

from ..models.inference import ClinicalInfo, InferenceResponse
from ..utils.audio import inference_short_audio
from ..services.user import save_user_history

url = "https://coughx.monago.io/webhook/screening"
def get_recommendation_form_webhook(inference: InferenceResponse):
    headers = {
        "Content-Type": "application/json"
    }

    response = requests.post(url, json=inference.dict(), headers=headers)
    response.raise_for_status()

    return response.json()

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

    probability, label = inference_short_audio(
        inference_model["cnn"],
        temp_audio_path,
        inference_model["X_mean"],
        inference_model["X_std"],
    )

    inference = InferenceResponse(
        label=label,
        probability=probability,
        clinical_info=clinical_info
    )
    recommendation = get_recommendation_form_webhook(inference)
    summary = recommendation.get("summary", "")

    print("Recommendation from webhook:", recommendation)
    print("Summary:", summary)

    save_user_history(
        user_id='68eb4c1432b1d19f14ce5f47',
        label=label,
        probability=probability,
        clinical_info=clinical_info.dict(),
        summary=summary
    )

    inference.summary = summary
    return inference
