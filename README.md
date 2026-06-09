# 🚀 Thermonet: End-to-End Live IoT Climate Dashboard


A fully simulated, end-to-end IoT pipeline that streams live temperature and humidity data from a virtual microcontroller in the Wokwi simulator via a Telnet/RFC2217 serial network bridge straight into an interactive Python analytical dashboard.

---

## ✨ Features
- **Dual-Metric Streaming:** Captures real-time temperature and humidity data simultaneously.
- **Virtual Hardware Execution:** Runs C code using the Arduino framework entirely inside the Wokwi simulator environment.
- **Telnet Serial Bridge:** Bridges Wokwi's virtual serial port forwarder directly to Python via a network socket.
- **Data Analysis Engine:** Computes running historical baselines across custom window periods.
- **Interactive Dashboard:** Streamlit UI displaying live numerical tables, tracking charts, and historical summaries.

---

## 🛠️ Tech Stack

- **Firmware:** C (Arduino Framework)
- **Tooling & IDE:** PlatformIO (VS Code)
- **Simulation:** Wokwi Simulator Extension for VS Code
- **Data Protocol:** RFC2217 / Telnet Serial Port Forwarding (`pyserial`)
- **Dashboard & Analytics:** Python, Streamlit, Pandas

---

## 📊 Analytics Capabilities

The integrated Python analysis program tracks and evaluates environmental trends across the following metrics:
- **Temperature Analysis:** Real-time tracking of absolute **Maximum** and **Minimum** recorded temperatures.
- **Humidity Analysis:** Peak moisture spikes and lowest drops (**Max/Min Humidity** thresholds).
- **Time-Series Tracking:** Timeline correlation mapping climate variables to precise data ingestion timestamps.

---

## 🚀 Getting Started

### Prerequisites

* [Python 3.9+](https://python.org)
* [VS Code](https://code.visualstudio.com/) with the **PlatformIO IDE** and **Wokwi** extensions installed.

### Configuration (`wokwi.toml`)

To allow your Python program to tap into Wokwi's serial line over Telnet, ensure you have enabled the `rfc2217ServerPort` in your `wokwi.toml` file:

```toml
[wokwi]
version = 1
firmware = '.pio/build/your_board_env/firmware.bin'
elf = '.pio/build/your_board_env/firmware.elf'
rfc2217ServerPort = 4000
```

### Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com
   cd your-repo-name
   ```

2. **Microcontroller Firmware (PlatformIO):**
   * Open the repository root folder in VS Code.
   * PlatformIO will automatically read your `platformio.ini` file and resolve dependencies.
   * Build the project to generate your workspace binaries.

3. **Python Environment Setup:**
   ```bash
   # Create and activate a virtual environment
   python -m venv venv
   source venv/bin/activate  # On Windows use: venv\Scripts\activate

   # Install analytics and serial network dependencies
   pip install streamlit pandas pyserial
   ```

### Running the Project

1. **Launch the Wokwi simulation** within VS Code. Ensure the tab remains visible so that the background Telnet bridge stays active.
2. **Run the Dashboard:**
   ```bash
   streamlit run app.py
   ```
