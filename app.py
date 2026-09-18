"""
OsteoSense - Multi-Sensor Osteoarthritis (OA) Screening Web Simulation
======================================================================
Single-screen, fixed-viewport desktop dashboard with real-time, 60 FPS
continuous joint kinematics and 3D lower-leg simulation.

Features:
- Angle range: 0° to 120° (0° = full vertical extension, 20° = default posture).
- Continuous, smooth walking cycle reaching ~0° extension and flexing to ~45°.
- Sit-to-Stand cycle reaching ~90° sitting and ~0-2° straight standing.
- Dynamic acoustic (Piezo 1 & 2) sensor signals responding to joint kinematics.
- 5 plantar FSR sensors on shoe sole.
- Disabled Start/Stop in Manual mode.
- Zero-scroll desktop dashboard (1366x768 and 1920x1080).
"""

from __future__ import annotations
import streamlit as st
import streamlit.components.v1 as components

# =============================================================================
# 1. PAGE CONFIGURATION
# =============================================================================
st.set_page_config(
    page_title="OsteoSense",
    page_icon="🦿",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Custom minimal CSS for Streamlit wrapper
st.markdown(
    """
    <style>
    html, body, [data-testid="stAppViewContainer"], .block-container {
        height: 100vh !important;
        margin: 0 !important;
        padding: 0 !important;
        overflow: hidden !important;
    }
    [data-testid="stHeader"], footer, #MainMenu {
        display: none !important;
    }
    iframe {
        border: none !important;
        width: 100% !important;
        height: 100vh !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# =============================================================================
# 2. CLIENT-SIDE 60 FPS SMOOTH DASHBOARD HTML / JS / WEBGL COMPONENT
# =============================================================================
DASHBOARD_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>OsteoSense Dashboard</title>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
<style>
  * {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
    user-select: none;
  }
  html, body {
    width: 100vw;
    height: 100vh;
    overflow: hidden;
    background-color: #f8fafc;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    color: #0f172a;
  }
  .app-container {
    display: flex;
    flex-direction: column;
    width: 100vw;
    height: 100vh;
    padding: 6px 12px 14px 12px;
  }
  /* Header */
  .dashboard-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 2px 4px 6px 4px;
    border-bottom: 1px solid #e2e8f0;
    margin-bottom: 6px;
    flex-shrink: 0;
  }
  .dashboard-title {
    font-size: 1.05rem;
    font-weight: 700;
    color: #0f172a;
  }
  .dashboard-subtitle {
    font-size: 0.72rem;
    color: #64748b;
  }
  .status-badge {
    font-size: 0.70rem;
    padding: 2px 8px;
    border-radius: 9999px;
    font-weight: 600;
    background-color: #f1f5f9;
    color: #475569;
    border: 1px solid #cbd5e1;
    transition: all 0.2s ease;
  }
  .status-active {
    background-color: #dcfce7;
    color: #166534;
    border-color: #86efac;
  }

  /* Main Split */
  .main-split {
    display: flex;
    flex: 1;
    gap: 10px;
    min-height: 0;
    margin-bottom: 4px;
  }
  .left-column {
    width: 49%;
    display: flex;
    flex-direction: column;
    gap: 6px;
    min-height: 0;
  }
  .right-column {
    width: 51%;
    display: flex;
    flex-direction: column;
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    position: relative;
    overflow: hidden;
    box-shadow: 0 1px 3px rgba(0,0,0,0.04);
  }

  /* Sub Grid in Left Column */
  .cards-grid {
    display: flex;
    gap: 8px;
    flex: 1;
    min-height: 0;
  }
  .sub-col {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 6px;
    min-height: 0;
  }

  /* Cards */
  .telemetry-card {
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 5px;
    padding: 6px 8px;
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-size: 0.69rem;
    line-height: 1.34;
    color: #0f172a;
    white-space: pre-wrap;
    box-shadow: 0 1px 2px rgba(0,0,0,0.03);
    flex: 1;
    overflow: hidden;
  }
  .risk-card {
    background: #ffffff;
    border: 1px solid #94a3b8;
    border-radius: 5px;
    padding: 6px 8px;
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-size: 0.69rem;
    line-height: 1.34;
    color: #0f172a;
    white-space: pre-wrap;
    box-shadow: 0 1px 2px rgba(0,0,0,0.03);
    margin-bottom: 6px;
  }
  .gait-card {
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 5px;
    padding: 6px 8px;
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-size: 0.69rem;
    line-height: 1.34;
    color: #0f172a;
    white-space: pre-wrap;
    box-shadow: 0 1px 2px rgba(0,0,0,0.03);
    flex: 1;
  }
  .risk-badge-low {
    background-color: #dcfce7;
    color: #166534;
    font-weight: bold;
    padding: 1px 5px;
    border-radius: 3px;
  }
  .risk-badge-moderate {
    background-color: #fef3c7;
    color: #92400e;
    font-weight: bold;
    padding: 1px 5px;
    border-radius: 3px;
  }
  .risk-badge-high {
    background-color: #fee2e2;
    color: #991b1b;
    font-weight: bold;
    padding: 1px 5px;
    border-radius: 3px;
  }

  /* Controls Panel (Elevated & Compact) */
  .controls-panel {
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 8px 12px 10px 12px;
    flex-shrink: 0;
    box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    margin-bottom: 2px;
  }
  .controls-row-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 8px;
    gap: 8px;
  }
  .mode-selector {
    display: flex;
    gap: 10px;
    align-items: center;
    font-size: 0.74rem;
    font-weight: 500;
  }
  .mode-selector label {
    display: flex;
    align-items: center;
    gap: 4px;
    cursor: pointer;
  }
  .buttons-group {
    display: flex;
    gap: 5px;
  }
  .btn {
    padding: 4px 10px;
    font-size: 0.74rem;
    font-weight: 600;
    border-radius: 4px;
    border: 1px solid #cbd5e1;
    background: #f8fafc;
    color: #1e293b;
    cursor: pointer;
    transition: all 0.15s ease;
  }
  .btn:hover:not(:disabled) {
    background: #e2e8f0;
  }
  .btn-primary {
    background: #0284c7;
    color: #ffffff;
    border-color: #0284c7;
  }
  .btn-primary:hover:not(:disabled) {
    background: #0369a1;
  }
  .btn:disabled {
    opacity: 0.45;
    cursor: not-allowed;
    background: #f1f5f9 !important;
    color: #94a3b8 !important;
    border-color: #e2e8f0 !important;
  }
  .slider-container {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-top: 2px;
    margin-bottom: 2px;
  }
  .slider-label {
    font-size: 0.74rem;
    font-weight: 600;
    color: #1e293b;
    min-width: 95px;
  }
  .range-slider {
    flex: 1;
    height: 7px;
    border-radius: 4px;
    outline: none;
    cursor: pointer;
    accent-color: #0284c7;
  }
  .range-slider:disabled {
    opacity: 0.55;
    cursor: not-allowed;
  }

  /* 3D Canvas Area */
  #webgl-container {
    width: 100%;
    height: 100%;
    position: relative;
  }
  .canvas-overlay-title {
    position: absolute;
    top: 8px;
    left: 50%;
    transform: translateX(-50%);
    font-size: 0.80rem;
    font-weight: 600;
    color: #1e293b;
    background: rgba(255,255,255,0.85);
    padding: 2px 10px;
    border-radius: 4px;
    border: 1px solid #e2e8f0;
    pointer-events: none;
    z-index: 10;
  }
  .canvas-hint {
    position: absolute;
    bottom: 6px;
    right: 8px;
    font-size: 0.65rem;
    color: #94a3b8;
    pointer-events: none;
    z-index: 10;
  }
</style>
</head>
<body>

<div class="app-container">
  <!-- Header -->
  <div class="dashboard-header">
    <div>
      <span class="dashboard-title">🦿 OsteoSense</span>
      <span class="dashboard-subtitle"> | Multi-Sensor OA Risk Screening Simulation (Synthetic Telemetry)</span>
    </div>
    <div>
      <span id="status-badge" class="status-badge">● Paused (Manual)</span>
    </div>
  </div>

  <!-- Main Viewport -->
  <div class="main-split">
    <!-- LEFT COLUMN -->
    <div class="left-column">
      <div class="cards-grid">
        <!-- Sub Col 1: Virtual Sensor Data -->
        <div class="sub-col">
          <div id="sensor-card" class="telemetry-card">Loading telemetry...</div>
        </div>

        <!-- Sub Col 2: OA Risk Assessment & Gait Parameters -->
        <div class="sub-col">
          <div id="risk-card" class="risk-card">Loading OA risk...</div>
          <div id="gait-card" class="gait-card">Loading gait parameters...</div>
        </div>
      </div>

      <!-- Controls Panel (Elevated Knee Angle Slider) -->
      <div class="controls-panel">
        <div class="controls-row-top">
          <div class="mode-selector">
            <span style="font-weight:700; color:#1e293b;">Mode:</span>
            <label><input type="radio" name="movement_mode" value="Manual" checked onchange="onModeChange('Manual')"> Manual</label>
            <label><input type="radio" name="movement_mode" value="Walking" onchange="onModeChange('Walking')"> Walking</label>
            <label><input type="radio" name="movement_mode" value="Sit-to-Stand" onchange="onModeChange('Sit-to-Stand')"> Sit-to-Stand</label>
          </div>

          <div class="buttons-group">
            <button id="btn-start" class="btn btn-primary" onclick="onStart()" disabled>Start</button>
            <button id="btn-stop" class="btn" onclick="onStop()" disabled>Stop</button>
            <button id="btn-reset" class="btn" onclick="onReset()">Reset</button>
          </div>
        </div>

        <div class="slider-container">
          <span id="slider-label" class="slider-label">Knee Angle: 20°</span>
          <input type="range" id="knee-slider" class="range-slider" min="0" max="120" step="1" value="20" oninput="onSliderInput(this.value)">
        </div>
      </div>
    </div>

    <!-- RIGHT COLUMN (3D Model) -->
    <div class="right-column">
      <div class="canvas-overlay-title">OsteoSense - Multi-Sensor OA Screening Simulation</div>
      <div id="webgl-container"></div>
      <div class="canvas-hint">Left Drag: Rotate | Right Drag: Pan | Scroll: Zoom</div>
    </div>
  </div>
</div>

<script>
// ============================================================================
// 1. EXACT SYNTHETIC SENSOR & KINEMATIC FORMULAS
// ============================================================================
function calculate_imu_values(angle_deg) {
  const angle = (angle_deg * Math.PI) / 180.0;
  return {
    thigh: [0.05, 0.02, 9.81, 0.0, 0.0, 0.0],
    shin: [
      2.0 * Math.sin(angle),
      0.15 * Math.cos(angle),
      9.81 * Math.cos(angle),
      0.0,
      45.0 * Math.sin(angle),
      0.0
    ]
  };
}

function calculate_fsr_values(angle_deg) {
  const angle = (angle_deg * Math.PI) / 180.0;
  return [
    18.0 + 6.0 * Math.cos(angle),   // FSR 1: Heel
    22.0 + 8.0 * Math.sin(angle),   // FSR 2: Medial midfoot
    20.0 + 5.0 * Math.cos(angle),   // FSR 3: Lateral midfoot
    25.0 + 10.0 * Math.sin(angle),  // FSR 4: Forefoot
    15.0 + 7.0 * Math.sin(angle)    // FSR 5: Toe
  ];
}

function calculate_extra_sensor_values(angle_deg, velocity_deg_s = 0) {
  const angle = (angle_deg * Math.PI) / 180.0;
  const vel = parseFloat(velocity_deg_s) || 0.0;
  const abs_vel_norm = Math.min(Math.abs(vel) / 45.0, 1.5); // Normalized velocity factor

  // Joint angle harmonic response (acoustic resonance / joint surface contact proxy)
  const angle_acoustic = 0.12 * Math.abs(Math.sin(angle * 2.0)) + 0.08 * Math.abs(Math.sin(angle * 3.5));

  // Piezo 1 (Medial Joint Line):
  // Baseline ~0.16. Dynamically responds to flexion velocity and joint contact.
  // Larger transient change during active flexion movement.
  const flexion_bias = vel > 0 ? 0.15 * abs_vel_norm : 0.05 * abs_vel_norm;
  const piezo1 = 0.16 + 0.38 * abs_vel_norm + angle_acoustic + flexion_bias;

  // Piezo 2 (Patellar / Lateral Joint Line):
  // Baseline ~0.14. Dynamically responds to extension / return movement.
  const extension_bias = vel < 0 ? 0.14 * abs_vel_norm : 0.04 * abs_vel_norm;
  const piezo2 = 0.14 + 0.32 * abs_vel_norm + 0.10 * Math.abs(Math.cos(angle)) + extension_bias;

  // MLX90614 simulated peri-patellar skin temperature (°C)
  const temperature = 34.5 + 0.8 * Math.abs(Math.sin(angle));

  return {
    piezo1,
    piezo2,
    temperature
  };
}

function calculate_gait_parameters(angle_deg, velocity_deg_s = 0) {
  const angle = parseFloat(angle_deg);
  const rad = (angle * Math.PI) / 180.0;
  const angular_velocity = Math.abs(velocity_deg_s) > 0.1 ? velocity_deg_s : (45.0 * Math.sin(rad));
  const angular_acceleration = 20.0 * Math.cos(rad);
  const movement_smoothness = Math.max(0.0, 100.0 - Math.min(Math.abs(angular_acceleration) * 1.5, 100.0));
  const fsr = calculate_fsr_values(angle);
  const total_pressure = fsr.reduce((a, b) => a + b, 0);
  const medial_lateral_ratio = fsr[1] / Math.max(fsr[2], 1e-6);
  const heel_loading_ratio = (fsr[0] / Math.max(total_pressure, 1e-6)) * 100.0;
  let stance_ratio = 60.0 - 0.15 * angle;
  stance_ratio = Math.min(Math.max(stance_ratio, 35.0), 65.0);
  const swing_ratio = 100.0 - stance_ratio;

  return {
    rom_proxy: angle,
    angular_velocity,
    angular_acceleration,
    movement_smoothness,
    medial_lateral_ratio,
    total_pressure,
    heel_loading_ratio,
    stance_ratio,
    swing_ratio
  };
}

function calculate_oa_risk(angle_deg, velocity_deg_s = 0) {
  const gait = calculate_gait_parameters(angle_deg, velocity_deg_s);
  const fsr = calculate_fsr_values(angle_deg);
  const extra = calculate_extra_sensor_values(angle_deg, velocity_deg_s);

  let rom_component = 0.0;
  if (angle_deg < 95.0) {
    rom_component = 40.0;
  } else if (angle_deg < 105.0) {
    rom_component = 25.0;
  } else {
    rom_component = 0.0;
  }

  const medial = fsr[1];
  const lateral = fsr[2];
  const pressure_asymmetry = (Math.abs(medial - lateral) / Math.max((medial + lateral) / 2.0, 1e-6)) * 100.0;

  let pressure_component = 0.0;
  if (pressure_asymmetry > 10.0) {
    pressure_component = 30.0;
  } else if (pressure_asymmetry > 6.0) {
    pressure_component = 18.0;
  } else {
    pressure_component = 0.0;
  }

  const smoothness_component = (Math.max(0.0, 80.0 - gait.movement_smoothness) / 80.0) * 20.0;
  const acoustic_level = (extra.piezo1 + extra.piezo2) / 2.0;
  const acoustic_component = Math.min(Math.max((acoustic_level - 0.30) / 0.20 * 5.0, 0.0), 5.0);
  const thermal_component = Math.min(Math.max((extra.temperature - 35.0) / 1.5 * 5.0, 0.0), 5.0);

  let score = rom_component + pressure_component + smoothness_component + acoustic_component + thermal_component;
  score = Math.min(Math.max(score, 0.0), 100.0);

  let level = "LOW";
  if (score < 30.0) {
    level = "LOW";
  } else if (score <= 65.0) {
    level = "MODERATE";
  } else {
    level = "HIGH";
  }

  return {
    score,
    level,
    rom_component,
    pressure_component,
    smoothness_component,
    acoustic_component,
    thermal_component,
    pressure_asymmetry
  };
}

// Continuous natural gait simulation cycles (reaching ~0-2° extension)
function compute_trajectory_angle(frame, mode, manual_angle) {
  let angle = manual_angle;

  if (mode === "Walking") {
    // Continuous natural gait cycle:
    // Heel contact (~2°), loading response (~18°), mid stance (~12°), swing peak flexion (~38°), return (~12°), terminal extension (~2°)
    const t = (frame % 90) / 90.0;
    const phi = t * 2.0 * Math.PI;
    // Harmonic Fourier gait trajectory strictly >= 0° and reaching ~2° extension
    angle = 18.86 
      - 8.15 * Math.cos(phi) 
      - 7.78 * Math.sin(phi) 
      - 7.12 * Math.cos(2.0 * phi) 
      + 6.79 * Math.sin(2.0 * phi) 
      - 1.12 * Math.cos(3.0 * phi) 
      + 0.09 * Math.sin(3.0 * phi);
  } else if (mode === "Sit-to-Stand") {
    // Sit-to-Stand: smooth continuous transition from sitting (85°) to straight standing (1.5°), and return
    const t = (frame % 120) / 120.0;
    const phi = t * 2.0 * Math.PI;
    // Infinitely smooth cosine oscillation between 85° (seated) and 1.5° (standing)
    angle = 43.25 + 41.75 * Math.cos(phi);
  }

  return Math.min(Math.max(angle, 0.0), 120.0);
}


// ============================================================================
// 2. STATE MANAGEMENT & DOM UPDATERS
// ============================================================================
const DEFAULT_ANGLE = 20.0;
let current_angle = DEFAULT_ANGLE;
let manual_angle = DEFAULT_ANGLE;
let last_angle = DEFAULT_ANGLE;
let current_velocity = 0.0;
let movement_mode = "Manual";
let is_running = false;
let sim_frame = 0;
let anim_req_id = null;
let last_input_time = performance.now();
let slider_decay_timer = null;

function pad(num, w, dec) {
  return num.toFixed(dec).padStart(w, " ");
}

function updateTelemetryPanels(angle, velocity = 0) {
  const imu = calculate_imu_values(angle);
  const fsr = calculate_fsr_values(angle);
  const extra = calculate_extra_sensor_values(angle, velocity);
  const gait = calculate_gait_parameters(angle, velocity);
  const risk = calculate_oa_risk(angle, velocity);

  // Panel 1: SENSOR DATA
  const sensorHtml =
`OSTEOSENSE - SENSOR DATA

AS5600 / GONIOMETER
  Knee Angle : ${pad(angle, 5, 1)} deg

THIGH IMU
  Acc  X : ${pad(imu.thigh[0], 5, 2)} m/s2
  Acc  Y : ${pad(imu.thigh[1], 5, 2)} m/s2
  Acc  Z : ${pad(imu.thigh[2], 5, 2)} m/s2
  Gyro X : ${pad(imu.thigh[3], 5, 2)} deg/s
  Gyro Y : ${pad(imu.thigh[4], 5, 2)} deg/s
  Gyro Z : ${pad(imu.thigh[5], 5, 2)} deg/s

SHIN IMU
  Acc  X : ${pad(imu.shin[0], 5, 2)} m/s2
  Acc  Y : ${pad(imu.shin[1], 5, 2)} m/s2
  Acc  Z : ${pad(imu.shin[2], 5, 2)} m/s2
  Gyro X : ${pad(imu.shin[3], 5, 2)} deg/s
  Gyro Y : ${pad(imu.shin[4], 5, 2)} deg/s
  Gyro Z : ${pad(imu.shin[5], 5, 2)} deg/s

PLANTAR FSR ARRAY
  FSR 1 Heel    : ${pad(fsr[0], 5, 2)} N
  FSR 2 Medial  : ${pad(fsr[1], 5, 2)} N
  FSR 3 Lateral : ${pad(fsr[2], 5, 2)} N
  FSR 4 Forefoot: ${pad(fsr[3], 5, 2)} N
  FSR 5 Toe     : ${pad(fsr[4], 5, 2)} N

ACOUSTIC SENSORS
  Piezo 1 Level : ${pad(extra.piezo1, 5, 3)}
  Piezo 2 Level : ${pad(extra.piezo2, 5, 3)}

THERMAL SENSOR
  MLX90614      : ${pad(extra.temperature, 5, 2)} C`;

  document.getElementById("sensor-card").textContent = sensorHtml;

  // Panel 2: OA RISK ASSESSMENT
  const riskBadgeClass = `risk-badge-${risk.level.toLowerCase()}`;
  const riskHtml =
`OA RISK ASSESSMENT [DEMO]
  Risk Score : ${pad(risk.score, 5, 1)} / 100
  Risk Level : <span class="${riskBadgeClass}">${risk.level}</span>

  CONTRIBUTIONS
  ROM/Stiffness      : ${pad(risk.rom_component, 4, 1)}
  Pressure Asymmetry : ${pad(risk.pressure_component, 4, 1)}
  Movement Smoothness: ${pad(risk.smoothness_component, 4, 1)}
  Acoustic Proxy     : ${pad(risk.acoustic_component, 4, 1)}
  Thermal Proxy      : ${pad(risk.thermal_component, 4, 1)}`;

  document.getElementById("risk-card").innerHTML = riskHtml;

  // Panel 3: DERIVED GAIT PARAMETERS
  const gaitHtml =
`DERIVED GAIT PARAMETERS

  Knee ROM Proxy      : ${pad(gait.rom_proxy, 5, 1)} deg
  Angular Velocity    : ${pad(gait.angular_velocity, 5, 2)} deg/s
  Angular Accel       : ${pad(gait.angular_acceleration, 5, 2)} deg/s2
  Movement Smoothness : ${pad(gait.movement_smoothness, 5, 1)} %

  Medial/Lateral Index: ${pad(gait.medial_lateral_ratio, 5, 2)}
  Total FSR Pressure  : ${pad(gait.total_pressure, 5, 1)} N
  Heel Loading Ratio  : ${pad(gait.heel_loading_ratio, 5, 1)} %

  Stance Ratio Proxy  : ${pad(gait.stance_ratio, 5, 1)} %
  Swing Ratio Proxy   : ${pad(gait.swing_ratio, 5, 1)} %`;

  document.getElementById("gait-card").textContent = gaitHtml;
}

function updateControlsState() {
  const btnStart = document.getElementById("btn-start");
  const btnStop = document.getElementById("btn-stop");
  const slider = document.getElementById("knee-slider");

  if (movement_mode === "Manual") {
    btnStart.disabled = true;
    btnStop.disabled = true;
    slider.disabled = false;
  } else {
    btnStart.disabled = false;
    btnStop.disabled = false;
    slider.disabled = true;
  }

  const badge = document.getElementById("status-badge");
  if (is_running) {
    badge.className = "status-badge status-active";
    badge.textContent = `● Running (${movement_mode})`;
  } else {
    badge.className = "status-badge";
    badge.textContent = `● Paused (${movement_mode})`;
  }
}


// ============================================================================
// 3. THREE.JS 3D LOWER-LEG MODEL (BIDIRECTIONAL REAL-TIME KINEMATICS)
// ============================================================================
let scene, camera, renderer, controls;
let shinGroup, gonioLowerArm, gonioArcLine;

const THIGH_LEN = 0.45;
const SHIN_LEN = 0.45;
const THIGH_RAD = 0.075;
const SHIN_RAD = 0.065;
const SHOE_LEN = 0.30;
const SHOE_WIDTH = 0.16;

function createTextSprite(text, fontSize = 28, color = "#1e293b") {
  const canvas = document.createElement("canvas");
  canvas.width = 256;
  canvas.height = 64;
  const ctx = canvas.getContext("2d");
  ctx.font = `bold ${fontSize}px sans-serif`;
  ctx.fillStyle = color;
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(text, 128, 32);

  const texture = new THREE.CanvasTexture(canvas);
  texture.minFilter = THREE.LinearFilter;
  const spriteMaterial = new THREE.SpriteMaterial({ map: texture, depthTest: false });
  const sprite = new THREE.Sprite(spriteMaterial);
  sprite.scale.set(0.18, 0.045, 1.0);
  return sprite;
}

function createCylinderMesh(rTop, rBot, height, colorHex, opacity = 0.85) {
  const geo = new THREE.CylinderGeometry(rTop, rBot, height, 24, 8);
  const mat = new THREE.MeshLambertMaterial({
    color: colorHex,
    transparent: opacity < 1.0,
    opacity: opacity,
    side: THREE.DoubleSide
  });
  return new THREE.Mesh(geo, mat);
}

function createShoeMesh() {
  const group = new THREE.Group();
  const nx = 20, ny = 12;
  const soleGeo = new THREE.PlaneGeometry(SHOE_LEN, SHOE_WIDTH, nx - 1, ny - 1);
  const pos = soleGeo.attributes.position;

  for (let i = 0; i < pos.count; i++) {
    let x = pos.getX(i);
    let y = pos.getY(i);
    let u = (x + SHOE_LEN / 2.0) / SHOE_LEN;
    let width_profile = 0.84 + 0.16 * Math.sin(Math.PI * u);
    y *= width_profile;
    let sole_curve = 0.006 * Math.sin(Math.PI * u);
    pos.setX(i, x + SHOE_LEN / 2.0);
    pos.setY(i, y);
    pos.setZ(i, sole_curve);
  }
  soleGeo.computeVertexNormals();

  const soleMat = new THREE.MeshLambertMaterial({ color: 0x1e293b, side: THREE.DoubleSide });
  const soleMesh = new THREE.Mesh(soleGeo, soleMat);
  group.add(soleMesh);

  // Upper
  const upperGeo = new THREE.PlaneGeometry(SHOE_LEN, SHOE_WIDTH, nx - 1, ny - 1);
  const uPos = upperGeo.attributes.position;
  for (let i = 0; i < uPos.count; i++) {
    let x = uPos.getX(i);
    let y = uPos.getY(i);
    let u = (x + SHOE_LEN / 2.0) / SHOE_LEN;
    let width_profile = 0.84 + 0.16 * Math.sin(Math.PI * u);
    y *= width_profile;
    let toe_rise = 0.035 * Math.pow(Math.min(Math.max((u - 0.68) / 0.32, 0), 1), 2);
    let heel_raise = 0.012 * Math.exp(-Math.pow((u - 0.08) / 0.16, 2));
    let upper_height = 0.075;
    let side_factor = 1.0 - 0.18 * Math.pow(Math.abs(y) / (SHOE_WIDTH / 2.0), 2);
    let z = 0.028 + (upper_height + toe_rise + heel_raise) * side_factor;
    uPos.setX(i, x + SHOE_LEN / 2.0);
    uPos.setY(i, y);
    uPos.setZ(i, z);
  }
  upperGeo.computeVertexNormals();
  const upperMat = new THREE.MeshLambertMaterial({ color: 0x94a3b8, transparent: true, opacity: 0.90, side: THREE.DoubleSide });
  const upperMesh = new THREE.Mesh(upperGeo, upperMat);
  group.add(upperMesh);

  return group;
}

function init3DScene() {
  const container = document.getElementById("webgl-container");
  const width = container.clientWidth || 500;
  const height = container.clientHeight || 550;

  scene = new THREE.Scene();
  scene.background = new THREE.Color(0xf8fafc);

  camera = new THREE.PerspectiveCamera(38, width / height, 0.05, 20.0);
  camera.position.set(1.5, -1.5, 0.5);
  camera.up.set(0, 0, 1);

  renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setSize(width, height);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  container.appendChild(renderer.domElement);

  controls = new THREE.OrbitControls(camera, renderer.domElement);
  controls.target.set(0.1, -0.05, -0.45);
  controls.enableDamping = true;
  controls.dampingFactor = 0.08;

  // Lighting
  const ambientLight = new THREE.AmbientLight(0xffffff, 0.75);
  scene.add(ambientLight);

  const dirLight1 = new THREE.DirectionalLight(0xffffff, 0.7);
  dirLight1.position.set(3, -2, 4);
  scene.add(dirLight1);

  const dirLight2 = new THREE.DirectionalLight(0xffffff, 0.35);
  dirLight2.position.set(-3, 2, -2);
  scene.add(dirLight2);

  // Ground Grid
  const grid = new THREE.GridHelper(1.8, 18, 0xcbd5e1, 0xe2e8f0);
  grid.position.set(0.2, 0, -1.1);
  grid.rotation.x = Math.PI / 2;
  scene.add(grid);

  // --------------------------------------------------------------------------
  // FIXED SEGMENTS (HIP, THIGH, THIGH STRAP, THIGH IMU, KNEE SLEEVE, EXTRA SENSORS)
  // --------------------------------------------------------------------------
  // Thigh
  const thigh = createCylinderMesh(THIGH_RAD, THIGH_RAD, THIGH_LEN, 0x4682b4, 0.80);
  thigh.position.set(0, 0, -THIGH_LEN / 2.0);
  thigh.rotation.x = Math.PI / 2;
  scene.add(thigh);

  // Thigh Strap
  const thighStrap = createCylinderMesh(0.087, 0.087, 0.055, 0x1e293b, 0.85);
  thighStrap.position.set(0, 0, -0.12);
  thighStrap.rotation.x = Math.PI / 2;
  scene.add(thighStrap);

  // Thigh IMU
  const thighImuGeo = new THREE.BoxGeometry(0.055, 0.035, 0.025);
  const thighImuMat = new THREE.MeshLambertMaterial({ color: 0x0f172a });
  const thighImu = new THREE.Mesh(thighImuGeo, thighImuMat);
  thighImu.position.set(0.0, -0.08, -0.22);
  scene.add(thighImu);
  const thighImuLbl = createTextSprite("THIGH IMU", 22, "#0f172a");
  thighImuLbl.position.set(0.06, -0.08, -0.22);
  scene.add(thighImuLbl);

  // Knee Sleeve
  const kneeSleeve = createCylinderMesh(0.105, 0.105, 0.20, 0x696969, 0.35);
  kneeSleeve.position.set(0, 0, -THIGH_LEN);
  kneeSleeve.rotation.x = Math.PI / 2;
  scene.add(kneeSleeve);

  // Knee Joint Axis Marker
  const kneeAxisGeo = new THREE.SphereGeometry(0.016, 16, 16);
  const kneeAxisMat = new THREE.MeshLambertMaterial({ color: 0x0f172a });
  const kneeAxis = new THREE.Mesh(kneeAxisGeo, kneeAxisMat);
  kneeAxis.position.set(0, -0.105, -THIGH_LEN);
  scene.add(kneeAxis);

  // Piezo 1 & 2
  const piezoGeo = new THREE.SphereGeometry(0.012, 14, 14);
  const piezoMat = new THREE.MeshLambertMaterial({ color: 0xff8c00 });

  const p1 = new THREE.Mesh(piezoGeo, piezoMat);
  p1.position.set(0.075, -0.125, -THIGH_LEN + 0.055);
  scene.add(p1);
  const p1Lbl = createTextSprite("PIEZO 1", 20, "#c2410c");
  p1Lbl.position.set(0.12, -0.125, -THIGH_LEN + 0.055);
  scene.add(p1Lbl);

  const p2 = new THREE.Mesh(piezoGeo, piezoMat);
  p2.position.set(-0.075, -0.125, -THIGH_LEN - 0.055);
  scene.add(p2);
  const p2Lbl = createTextSprite("PIEZO 2", 20, "#c2410c");
  p2Lbl.position.set(-0.12, -0.125, -THIGH_LEN - 0.055);
  scene.add(p2Lbl);

  // MLX90614 Thermal
  const thermGeo = new THREE.SphereGeometry(0.013, 14, 14);
  const thermMat = new THREE.MeshLambertMaterial({ color: 0xdc143c });
  const therm = new THREE.Mesh(thermGeo, thermMat);
  therm.position.set(0.0, -0.145, -THIGH_LEN + 0.075);
  scene.add(therm);
  const thermLbl = createTextSprite("MLX90614", 20, "#b91c1c");
  thermLbl.position.set(0.055, -0.145, -THIGH_LEN + 0.075);
  scene.add(thermLbl);

  // Goniometer Stationary Pivot & Upper Arm
  const gonioPivotPos = new THREE.Vector3(0.0, -0.135, -THIGH_LEN);
  const gonioPivotMesh = new THREE.Mesh(new THREE.SphereGeometry(0.014, 16, 16), new THREE.MeshLambertMaterial({ color: 0x0284c7 }));
  gonioPivotMesh.position.copy(gonioPivotPos);
  scene.add(gonioPivotMesh);

  // Upper Arm Line
  const upperArmGeo = new THREE.BufferGeometry().setFromPoints([
    gonioPivotPos,
    new THREE.Vector3(gonioPivotPos.x, gonioPivotPos.y, gonioPivotPos.z + 0.16)
  ]);
  const gonioMat = new THREE.LineBasicMaterial({ color: 0x0f172a, linewidth: 4 });
  const upperArm = new THREE.Line(upperArmGeo, gonioMat);
  scene.add(upperArm);

  // Dynamic Goniometer Lower Arm
  const lowerArmGeo = new THREE.BufferGeometry().setFromPoints([
    gonioPivotPos,
    new THREE.Vector3(gonioPivotPos.x + 0.16 * Math.sin(0.35), gonioPivotPos.y, gonioPivotPos.z - 0.16 * Math.cos(0.35))
  ]);
  gonioLowerArm = new THREE.Line(lowerArmGeo, gonioMat);
  scene.add(gonioLowerArm);

  // Dynamic Arc
  const arcGeo = new THREE.BufferGeometry();
  gonioArcLine = new THREE.Line(arcGeo, new THREE.LineBasicMaterial({ color: 0x0284c7, linewidth: 3 }));
  scene.add(gonioArcLine);

  // Text Labels
  const gonioLbl = createTextSprite("GONIOMETER", 22, "#0284c7");
  gonioLbl.position.set(gonioPivotPos.x + 0.06, gonioPivotPos.y, gonioPivotPos.z + 0.08);
  scene.add(gonioLbl);

  const thighLbl = createTextSprite("THIGH", 24, "#334155");
  thighLbl.position.set(0, 0, 0.04);
  scene.add(thighLbl);

  const sleeveLbl = createTextSprite("KNEE SLEEVE", 22, "#334155");
  sleeveLbl.position.set(0.12, 0.01, -THIGH_LEN + 0.02);
  scene.add(sleeveLbl);

  // --------------------------------------------------------------------------
  // ROTATING SHIN JOINT GROUP (PIVOT AT KNEE: [0, 0, -0.45])
  // --------------------------------------------------------------------------
  shinGroup = new THREE.Group();
  shinGroup.position.set(0, 0, -THIGH_LEN);
  scene.add(shinGroup);

  // Shin Cylinder (extending along -Z in local shinGroup)
  const shin = createCylinderMesh(SHIN_RAD, SHIN_RAD, SHIN_LEN, 0x2e8b57, 0.80);
  shin.position.set(0, 0, -SHIN_LEN / 2.0);
  shin.rotation.x = Math.PI / 2;
  shinGroup.add(shin);

  // Shin Strap
  const shinStrap = createCylinderMesh(0.078, 0.078, 0.055, 0x1e293b, 0.85);
  shinStrap.position.set(0, 0, -SHIN_LEN * 0.65);
  shinStrap.rotation.x = Math.PI / 2;
  shinGroup.add(shinStrap);

  // Shin IMU
  const shinImu = new THREE.Mesh(new THREE.BoxGeometry(0.055, 0.035, 0.025), new THREE.MeshLambertMaterial({ color: 0x0f172a }));
  shinImu.position.set(0.0, -0.08, -SHIN_LEN * 0.35);
  shinGroup.add(shinImu);
  const shinImuLbl = createTextSprite("SHIN IMU", 22, "#0f172a");
  shinImuLbl.position.set(0.06, -0.08, -SHIN_LEN * 0.35);
  shinGroup.add(shinImuLbl);

  // Ankle Connector & Node
  const anklePointRel = new THREE.Vector3(0.015, 0.0, -SHIN_LEN - 0.055);
  const shoeStartRel = new THREE.Vector3(0.030, 0.0, -SHIN_LEN - 0.080);

  const ankleConn = createCylinderMesh(0.035, 0.035, 0.055, 0x0f172a, 0.95);
  ankleConn.position.set(0.007, 0, -SHIN_LEN - 0.027);
  shinGroup.add(ankleConn);

  const ankleNode = new THREE.Mesh(new THREE.SphereGeometry(0.020, 16, 16), new THREE.MeshLambertMaterial({ color: 0x0f172a }));
  ankleNode.position.copy(anklePointRel);
  shinGroup.add(ankleNode);

  const ankleLbl = createTextSprite("ANKLE", 22, "#334155");
  ankleLbl.position.set(anklePointRel.x + 0.06, anklePointRel.y, anklePointRel.z + 0.04);
  shinGroup.add(ankleLbl);

  // 3D Shoe
  const shoe = createShoeMesh();
  shoe.position.copy(shoeStartRel);
  shinGroup.add(shoe);

  const shoeLbl = createTextSprite("SHOE", 22, "#334155");
  shoeLbl.position.set(shoeStartRel.x + SHOE_LEN * 0.55, shoeStartRel.y, shoeStartRel.z - 0.04);
  shinGroup.add(shoeLbl);

  // --------------------------------------------------------------------------
  // EXACTLY 5 PLANTAR FSR SENSORS (ON BOTTOM SURFACE OF SHOE SOLE)
  // --------------------------------------------------------------------------
  const fsrMat = new THREE.MeshLambertMaterial({ color: 0xef4444 });
  const fsrGeo = new THREE.CylinderGeometry(0.013, 0.013, 0.004, 16);

  // Plantar sole distribution (Heel, Medial Midfoot, Lateral Midfoot, Forefoot, Toe)
  const plantarFSRs = [
    { label: "FSR 1", pos: new THREE.Vector3(0.045, 0.0, -0.003) },
    { label: "FSR 2", pos: new THREE.Vector3(0.125, 0.055, -0.003) },
    { label: "FSR 3", pos: new THREE.Vector3(0.125, -0.055, -0.003) },
    { label: "FSR 4", pos: new THREE.Vector3(0.210, 0.035, 0.000) },
    { label: "FSR 5", pos: new THREE.Vector3(0.275, 0.0, 0.005) }
  ];

  plantarFSRs.forEach(f => {
    const fsrMesh = new THREE.Mesh(fsrGeo, fsrMat);
    fsrMesh.rotation.x = Math.PI / 2;
    const p = new THREE.Vector3().addVectors(shoeStartRel, f.pos);
    fsrMesh.position.copy(p);
    shinGroup.add(fsrMesh);

    const fLbl = createTextSprite(f.label, 18, "#dc2626");
    fLbl.position.set(p.x, p.y, p.z - 0.022);
    shinGroup.add(fLbl);
  });

  // Apply Initial Reference Angle: 20°
  applyKneeAngle(current_angle);

  // Responsive Resize
  window.addEventListener("resize", onWindowResize);

  // Start Render Loop
  renderScene();
}

function applyKneeAngle(angle_deg) {
  const rad = (angle_deg * Math.PI) / 180.0;

  // 1. Pure 2D Sagittal-plane circular arc rotation around Knee Joint (Y-axis)
  // Negative Y-rotation in Three.js swings the lower leg forward (+X) around (0,0,-THIGH_LEN)
  // At angle = 0°, leg is vertically straight down.
  // At angle = 20°, leg is flexed forward in default resting posture.
  // At angle = 60°, leg is flexed further forward in smooth arc.
  if (shinGroup) {
    shinGroup.rotation.y = -rad;
  }

  // 2. Goniometer Lower Arm (follows same forward rotational arc)
  if (gonioLowerArm) {
    const gonioPivotPos = new THREE.Vector3(0.0, -0.135, -THIGH_LEN);
    const endPos = new THREE.Vector3(
      gonioPivotPos.x + 0.16 * Math.sin(rad),
      gonioPivotPos.y,
      gonioPivotPos.z - 0.16 * Math.cos(rad)
    );
    gonioLowerArm.geometry.setFromPoints([gonioPivotPos, endPos]);
  }

  // 3. Goniometer Angle Arc (arc in XZ plane from -PI/2 to -PI/2 + rad)
  if (gonioArcLine) {
    const gonioPivotPos = new THREE.Vector3(0.0, -0.135, -THIGH_LEN);
    const arcPoints = [];
    const nSteps = 24;
    const arcRadius = 0.075;
    for (let i = 0; i <= nSteps; i++) {
      let t = i / nSteps;
      let a = -Math.PI / 2.0 + t * rad;
      arcPoints.push(new THREE.Vector3(
        gonioPivotPos.x + arcRadius * Math.cos(a),
        gonioPivotPos.y - 0.005,
        gonioPivotPos.z + arcRadius * Math.sin(a)
      ));
    }
    gonioArcLine.geometry.setFromPoints(arcPoints);
  }
}

function onWindowResize() {
  const container = document.getElementById("webgl-container");
  if (!container || !renderer || !camera) return;
  const width = container.clientWidth;
  const height = container.clientHeight;
  camera.aspect = width / height;
  camera.updateProjectionMatrix();
  renderer.setSize(width, height);
}

function renderScene() {
  requestAnimationFrame(renderScene);
  if (controls) controls.update();
  if (renderer && scene && camera) {
    renderer.render(scene, camera);
  }
}


// ============================================================================
// 4. USER INTERACTION & ANIMATION CONTROLLER
// ============================================================================
function setKneeAngle(angle, velocity = 0) {
  current_angle = parseFloat(angle);
  document.getElementById("slider-label").textContent = `Knee Angle: ${current_angle.toFixed(0)}°`;
  document.getElementById("knee-slider").value = current_angle;
  applyKneeAngle(current_angle);
  updateTelemetryPanels(current_angle, velocity);
}

function onSliderInput(val) {
  const now = performance.now();
  const dt = Math.max((now - last_input_time) / 1000.0, 0.016);
  last_input_time = now;

  manual_angle = parseFloat(val);
  const raw_vel = (manual_angle - last_angle) / dt;
  current_velocity = current_velocity * 0.4 + raw_vel * 0.6;
  last_angle = manual_angle;

  setKneeAngle(manual_angle, current_velocity);

  if (slider_decay_timer) clearTimeout(slider_decay_timer);
  slider_decay_timer = setTimeout(() => {
    current_velocity = 0.0;
    updateTelemetryPanels(manual_angle, 0.0);
  }, 100);
}

function onModeChange(mode) {
  movement_mode = mode;
  if (mode === "Manual") {
    is_running = false;
    if (anim_req_id) {
      cancelAnimationFrame(anim_req_id);
      anim_req_id = null;
    }
    last_angle = manual_angle;
    current_velocity = 0.0;
    setKneeAngle(manual_angle, 0.0);
  }
  updateControlsState();
}

function onStart() {
  if (movement_mode === "Manual") return;
  is_running = true;
  updateControlsState();
  startAnimationLoop();
}

function onStop() {
  is_running = false;
  if (anim_req_id) {
    cancelAnimationFrame(anim_req_id);
    anim_req_id = null;
  }
  current_velocity = 0.0;
  updateTelemetryPanels(current_angle, 0.0);
  updateControlsState();
}

function onReset() {
  is_running = false;
  if (anim_req_id) {
    cancelAnimationFrame(anim_req_id);
    anim_req_id = null;
  }
  movement_mode = "Manual";
  document.querySelector("input[value='Manual']").checked = true;
  manual_angle = DEFAULT_ANGLE;
  last_angle = DEFAULT_ANGLE;
  current_velocity = 0.0;
  sim_frame = 0;
  setKneeAngle(DEFAULT_ANGLE, 0.0);
  updateControlsState();
}

function startAnimationLoop() {
  if (anim_req_id) cancelAnimationFrame(anim_req_id);
  let last_loop_time = performance.now();

  function loop(now) {
    if (is_running && movement_mode !== "Manual") {
      const dt = Math.max((now - last_loop_time) / 1000.0, 0.001);
      last_loop_time = now;

      sim_frame += 1;
      const angle = compute_trajectory_angle(sim_frame, movement_mode, manual_angle);
      const vel = (angle - last_angle) / dt;
      current_velocity = current_velocity * 0.5 + vel * 0.5;
      last_angle = angle;

      setKneeAngle(angle, current_velocity);
    }
    if (is_running) {
      anim_req_id = requestAnimationFrame(loop);
    }
  }
  last_loop_time = performance.now();
  anim_req_id = requestAnimationFrame(loop);
}

// Initial Setup
window.onload = () => {
  init3DScene();
  updateTelemetryPanels(DEFAULT_ANGLE);
  updateControlsState();
};
</script>

</body>
</html>
"""

# Render embedded full-screen dashboard component
components.html(DASHBOARD_HTML, height=700, scrolling=False)
