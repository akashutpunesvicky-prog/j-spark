import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error
import joblib
import os

# Ensure we have data
DATA_FILE = "battery_data.csv"
if not os.path.exists(DATA_FILE):
    print("Battery data not found. Running simulator to generate data...")
    from data_simulator import BatterySimulator
    simulator = BatterySimulator()
    simulator.generate_dataset(2000)

def train_soc_model(df):
    print("Training SOC Model...")
    X = df[['voltage', 'current', 'temperature']]
    y = df['soc']
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    
    predictions = model.predict(X_test)
    mae = mean_absolute_error(y_test, predictions)
    print(f"SOC Model MAE: {mae:.4f}")
    
    joblib.dump(model, "soc_model.pkl")
    print("SOC Model saved to soc_model.pkl")

def train_soh_model(df):
    print("Training SOH Model...")
    # SOH usually depends on cycles and internal resistance simulation
    # In our simplified simulator, we can use cycles and temperature trends
    X = df[['voltage', 'current', 'temperature', 'cycles']]
    y = df['soh']
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    
    predictions = model.predict(X_test)
    mae = mean_absolute_error(y_test, predictions)
    print(f"SOH Model MAE: {mae:.4f}")
    
    joblib.dump(model, "soh_model.pkl")
    print("SOH Model saved to soh_model.pkl")

if __name__ == "__main__":
    df = pd.read_csv(DATA_FILE)
    train_soc_model(df)
    train_soh_model(df)
    print("Model training complete.")
