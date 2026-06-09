from datetime import datetime
import csv
import json
import serial
import requests  
import flask
# ─────────────────────────────────────────────
#  SENSOR CLASS
# ─────────────────────────────────────────────

class Sensor:
    def __init__(self, name, unit):
        self.name     = name
        self.unit     = unit
        self.readings = []          # list of {"value": float, "time": str}

    def add_reading(self, value, timestamp):
        self.readings.append({"value": value, "time": timestamp})

    def get_stats(self):
        if not self.readings:
            print(f"No data for {self.name}.")
            return
        values = [r["value"] for r in self.readings]
        print(f"\n── {self.name.upper()} ({self.unit}) ──")
        print(f"  MAX : {max(values)}")
        print(f"  MIN : {min(values)}")
        print(f"  AVG : {round(sum(values) / len(values), 2)}")

    def search_range(self, min_val, max_val):
        found = False
        for r in self.readings:
            if min_val <= r["value"] <= max_val:
                print(f"  {self.name}: {r['value']} {self.unit} | Time: {r['time']}")
                found = True
        if not found:
            print(f"No {self.name} data found in range [{min_val}, {max_val}].")
        print()


# ─────────────────────────────────────────────
#  DATA COLLECTION VIA SOCKET (Wokwi serial)
# ─────────────────────────────────────────────
WOKWI_HOST = 'localhost'
WOKWI_PORT = 4000 
wokwi_url = 'rfc2217://localhost:4000'
baud_rate = 115200

temp_sensor     = Sensor("temperature", "°C")
humidity_sensor = Sensor("humidity",    "%")

def collect_data(n):
    # Use the rfc2217 url you already defined at the top
    print(f"\nConnecting to Wokwi via bridge on {wokwi_url} ...")
    try:
        # Open the network serial bridge automatically
        with serial.serial_for_url(wokwi_url, baudrate=baud_rate, timeout=5) as ser:
            print(f"Connected. Collecting {n} samples...\n")
            count = 0

            while count < n:
                # Read a full line terminating in '\n'
                if ser.in_waiting > 0:
                    line = ser.readline().decode("utf-8", errors="ignore").strip()
                    if not line:
                        continue
                    try:
                        data = json.loads(line)
                        if "error" in data:
                            print(f"  Sensor error: {data['error']}, skipping...")
                            continue
                        
                        timestamp = datetime.now().strftime("%Y/%m/%d %H:%M:%S")
                        temp_sensor.add_reading(round(float(data["temp"]), 2), timestamp)
                        humidity_sensor.add_reading(round(float(data["humidity"]), 2), timestamp)
                        post_to_flask(round(float(data["temp"]), 2), round(float(data["humidity"]), 2), timestamp)
                        count += 1
                        print(f"  [{count}/{n}] Temp: {data['temp']}°C | Humidity: {data['humidity']}% | {timestamp}")
                    
                    except (json.JSONDecodeError, KeyError):
                        # Wokwi occasionally sends bootloader data at startup; skip it safely
                        pass
                else:
                    # Small delay to keep CPU usage low while waiting
                    import time
                    time.sleep(0.1)

            print(f"\n{n} samples collected.\n")

    except serial.SerialException:
        print("Could not connect to Wokwi. Make sure the Wokwi simulation is actively running in VS Code.")



# ─────────────────────────────────────────────
#  CSV EXPORT
# ─────────────────────────────────────────────

def save_csv():
    filename = "sensor_v2.csv"
    with open(filename, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["Temp (°C)", "Humidity (%)", "Time"])
        for t, h in zip(temp_sensor.readings, humidity_sensor.readings):
            writer.writerow([t["value"], h["value"], t["time"]])
    print(f"Data saved to {filename}\n")



def post_to_flask(temp, humidity, timestamp):
    try:
        requests.post("http://localhost:5000/data", json={
            "temp": temp,
            "humidity": humidity,
            "time": timestamp
        }, timeout=1)
    except requests.exceptions.RequestException:
        pass   # Flask not running — silently skip

# ─────────────────────────────────────────────
#  MAIN MENU
# ─────────────────────────────────────────────

n = int(input("Enter number of samples to collect: "))
collect_data(n)

while True:
    print("═══════════════════════════")
    print("  SELECT OPTION")
    print("  1. Get statistics")
    print("  2. Search data")
    print("  3. Save to CSV")
    print("  4. Exit")
    print("═══════════════════════════")
    option = input(">> ").strip()

    if option == "1":
        temp_sensor.get_stats()
        humidity_sensor.get_stats()
        print()

    elif option == "2":
        while True:
            print("\n  Search by:")
            print("  1. Temperature range")
            print("  2. Humidity range")
            print("  3. Back")
            specopt = input(">> ").strip()

            if specopt == "1":
                print("Enter min temperature:")
                min_t = float(input())
                print("Enter max temperature:")
                max_t = float(input())
                temp_sensor.search_range(min_t, max_t)

            elif specopt == "2":
                print("Enter min humidity:")
                min_h = float(input())
                print("Enter max humidity:")
                max_h = float(input())
                humidity_sensor.search_range(min_h, max_h)

            elif specopt == "3":
                break
            else:
                print("Invalid option.")

    elif option == "3":
        save_csv()

    elif option == "4":
        print("Exiting program.")
        break

    else:
        print("Invalid option.\n")