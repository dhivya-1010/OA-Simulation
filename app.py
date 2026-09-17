"""Streamlit dashboard for the simulated OA screening wearable."""

from __future__ import annotations

import time

import plotly.graph_objects as go
import streamlit as st
from streamlit_autorefresh import st_autorefresh

from feature_extraction import extract_features
from risk_engine import calculate_risk
from sensor_simulator import MODE_SETTINGS, SimulationConfig, generate_sensor_data


st.set_page_config(page_title="OA Sensor Simulation", page_icon="+", layout="wide")

st.markdown(
    """
    <style>
    .main { background: #f4f7f5; }
    .block-container { max-width: 1400px; padding-top: 2rem; }
    .eyebrow { color: #147d72; font-size: 0.78rem; font-weight: 800; letter-spacing: .14em; }
    .disclaimer { background: #fff4dc; border-left: 5px solid #e3a72f; padding: .8rem 1rem; color: #604617; }
    .metric-card { background: white; border: 1px solid #dbe6e1; border-radius: 8px; padding: 1rem; min-height: 96px; }
    .metric-label { color: #55706a; font-size: .82rem; }
    .metric-value { color: #183a35; font-size: 1.55rem; font-weight: 700; margin-top: .3rem; }
    </style>
    """,
    unsafe_allow_html=True,
)


def metric_card(label: str, value: str) -> None:
    st.markdown(
        f'<div class="metric-card"><div class="metric-label">{label}</div>'
        f'<div class="metric-value">{value}</div></div>',
        unsafe_allow_html=True,
    )


def sensor_chart(data, columns, title, colors):
    chart = go.Figure()
    for column, color in zip(columns, colors):
        chart.add_trace(
            go.Scatter(
                x=data["timestamp"],
                y=data[column],
                mode="lines",
                name=column.replace("fsr_", "").replace("_", " ").title(),
                line={"color": color, "width": 2},
            )
        )
    chart.update_layout(
        title=title,
        height=280,
        margin={"l": 10, "r": 10, "t": 40, "b": 10},
        legend={"orientation": "h", "y": 1.12},
        paper_bgcolor="white",
        plot_bgcolor="#fbfdfc",
        xaxis_title="Time (s)",
        hovermode="x unified",
    )
    return chart


if "running" not in st.session_state:
    st.session_state.running = False
if "mode" not in st.session_state:
    st.session_state.mode = "Normal gait"
if "started_at" not in st.session_state:
    st.session_state.started_at = time.time()

