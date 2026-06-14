import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from datetime import datetime

st.set_page_config(page_title="SpindleMind - CNC Tool Wear Predictor", page_icon="🛠️", layout="wide")
st.title("🛠️ SpindleMind: AI-Powered CNC Tool Health Monitor")
st.markdown("**Real-time Tool Wear Prediction & Management for CNC Machining**")

# Sidebar for inputs
st.sidebar.header("Sensor Data Input")
job_id = st.sidebar.text_input("G-code Job ID", value="JOB-2026-001")
spindle_load = st.sidebar.slider("Spindle Load (%)", 0, 100, 45)
vibration_rms = st.sidebar.number_input("Vibration RMS (mm/s)", min_value=0.0, value=1.2, step=0.1)
ra_value = st.sidebar.number_input("Surface Roughness Ra (µm)", min_value=0.0, value=1.8, step=0.1)
cumulative_time = st.sidebar.number_input("Cumulative Cutting Time (minutes)", min_value=0, value=120, step=5)

# Mock historical data for demo
if 'history' not in st.session_state:
    st.session_state.history = pd.DataFrame(columns=['timestamp', 'job_id', 'spindle_load', 'vibration_rms', 'ra', 'thi', 'rul'])

# Simple THI calculation (customizable weights)
def calculate_thi(spindle_load, vibration_rms, ra_value, cumulative_time):
    # Normalize factors (example thresholds)
    load_score = max(0, 100 - (spindle_load * 1.2))
    vib_score = max(0, 100 - (vibration_rms * 35))
    ra_score = max(0, 100 - (ra_value * 25))
    time_score = max(0, 100 - (cumulative_time / 5))
    
    thi = (0.3 * load_score + 0.3 * vib_score + 0.25 * ra_score + 0.15 * time_score)
    thi = max(0, min(100, round(thi)))
    confidence = 85 + np.random.randint(-8, 8)
    return thi, min(100, max(0, confidence))

# RUL prediction 
def predict_rul(thi, cumulative_time):
    base_life = 400
    estimated_remaining = base_life * (thi / 100) - (cumulative_time * 0.1)
    rul = max(0, int(estimated_remaining))
    return rul

# Calculate current values
thi, conf = calculate_thi(spindle_load, vibration_rms, ra_value, cumulative_time)
rul = predict_rul(thi, cumulative_time)

# Determine status
if thi > 60:
    status = "🟢 GREEN - Continue Operation"
    alert = "All systems nominal. Tool performing optimally."
elif thi >= 25:
    status = "🟡 AMBER - Schedule maintenance soon"
    alert = "Plan tool change within next 2 tool-life cycles."
elif thi >= 10:
    status = "🔴 RED - Change tool at next part completion"
    alert = "Do not start new part."
else:
    status = "🚨 CRITICAL - Immediate tool change required"
    alert = "Stop spindle immediately!"

# Main display
col1, col2, col3 = st.columns(3)
col1.metric("Tool Health Index (THI)", f"{thi}/100", f"Confidence: {conf}%")
col2.metric("Remaining Useful Life (RUL)", f"{rul} minutes")
col3.metric("Status", status)

st.info(alert)

# Recommendations
st.subheader("Recommended Cutting Parameters")
if thi > 60:
    st.success("✅ Maintain full parameters: Feed Rate 100% | Spindle RPM 100%")
elif thi > 25:
    st.warning("⚠️ Reduce aggressiveness: Feed Rate 75-85% | Spindle RPM -10%")
else:
    st.error("🚨 Conservative settings: Feed Rate 50% | Spindle RPM -20% or lower")

# Log button
if st.button("📊 Log Prediction to History"):
    new_row = {
        'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M"),
        'job_id': job_id,
        'spindle_load': spindle_load,
        'vibration_rms': vibration_rms,
        'ra': ra_value,
        'thi': thi,
        'rul': rul
    }
    st.session_state.history = pd.concat([st.session_state.history, pd.DataFrame([new_row])], ignore_index=True)
    st.success("✅ Prediction logged successfully for model retraining!")

# History
st.subheader("📈 Tool History & Trend")
if not st.session_state.history.empty:
    st.dataframe(st.session_state.history, use_container_width=True)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=st.session_state.history['timestamp'], 
                           y=st.session_state.history['thi'], 
                           mode='lines+markers', name='THI Trend', line=dict(color='blue')))
    fig.update_layout(title="Tool Health Index Trend", xaxis_title="Timestamp", yaxis_title="THI Score", height=400)
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("No predictions logged yet. Enter data and click Log to build history.")

st.caption("SpindleMind Demo • Streamlit App • Tool wear prediction based on spindle load, vibration, Ra, and cutting time")
