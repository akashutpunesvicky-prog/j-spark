import random
import time
import json
import pandas as pd
from datetime import datetime

class BatterySimulator:
    def __init__(self):
        # Initial battery parameters
        self.nominal_capacity = 100.0  # Ah
        self.current_capacity = 100.0  # Ah
        self.voltage = 4.2  # Fully charged voltage (V)
        self.current = 0.0  # Current (A)
        self.temperature = 25.0  # Temperature (Celsius)
        self.cycles = 0  # Number of charge-discharge cycles
        self.soh = 100.0  # State of Health (%)
        self.internal_resistance = 0.05  # Ohms
        self.is_charging = False

    def update(self):
        """Simulate one time step (e.g., 1 second)"""
        # Simulate discharge if not charging
        if not self.is_charging:
            # Random discharge current between 1A and 10A
            self.current = random.uniform(1.0, 10.0)
            discharge_amount = (self.current * 1) / 3600  # Ah
            self.current_capacity -= discharge_amount
            
            # Switch to charging if low
            if self.current_capacity < 5.0:
                self.is_charging = True
        else:
            # Charging current
            self.current = -random.uniform(2.0, 5.0)
            charge_amount = (-self.current * 1) / 3600  # Ah
            self.current_capacity += charge_amount
            
            # Switch back to discharge if full
            if self.current_capacity >= (self.nominal_capacity * (self.soh / 100.0)):
                self.is_charging = False
                self.cycles += 1
                # Slightly degrade SOH after a cycle
                self.soh -= random.uniform(0.001, 0.005)

        # Voltage simulation (simplified)
        soc = (self.current_capacity / self.nominal_capacity) * 100.0
        self.voltage = 3.0 + (1.2 * (soc / 100.0)) - (self.current * self.internal_resistance)
        
        # Temperature simulation
        # Temp increases with current squared (Joule heating)
        temp_delta = (self.current**2 * self.internal_resistance * 0.01) - (self.temperature - 25.0) * 0.01
        self.temperature += temp_delta

        return {
            "timestamp": datetime.now().isoformat(),
            "voltage": round(self.voltage, 3),
            "current": round(self.current, 3),
            "temperature": round(self.temperature, 2),
            "soc": round(soc, 2),
            "soh": round(self.soh, 2),
            "cycles": self.cycles
        }

    def generate_dataset(self, samples=1000):
        """Generate a CSV dataset for training"""
        data = []
        for _ in range(samples):
            data.append(self.update())
        
        df = pd.DataFrame(data)
        df.to_csv("battery_data.csv", index=False)
        print(f"Generated {samples} samples to battery_data.csv")

if __name__ == "__main__":
    simulator = BatterySimulator()
    print("Starting simulation... (Ctrl+C to stop)")
    try:
        # For demo purposes, we can generate a small dataset immediately
        simulator.generate_dataset(500)
        
        # Then stream real-time data
        while True:
            data = simulator.update()
            print(f"DATA: {json.dumps(data)}")
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nSimulation stopped.")
