from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import joblib
import os
import pandas as pd
from datetime import datetime

app = FastAPI(title="EV Battery Prediction API")

# Load models
SOC_MODEL_PATH = "soc_model.pkl"
SOH_MODEL_PATH = "soh_model.pkl"

def load_models():
    if os.path.exists(SOC_MODEL_PATH) and os.path.exists(SOH_MODEL_PATH):
        return joblib.load(SOC_MODEL_PATH), joblib.load(SOH_MODEL_PATH)
    return None, None

soc_model, soh_model = load_models()

class BatteryData(BaseModel):
    voltage: float
    current: float
    temperature: float
    cycles: int

class PredictionResponse(BaseModel):
    soc: float
    soh: float
    rul: float  # Remaining Useful Life in months/cycles
    warning: str = ""

@app.get("/")
def read_root():
    return {"message": "EV Battery Prediction API is running"}

@app.post("/predict", response_model=PredictionResponse)
def predict_battery_status(data: BatteryData):
    global soc_model, soh_model
    
    if soc_model is None or soh_model is None:
        # Try reloading
        soc_model, soh_model = load_models()
        if soc_model is None:
            raise HTTPException(status_code=500, detail="Models not trained or loaded")

    # Prepare features
    soc_features = pd.DataFrame([[data.voltage, data.current, data.temperature]], 
                                columns=['voltage', 'current', 'temperature'])
    soh_features = pd.DataFrame([[data.voltage, data.current, data.temperature, data.cycles]], 
                                columns=['voltage', 'current', 'temperature', 'cycles'])

    # Predict
    predicted_soc = soc_model.predict(soc_features)[0]
    predicted_soh = soh_model.predict(soh_features)[0]

    # Simple RUL estimation: SOH / degradation rate
    # For simulation: 100% SOH = 24 months, 70% SOH = 0 months
    rul_months = max(0, (predicted_soh - 70) * (24 / 30))
    
    # Generate warnings
    warning = ""
    if data.temperature > 45:
        warning = "CRITICAL: Battery Overheating!"
    elif predicted_soh < 75:
        warning = "WARNING: Battery health is low. Consider replacement soon."
    elif data.voltage < 3.2:
        warning = "WARNING: Low Voltage detected."

    return {
        "soc": round(float(predicted_soc), 2),
        "soh": round(float(predicted_soh), 2),
        "rul": round(float(rul_months), 1),
        "warning": warning
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
