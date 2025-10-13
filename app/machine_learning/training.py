#!/usr/bin/env python3
"""
training.py — TB Classification Model using Clinical Data
----------------------------------------------------------
This script trains a model to classify TB+ / TB- based on clinical data only
(excluding demographics like sex, age, height, weight).
It outputs four pickle files:
- tb_clinical_model.pkl
- tb_scaler.pkl
- tb_encoders.pkl
- tb_num_cols.pkl
"""

import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, roc_auc_score, confusion_matrix
import joblib
import matplotlib.pyplot as plt
import seaborn as sns

# -----------------------------
# 1. Load and Inspect Data
# -----------------------------
print("📥 Loading dataset...")
# Get the directory where this script is located
script_dir = Path(__file__).parent
data_path = script_dir / "meta_info.csv"
clinical_df = pd.read_csv(data_path)
print("✅ Loaded data:", clinical_df.shape, "rows")

# -----------------------------
# 2. Preprocessing
# -----------------------------
print("🔧 Preprocessing...")

# Remove participant ID and demographics
drop_cols = [
    "participant",
    "sex",
    "age",
    "height",
    "weight",
    "tb_prior_Pul",
    "tb_prior_Extrapul",
    "tb_prior_Unknown",
]
clinical_df = clinical_df.drop(columns=drop_cols, errors="ignore")

# ✅ Convert 'Yes'/'No' strings to boolean True/False
bool_cols = [
    "tb_prior", "hemoptysis", "weight_loss",
    "smoke_lweek", "fever", "night_sweats"
]
for col in bool_cols:
    if col in clinical_df.columns:
        clinical_df[col] = clinical_df[col].astype(str).str.strip().str.lower()
        clinical_df[col] = clinical_df[col].map({"yes": True, "no": False, "true": True, "false": False})

# Identify categorical and numeric columns
cat_cols = clinical_df.select_dtypes("object").columns
num_cols = ["temperature", "heart_rate"]  # only these are normalized

# Fill missing numeric values
clinical_df[num_cols] = clinical_df[num_cols].fillna(clinical_df[num_cols].mean())

# Encode categorical columns
encoders = {}
for c in cat_cols:
    le = LabelEncoder()
    clinical_df[c] = le.fit_transform(clinical_df[c])
    encoders[c] = le

# -----------------------------
# 3. Train-Test Split (80/20)
# -----------------------------
X = clinical_df.drop(columns=["tb_status"])
y = clinical_df["tb_status"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42
)

# Normalize numeric columns
scaler = StandardScaler()
X_train[num_cols] = scaler.fit_transform(X_train[num_cols])
X_test[num_cols] = scaler.transform(X_test[num_cols])

# Save numeric column info
models_dir = script_dir / "models"
models_dir.mkdir(exist_ok=True)  # Create models directory if it doesn't exist
joblib.dump(num_cols, models_dir / "tb_num_cols.pkl")

# -----------------------------
# 4. Model Training
# -----------------------------
print("🚀 Starting model training...")
model = RandomForestClassifier(
    n_estimators=300, max_depth=10, random_state=42, n_jobs=-1, verbose=1
)
model.fit(X_train, y_train)
print("✅ Model training completed successfully!")

# -----------------------------
# 5. Evaluation
# -----------------------------
print("📊 Evaluating model...")
y_pred = model.predict(X_test)
y_pred_prob = model.predict_proba(X_test)[:, 1]

print(classification_report(y_test, y_pred))
print("ROC-AUC:", round(roc_auc_score(y_test, y_pred_prob), 4))

plt.figure(figsize=(6, 5))
sns.heatmap(confusion_matrix(y_test, y_pred), annot=True, fmt="d", cmap="Blues")
plt.title("Confusion Matrix")
plt.xlabel("Predicted")
plt.ylabel("Actual")
plt.tight_layout()
plt.savefig(script_dir / "confusion_matrix.png")
plt.close()

# Feature importance
importances = pd.Series(model.feature_importances_, index=X.columns).sort_values(
    ascending=False
)
plt.figure(figsize=(10, 6))
importances.head(15).plot(kind="bar")
plt.title("Top 15 Feature Importances")
plt.tight_layout()
plt.savefig(script_dir / "feature_importance.png")
plt.close()

# -----------------------------
# 6. Save Model, Scaler, Encoders
# -----------------------------
joblib.dump(model, models_dir / "tb_clinical_model.pkl")
joblib.dump(scaler, models_dir / "tb_scaler.pkl")
joblib.dump(encoders, models_dir / "tb_encoders.pkl")

print("✅ Saved pickle files:")
print("   - tb_clinical_model.pkl")
print("   - tb_scaler.pkl")
print("   - tb_encoders.pkl")
print("   - tb_num_cols.pkl")

print("🎉 Training completed successfully!")
