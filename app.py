import streamlit as st
import serial
import json
import pandas as pd
from datetime import datetime
import time

# ─────────────────────────────────────────────
#  PAGE CONFIG
# ─────────────────────────────────────────────

st.set_page_config(page_title="IoT Sensor Dashboard", layout="wide", page_icon="🌡️")
st.title("IoT Sensor Dashboard")

# ─────────────────────────────────────────────
#  SESSION STATE
# ─────────────────────────────────────────────

if "sensor_data" not in st.session_state:
    st.session_state.sensor_data = []

# ─────────────────────────────────────────────
#  SIDEBAR
# ─────────────────────────────────────────────

st.sidebar.header("Settings")
wokwi_url = st.sidebar.text_input("Wokwi URL", "rfc2217://localhost:4000")
baud_rate = st.sidebar.number_input("Baud Rate", value=115200)

if st.sidebar.button("Clear Data"):
    st.session_state.sensor_data = []

st.sidebar.divider()

# search toggle
show_search = st.sidebar.checkbox("Show Search", value=False)

if show_search:
    st.sidebar.markdown("**Search Filters**")
    t_min = st.sidebar.number_input("Min Temp (°C)",    value=20.0, key="tmin")
    t_max = st.sidebar.number_input("Max Temp (°C)",    value=35.0, key="tmax")
    h_min = st.sidebar.number_input("Min Humidity (%)", value=20.0, key="hmin")
    h_max = st.sidebar.number_input("Max Humidity (%)", value=80.0, key="hmax")

# ─────────────────────────────────────────────
#  LIVE PLACEHOLDERS
# ─────────────────────────────────────────────

col1, col2, col3 = st.columns(3)
temp_box   = col1.empty()
hum_box    = col2.empty()
count_box  = col3.empty()

chart_box  = st.empty()
stats_box  = st.empty()
search_box = st.empty()
csv_box    = st.empty()

# ─────────────────────────────────────────────
#  DISPLAY FUNCTION
# ─────────────────────────────────────────────

def refresh_display(n):
    if not st.session_state.sensor_data:
        return

    df   = pd.DataFrame(st.session_state.sensor_data)
    last = st.session_state.sensor_data[-1]

    # current readings
    temp_box.metric("Temperature",      f"{last['Temperature (°C)']} °C")
    hum_box.metric("Humidity",          f"{last['Humidity (%)']} %")
    count_box.metric("Samples",         len(st.session_state.sensor_data))

    # chart
    chart_box.line_chart(df.set_index("Time")[["Temperature (°C)", "Humidity (%)"]])

    # stats
    with stats_box.container():
        st.subheader("Statistics")
        s1, s2 = st.columns(2)
        with s1:
            st.markdown("**Temperature (°C)**")
            st.write(f"MAX: {df['Temperature (°C)'].max()} | MIN: {df['Temperature (°C)'].min()} | AVG: {round(df['Temperature (°C)'].mean(), 2)}")
        with s2:
            st.markdown("**Humidity (%)**")
            st.write(f"MAX: {df['Humidity (%)'].max()} | MIN: {df['Humidity (%)'].min()} | AVG: {round(df['Humidity (%)'].mean(), 2)}")

    # search — only if checkbox is on
    if show_search:
        with search_box.container():
            st.subheader("Search Results")
            sc1, sc2 = st.columns(2)
            with sc1:
                temp_res = df[(df["Temperature (°C)"] >= t_min) & (df["Temperature (°C)"] <= t_max)]
                st.markdown(f"**Temp {t_min}–{t_max}°C → {len(temp_res)} result(s)**")
                st.dataframe(temp_res, use_container_width=True)
            with sc2:
                hum_res = df[(df["Humidity (%)"] >= h_min) & (df["Humidity (%)"] <= h_max)]
                st.markdown(f"**Humidity {h_min}–{h_max}% → {len(hum_res)} result(s)**")
                st.dataframe(hum_res, use_container_width=True)
    else:
        search_box.empty()

    # csv — unique key per sample count avoids duplicate ID error
    with csv_box.container():
        csv_data = df.to_csv(index=False).encode("utf-8")
        st.download_button(
            "💾 Download CSV",
            csv_data,
            "sensor_data.csv",
            "text/csv",
            key=f"csv_{n}"
        )

# ─────────────────────────────────────────────
#  LIVE STREAM
# ─────────────────────────────────────────────

try:
    with serial.serial_for_url(wokwi_url, baudrate=int(baud_rate), timeout=2) as ser:
        n = len(st.session_state.sensor_data)
        while True:
            if ser.in_waiting > 0:
                line = ser.readline().decode("utf-8", errors="ignore").strip()
                if not line:
                    continue
                try:
                    data = json.loads(line)
                    if "error" in data:
                        continue
                    timestamp = datetime.now().strftime("%H:%M:%S")
                    st.session_state.sensor_data.append({
                        "Time"            : timestamp,
                        "Temperature (°C)": round(float(data["temp"]),     2),
                        "Humidity (%)"    : round(float(data["humidity"]), 2)
                    })
                    n += 1
                    refresh_display(n)
                except (json.JSONDecodeError, KeyError):
                    pass
            else:
                time.sleep(0.1)

except serial.SerialException:
    st.error("Could not connect to Wokwi. Make sure the simulation is running, then refresh the page.")
    refresh_display(len(st.session_state.sensor_data))