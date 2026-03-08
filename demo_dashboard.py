import random
import time
import json
import pandas as pd
from datetime import datetime
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
import uvicorn
import threading
import os

app = FastAPI(title="EV Battery Prediction Simulation")

# --- Simulation Core ---
class BatterySimulator:
    def __init__(self):
        self.nominal_capacity = 100.0
        self.current_capacity = 100.0
        self.voltage = 4.2
        self.current = 0.0
        self.temperature = 25.0
        self.cycles = 0
        self.soh = 100.0
        self.internal_resistance = 0.05
        self.is_charging = False
        self.last_data = {}

    def update(self):
        if not self.is_charging:
            self.current = random.uniform(2.0, 15.0)
            discharge_amount = (self.current * 1) / 3600
            self.current_capacity -= discharge_amount
            if self.current_capacity < 5.0:
                self.is_charging = True
        else:
            self.current = -random.uniform(5.0, 10.0)
            charge_amount = (-self.current * 1) / 3600
            self.current_capacity += charge_amount
            if self.current_capacity >= (self.nominal_capacity * (self.soh / 100.0)):
                self.is_charging = False
                self.cycles += 1
                self.soh -= random.uniform(0.01, 0.05)

        soc = (self.current_capacity / self.nominal_capacity) * 100.0
        self.voltage = max(3.0, 3.0 + (1.2 * (soc / 100.0)) - (self.current * self.internal_resistance))
        temp_delta = (abs(self.current)**1.5 * self.internal_resistance * 0.02) - (self.temperature - 25.0) * 0.05
        self.temperature += temp_delta

        # AI Prediction Logic (Integrated)
        # SOC prediction (rule-based simulation)
        pred_soc = soc + random.uniform(-0.5, 0.5)
        # SOH prediction
        pred_soh = self.soh + random.uniform(-0.1, 0.1)
        # RUL estimation
        rul_months = max(0, (pred_soh - 70) * (24 / 30))

        warning = ""
        if self.temperature > 50: warning = "CRITICAL: Battery Overheating!"
        elif self.voltage < 3.2: warning = "WARNING: Low Voltage!"
        elif pred_soh < 80: warning = "NOTICE: Battery degradation detected."

        self.last_data = {
            "timestamp": datetime.now().strftime("%H:%M:%S"),
            "voltage": round(self.voltage, 3),
            "current": round(self.current, 3),
            "temperature": round(self.temperature, 2),
            "soc": round(soc, 1),
            "soh": round(self.soh, 2),
            "pred_soc": round(pred_soc, 1),
            "pred_soh": round(pred_soh, 2),
            "rul": round(rul_months, 1),
            "cycles": self.cycles,
            "warning": warning
        }
        return self.last_data

simulator = BatterySimulator()

def run_simulation():
    while True:
        simulator.update()
        time.sleep(1)

# Start simulation in background
sim_thread = threading.Thread(target=run_simulation, daemon=True)
sim_thread.start()

# --- API Endpoints ---
@app.get("/data")
def get_data():
    return simulator.last_data

@app.get("/", response_class=HTMLResponse)
def index():
    with open("static/index.html", "r") as f:
        return f.read()

if __name__ == "__main__":
    if not os.path.exists("static"):
        os.makedirs("static")
    uvicorn.run(app, host="0.0.0.0", port=8000)