st.markdown('<div class="eyebrow">SMART INDIA HACKATHON 2026 / DIGITAL PROTOTYPE</div>', unsafe_allow_html=True)
st.title("AI-Assisted OA Risk Marker Simulator")
st.markdown(
    '<div class="disclaimer"><strong>Prototype using Simulated Sensor Data</strong> '
    "This demonstration is not a diagnostic tool. Simulated thresholds and risk scores are not clinically validated.</div>",
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("Simulation controls")
    mode = st.radio("Gait mode", list(MODE_SETTINGS), index=list(MODE_SETTINGS).index(st.session_state.mode))
    if mode != st.session_state.mode:
        st.session_state.mode = mode
        st.session_state.started_at = time.time()
    start, stop, reset = st.columns(3)
    if start.button("Start", use_container_width=True, type="primary"):
        st.session_state.running = True
        st.session_state.started_at = time.time()
    if stop.button("Stop", use_container_width=True):
        st.session_state.running = False
    if reset.button("Reset", use_container_width=True):
        st.session_state.running = False
        st.session_state.started_at = time.time()
    st.caption("Live refresh: 250 ms")
    st.caption("All signals are generated in software with a reproducible noise seed.")

elapsed = time.time() - st.session_state.started_at if st.session_state.running else 10.0
full_data = generate_sensor_data(st.session_state.mode, SimulationConfig(duration_seconds=60, seed=42))
visible_seconds = max(4.0, min(60.0, elapsed))
data = full_data[full_data["timestamp"] <= visible_seconds].tail(500).copy()
if data.empty:
    data = full_data.head(20).copy()
features = extract_features(data)
risk = calculate_risk(features)
latest = data.iloc[-1]

if st.session_state.running:
    st_autorefresh(interval=250, key="sensor_refresh")

st.caption(f"Mode: {st.session_state.mode} | Status: {'RUNNING' if st.session_state.running else 'PAUSED'} | Samples: {len(data)}")

st.subheader("AI risk summary")
risk_col, category_col, rom_col, symmetry_col = st.columns(4)
with risk_col:
    metric_card("Risk score / 100", f"{risk['risk_score']:.1f}")
with category_col:
    metric_card("Risk category", risk["risk_category"])
with rom_col:
    metric_card("Dynamic knee ROM", f"{features['knee_rom']:.1f} deg")
with symmetry_col:
    metric_card("Gait symmetry", f"{features['gait_symmetry'] * 100:.1f}%")

st.subheader("Live sensor readout")
imu_tab, knee_tab, fsr_tab, gait_tab = st.tabs(["IMU", "Goniometer", "FSR", "Gait"])
with imu_tab:
    cols = st.columns(6)
    for column, label in zip(
        ["accel_x", "accel_y", "accel_z", "gyro_x", "gyro_y", "gyro_z"],
        ["Acc X", "Acc Y", "Acc Z", "Gyro X", "Gyro Y", "Gyro Z"],
    ):
        with cols.pop(0):
            metric_card(label, f"{latest[column]:.2f}")
with knee_tab:
    left, right = st.columns(2)
    with left:
        metric_card("Current knee angle", f"{latest['knee_angle']:.1f} deg")
        metric_card("Peak knee flexion", f"{features['peak_knee_flexion']:.1f} deg")
    with right:
        st.plotly_chart(sensor_chart(data, ["knee_angle"], "Live knee angle", ["#147d72"]), use_container_width=True)
with fsr_tab:
    fsr_cols = st.columns(5)
    labels = ["Heel", "Medial", "Lateral", "Forefoot left", "Forefoot right"]
    for container, column, label in zip(fsr_cols, ["fsr_heel", "fsr_medial", "fsr_lateral", "fsr_forefoot_left", "fsr_forefoot_right"], labels):
        with container:
            metric_card(label, f"{latest[column]:.1f}")
    st.plotly_chart(sensor_chart(data, ["fsr_heel", "fsr_medial", "fsr_lateral", "fsr_forefoot_left", "fsr_forefoot_right"], "Live FSR pressure", ["#e07a5f", "#3d8b8b", "#5874a8", "#d6a329", "#8d5f9d"]), use_container_width=True)
with gait_tab:
    left, right = st.columns([1, 1.5])
    with left:
        metric_card("Gait symmetry", f"{features['gait_symmetry'] * 100:.1f}%")
        metric_card("Stance / swing ratio", f"{features['stance_swing_ratio']:.2f}")
        metric_card("Step timing", f"{features['step_duration_seconds']:.2f} s")
    with right:
        st.markdown("**Five-sensor foot map**")
        foot = go.Figure()
        foot.add_trace(go.Scatter(x=[0, 1, 2, 3, 4], y=[0.9, 0.65, 0.65, 0.35, 0.35], mode="markers+text", text=["Heel", "Medial", "Lateral", "L forefoot", "R forefoot"], textposition="top center", marker={"size": [22, 20, 20, 22, 22], "color": ["#e07a5f", "#3d8b8b", "#5874a8", "#d6a329", "#8d5f9d"]}))
        foot.update_layout(height=240, xaxis={"visible": False}, yaxis={"visible": False}, margin={"l": 10, "r": 10, "t": 10, "b": 10}, paper_bgcolor="white", showlegend=False)
        st.plotly_chart(foot, use_container_width=True)

st.divider()
st.caption("Demonstration only: consult qualified clinicians for real OA assessment. No physical sensors, ROS, or hardware are required.")
