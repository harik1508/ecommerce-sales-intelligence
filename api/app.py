from fastapi import FastAPI
from pydantic import BaseModel
import joblib
import numpy as np
import pandas as pd

app = FastAPI(
    title="Customer Churn Prediction API",
    description="Predicts whether an e-commerce customer will churn",
    version="1.0"
)

# load model and feature list
model    = joblib.load("C:/ecommerce_project/models/churn_model_v2.pkl")
features = joblib.load("C:/ecommerce_project/models/churn_features_v2.pkl")

# input schema
class CustomerData(BaseModel):
    frequency: float
    total_spent: float
    avg_order_value: float
    avg_delivery_days: float
    late_delivery_rate: float
    avg_review_score: float
    avg_installments: float
    avg_freight: float
    avg_item_price: float
    freight_ratio: float
    credit_card_user: int
    peak_month: int
    gave_bad_review: int
    gave_good_review: int

@app.get("/")
def root():
    return {
        "message": "Churn Prediction API is running",
        "version": "1.0",
        "endpoints": ["/predict", "/health", "/docs"]
    }

@app.get("/health")
def health():
    return {"status": "healthy", "model": "XGBoost Churn v2"}

@app.post("/predict")
def predict_churn(customer: CustomerData):
    # build input dataframe
    input_df = pd.DataFrame([customer.dict()])
    input_df = input_df[features]  # ensure correct column order

    # predict
    churn_prob  = model.predict_proba(input_df)[0][1]
    churn_label = model.predict(input_df)[0]

    # risk tier
    if churn_prob >= 0.75:
        risk = "HIGH"
        action = "Send retention offer immediately"
    elif churn_prob >= 0.50:
        risk = "MEDIUM"
        action = "Send re-engagement email"
    else:
        risk = "LOW"
        action = "Monitor — no action needed"

    return {
        "churn_probability": round(float(churn_prob), 4),
        "churn_prediction": int(churn_label),
        "risk_tier": risk,
        "recommended_action": action
    }