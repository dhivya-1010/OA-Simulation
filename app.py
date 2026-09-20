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
<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/loaders/GLTFLoader.js"></script>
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
let shinGroup, footGroup, as5600PointerMesh;

const THIGH_LEN = 0.45;
const SHIN_LEN = 0.45;
const THIGH_RAD = 0.075;
const SHIN_RAD = 0.065;
const SHOE_LEN = 0.30;
const SHOE_WIDTH = 0.14;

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
  const spriteMaterial = new THREE.SpriteMaterial({ map: texture, depthTest: true });
  const sprite = new THREE.Sprite(spriteMaterial);
  sprite.scale.set(0.18, 0.045, 1.0);
  return sprite;
}

// Goniometer Dial Face Texture (Tick marks, degree indicators, central hub)
function createGoniometerDialTexture() {
  const canvas = document.createElement("canvas");
  canvas.width = 256;
  canvas.height = 256;
  const ctx = canvas.getContext("2d");

  // Dial background
  ctx.fillStyle = "#0f172a";
  ctx.beginPath();
  ctx.arc(128, 128, 124, 0, 2 * Math.PI);
  ctx.fill();

  // Outer bezel ring
  ctx.strokeStyle = "#334155";
  ctx.lineWidth = 6;
  ctx.stroke();

  // Degree tick marks
  for (let i = 0; i < 36; i++) {
    const angle = (i * 10 * Math.PI) / 180;
    const isMajor = i % 3 === 0;
    const r1 = isMajor ? 88 : 98;
    const r2 = 114;
    ctx.lineWidth = isMajor ? 4 : 2;
    ctx.strokeStyle = isMajor ? "#38bdf8" : "#94a3b8";
    ctx.beginPath();
    ctx.moveTo(128 + r1 * Math.cos(angle), 128 + r1 * Math.sin(angle));
    ctx.lineTo(128 + r2 * Math.cos(angle), 128 + r2 * Math.sin(angle));
    ctx.stroke();
  }

  // Inner dial circle
  ctx.fillStyle = "#1e293b";
  ctx.beginPath();
  ctx.arc(128, 128, 48, 0, 2 * Math.PI);
  ctx.fill();
  ctx.strokeStyle = "#0284c7";
  ctx.lineWidth = 3;
  ctx.stroke();

  // Center pointer indicator notch
  ctx.strokeStyle = "#ef4444";
  ctx.lineWidth = 4;
  ctx.beginPath();
  ctx.moveTo(128, 80);
  ctx.lineTo(128, 48);
  ctx.stroke();

  const texture = new THREE.CanvasTexture(canvas);
  return texture;
}

// ============================================================================
// REALISTIC ANATOMICAL HUMAN LEG & WEARABLE HARDWARE PROCEDURAL GENERATORS
// ============================================================================

// 1. Human Thigh (Quadriceps, Hamstrings, IT Band, Supracondylar Taper)
function createRealisticThighMesh(skinMaterial) {
  // Continuous skin silhouette: broad upper thigh, soft quadriceps fullness,
  // and a controlled taper into the knee. Wearables remain separate/unchanged.
  const nRings = 72, nSegs = 56, thighLen = 0.44;
  const geo = new THREE.BufferGeometry();
  const positions = [], indices = [];

  for (let i = 0; i <= nRings; i++) {
    const u = i / nRings;
    const z = -u * thighLen;

    // Profile is deliberately fuller through the upper/mid thigh and
    // narrower at the distal end, avoiding a straight cylinder appearance.
    const upperMass = Math.exp(-Math.pow((u - 0.22) / 0.30, 2));
    const distalTaper = Math.exp(-Math.pow((u - 0.96) / 0.10, 2));
    const rx = 0.070 + 0.024 * upperMass - 0.010 * u + 0.006 * distalTaper;
    const ry = 0.066 + 0.021 * upperMass - 0.008 * u + 0.004 * distalTaper;
    const cx = 0.006 + 0.006 * Math.sin(Math.PI * u) - 0.004 * u;
    const cy = 0.002 * Math.sin(Math.PI * u);

    for (let j = 0; j <= nSegs; j++) {
      const t = (j % nSegs) * 2 * Math.PI / nSegs;
      const c = Math.cos(t), s = Math.sin(t);
      const quad = 1 + 0.075 * Math.max(0, c) * Math.sin(Math.PI * u);
      const hamstring = 1 + 0.065 * Math.max(0, -c) * upperMass;
      const innerOuter = 1 + 0.025 * Math.cos(2 * t) * Math.sin(Math.PI * u);
      positions.push(
        cx + rx * c * quad * hamstring * innerOuter,
        cy + ry * s * innerOuter,
        z
      );
    }
  }

  for (let i = 0; i < nRings; i++) {
    for (let j = 0; j < nSegs; j++) {
      const a = i * (nSegs + 1) + j;
      const b = (i + 1) * (nSegs + 1) + j;
      const c = (i + 1) * (nSegs + 1) + j + 1;
      const d = i * (nSegs + 1) + j + 1;
      indices.push(a, b, d, b, c, d);
    }
  }

  geo.setAttribute("position", new THREE.Float32BufferAttribute(positions, 3));
  geo.setIndex(indices);
  geo.computeVertexNormals();

  const mesh = new THREE.Mesh(geo, skinMaterial);

  // Soft, rounded proximal cap; same attachment point as the original.
  const capGeo = new THREE.SphereGeometry(0.082, 32, 24);
  capGeo.scale(1.0, 0.94, 0.48);
  const cap = new THREE.Mesh(capGeo, skinMaterial);
  cap.position.set(0.006, 0, 0.006);
  mesh.add(cap);

  return mesh;
}

// 2. Anatomical Knee Joint & Patella Region
function createRealisticKneeJoint(skinMaterial) {
  const kneeGroup = new THREE.Group();

  // Rounded joint envelope blends the thigh into the upper shin.
  // Coordinates are intentionally kept compatible with the existing
  // kneeGroup.position and sleeve/device hierarchy.
  const jointGeo = new THREE.SphereGeometry(0.074, 32, 24);
  jointGeo.scale(1.0, 1.12, 0.92);
  const joint = new THREE.Mesh(jointGeo, skinMaterial);
  joint.position.set(0.008, 0, -0.45);
  kneeGroup.add(joint);

  // Patella: a flattened anatomical oval on the anterior (+X / toe-facing)
  // side, not a round ball sticking out sideways.
  const patellaGeo = new THREE.SphereGeometry(0.031, 32, 24);
  patellaGeo.scale(0.48, 1.02, 1.22);
  const patella = new THREE.Mesh(patellaGeo, skinMaterial);
  patella.position.set(0.078, 0, -0.45);
  kneeGroup.add(patella);

  // Gentle medial/lateral condylar fullness at the joint line.
  const condyleGeo = new THREE.SphereGeometry(0.036, 24, 20);
  condyleGeo.scale(0.90, 0.90, 1.05);
  const medial = new THREE.Mesh(condyleGeo, skinMaterial);
  medial.position.set(0.006, 0.047, -0.452);
  kneeGroup.add(medial);

  const lateral = new THREE.Mesh(condyleGeo, skinMaterial);
  lateral.position.set(0.006, -0.047, -0.452);
  kneeGroup.add(lateral);

  return kneeGroup;
}

// 3. Anatomical Shin / Lower Leg (Gastrocnemius, Soleus, Tibial Crest, Achilles, Malleoli)
function createRealisticShinMesh(skinMaterial) {
  // Calf belly sits posteriorly (-X), while the tibial side stays smoother
  // and the lower leg narrows naturally toward the ankle.
  const nRings = 72, nSegs = 56, shinLen = 0.45;
  const geo = new THREE.BufferGeometry();
  const positions = [], indices = [];

  for (let i = 0; i <= nRings; i++) {
    const u = i / nRings; // 0 = knee, 1 = ankle
    const z = -u * shinLen;
    // Soft, blended calf contour: reduce the abrupt bulge just below the
    // knee sleeve while retaining a natural posterior calf shape.
    const calf = Math.exp(-Math.pow((u - 0.34) / 0.27, 2));
    const upperKnee = Math.exp(-Math.pow(u / 0.16, 2));
    const ankle = Math.exp(-Math.pow((u - 0.94) / 0.07, 2));

    // Smaller, broader radius changes avoid a localized swollen-looking bump.
    const rx = 0.046 + 0.011 * calf + 0.005 * upperKnee - 0.015 * u + 0.003 * ankle;
    const ry = 0.043 + 0.008 * calf + 0.004 * upperKnee - 0.013 * u + 0.004 * ankle;
    const cx = -0.010 * calf + 0.002 * Math.sin(Math.PI * u);
    const cy = 0.002 * Math.sin(Math.PI * u);

    for (let j = 0; j <= nSegs; j++) {
      const t = (j % nSegs) * 2 * Math.PI / nSegs;
      const c = Math.cos(t), s = Math.sin(t);

      // More volume behind the tibia; a restrained front ridge and
      // posterior Achilles narrowing produce a less tube-like profile.
      const calfBack = 1 + 0.10 * Math.max(0, -c) * calf;
      const tibialFront = 1 - 0.045 * Math.max(0, c);
      const achilles = u > 0.58
        ? 1 - 0.14 * Math.sin(Math.PI * (u - 0.58) / 0.42) * Math.max(0, -c)
        : 1;
      const ankleContour = 1 + 0.07 * ankle * Math.abs(s);

      positions.push(
        cx + rx * c * calfBack * tibialFront * achilles,
        cy + ry * s * ankleContour,
        z
      );
    }
  }

  for (let i = 0; i < nRings; i++) {
    for (let j = 0; j < nSegs; j++) {
      const a = i * (nSegs + 1) + j;
      const b = (i + 1) * (nSegs + 1) + j;
      const c = (i + 1) * (nSegs + 1) + j + 1;
      const d = i * (nSegs + 1) + j + 1;
      indices.push(a, b, d, b, c, d);
    }
  }

  geo.setAttribute("position", new THREE.Float32BufferAttribute(positions, 3));
  geo.setIndex(indices);
  geo.computeVertexNormals();
  return new THREE.Mesh(geo, skinMaterial);
}

// 4. Anatomical Foot & Wearable Assessment Athletic Sneaker (High-Fidelity)
function createRealisticFootAndShoe(skinMaterial) {
  footGroup = new THREE.Group();
  // Pivot at anatomical ankle joint center
  footGroup.position.set(0.010, 0.0, -0.450);

  // Curated Athletic Runner Materials (Matching reference image Asics style)
  const soleWhiteMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.40 });
  const soleTreadMat = new THREE.MeshStandardMaterial({ color: 0x0f172a, roughness: 0.90 });
  const meshUpperMat = new THREE.MeshStandardMaterial({ color: 0x475569, roughness: 0.65 });
  const overlayDarkMat = new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.50 });
  const navyStripeMat = new THREE.MeshStandardMaterial({ color: 0x090d16, roughness: 0.35, metalness: 0.20 });
  const accentBlueMat = new THREE.MeshStandardMaterial({ color: 0x0284c7, roughness: 0.30, metalness: 0.50 });
  const laceMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.25 });
  const collarPaddingMat = new THREE.MeshStandardMaterial({ color: 0x090d16, roughness: 0.85 });

  // 1. Seamless Anatomical Ankle Capsule (Spherically symmetric pivot preventing gaps during flexion)
  const ankleJointGeo = new THREE.SphereGeometry(0.038, 24, 20);
  ankleJointGeo.scale(1.0, 0.88, 1.05);
  const ankleJointMesh = new THREE.Mesh(ankleJointGeo, skinMaterial);
  ankleJointMesh.position.set(0.005, 0.0, -0.005);
  footGroup.add(ankleJointMesh);

  // 2. Anatomical Shoe Last Footprint Shape (Contoured 2D profile on X-Y plane)
  const soleShape = new THREE.Shape();
  soleShape.moveTo(-0.075, 0.000);
  soleShape.bezierCurveTo(-0.075, -0.038, -0.055, -0.048, -0.020, -0.048); // lateral heel
  soleShape.bezierCurveTo(0.010, -0.048, 0.040, -0.050, 0.070, -0.053);   // lateral midfoot
  soleShape.bezierCurveTo(0.110, -0.056, 0.150, -0.052, 0.180, -0.034);   // lateral forefoot
  soleShape.bezierCurveTo(0.198, -0.022, 0.208, -0.010, 0.208, 0.000);    // toe tip
  soleShape.bezierCurveTo(0.208, 0.012, 0.198, 0.026, 0.178, 0.038);     // medial toe
  soleShape.bezierCurveTo(0.145, 0.055, 0.105, 0.058, 0.070, 0.052);      // medial ball flare
  soleShape.bezierCurveTo(0.035, 0.044, 0.005, 0.036, -0.020, 0.038);     // medial arch
  soleShape.bezierCurveTo(-0.055, 0.042, -0.075, 0.034, -0.075, 0.000);    // medial heel

  // Apply upward toe rocker / toe spring curve to shoe geometries
  function applyToeRocker(geometry, rockerStartX = 0.070, maxRocker = 0.014) {
    const pos = geometry.attributes.position;
    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i);
      if (x > rockerStartX) {
        const t = (x - rockerStartX) / (0.208 - rockerStartX);
        pos.setZ(i, pos.getZ(i) + t * t * maxRocker);
      }
    }
    geometry.computeVertexNormals();
  }

  // A. Outsole Tread (Durable dark rubber bottom layer)
  const treadSettings = { depth: 0.008, bevelEnabled: true, bevelThickness: 0.002, bevelSize: 0.002, bevelSegments: 2 };
  const treadGeo = new THREE.ExtrudeGeometry(soleShape, treadSettings);
  applyToeRocker(treadGeo, 0.070, 0.014);
  const treadMesh = new THREE.Mesh(treadGeo, soleTreadMat);
  treadMesh.position.set(0, 0, -0.072);
  footGroup.add(treadMesh);

  // B. Cushioned EVA Midsole (Sculpted athletic white sole with lateral chamfer)
  const midsoleSettings = { depth: 0.026, bevelEnabled: true, bevelThickness: 0.004, bevelSize: 0.003, bevelSegments: 3 };
  const midsoleGeo = new THREE.ExtrudeGeometry(soleShape, midsoleSettings);
  applyToeRocker(midsoleGeo, 0.070, 0.014);
  const midsoleMesh = new THREE.Mesh(midsoleGeo, soleWhiteMat);
  midsoleMesh.position.set(0, 0, -0.064);
  footGroup.add(midsoleMesh);

  // Midsole Lateral Shock Gel Cushion Wedge (Runner styling)
  const gelGeo = new THREE.BoxGeometry(0.042, 0.006, 0.012);
  const gelMesh = new THREE.Mesh(gelGeo, accentBlueMat);
  gelMesh.position.set(-0.025, -0.049, -0.052);
  footGroup.add(gelMesh);

  // C. Upper Body (Athletic Slate-Grey Technical Mesh)
  const upperGeo = new THREE.BufferGeometry();
  const uRings = 24;
  const uSegs = 28;
  const uPos = [];
  const uIdx = [];

  for (let i = 0; i <= uRings; i++) {
    const u = i / uRings; // 0 at heel (-0.070), 1 at toe tip (+0.202)
    const x = -0.070 + u * (0.202 - (-0.070));
    
    let w = 0.045;
    let h = 0.055;
    let zBase = -0.038;

    if (u < 0.35) {
      // Heel to ankle region
      w = 0.042 + 0.008 * (u / 0.35);
      h = 0.055 - 0.005 * (u / 0.35);
    } else if (u < 0.70) {
      // Midfoot to ball
      const t = (u - 0.35) / 0.35;
      w = 0.050 + 0.004 * Math.sin(t * Math.PI);
      h = 0.050 - 0.018 * t;
    } else {
      // Ball to toe box
      const t = (u - 0.70) / 0.30;
      w = 0.054 * (1.0 - 0.38 * t);
      h = 0.032 * (1.0 - 0.45 * t);
    }

    if (x > 0.070) {
      const tr = Math.pow((x - 0.070) / 0.132, 2) * 0.014;
      zBase += tr;
    }

    for (let j = 0; j <= uSegs; j++) {
      const theta = (j % uSegs) * (2.0 * Math.PI / uSegs);
      const cosT = Math.cos(theta);
      const sinT = Math.sin(theta);

      const y = w * sinT;
      const z = zBase + Math.max(0.0, cosT) * h;
      uPos.push(x, y, z);
    }
  }

  for (let i = 0; i < uRings; i++) {
    for (let j = 0; j < uSegs; j++) {
      const a = i * (uSegs + 1) + j;
      const b = (i + 1) * (uSegs + 1) + j;
      const c = (i + 1) * (uSegs + 1) + (j + 1);
      const d = i * (uSegs + 1) + (j + 1);
      uIdx.push(a, b, d);
      uIdx.push(b, c, d);
    }
  }

  upperGeo.setAttribute("position", new THREE.Float32BufferAttribute(uPos, 3));
  upperGeo.setIndex(uIdx);
  upperGeo.computeVertexNormals();
  const upperMesh = new THREE.Mesh(upperGeo, meshUpperMat);
  footGroup.add(upperMesh);

  // D. Dark Reinforced Mudguard Trim (Lower perimeter wrapping the toe & ball)
  const randShape = new THREE.Shape();
  randShape.moveTo(0.060, -0.052);
  randShape.bezierCurveTo(0.110, -0.056, 0.150, -0.052, 0.180, -0.034);
  randShape.bezierCurveTo(0.198, -0.022, 0.208, -0.010, 0.208, 0.000);
  randShape.bezierCurveTo(0.208, 0.012, 0.198, 0.026, 0.178, 0.038);
  randShape.bezierCurveTo(0.145, 0.055, 0.105, 0.058, 0.060, 0.052);
  randShape.lineTo(0.060, 0.040);
  randShape.bezierCurveTo(0.100, 0.046, 0.135, 0.042, 0.165, 0.028);
  randShape.bezierCurveTo(0.185, 0.018, 0.192, 0.008, 0.192, 0.000);
  randShape.bezierCurveTo(0.192, -0.008, 0.185, -0.018, 0.165, -0.026);
  randShape.bezierCurveTo(0.135, -0.040, 0.100, -0.044, 0.060, -0.040);
  randShape.closePath();

  const randGeo = new THREE.ExtrudeGeometry(randShape, { depth: 0.016, bevelEnabled: false });
  applyToeRocker(randGeo, 0.070, 0.014);
  const randMesh = new THREE.Mesh(randGeo, overlayDarkMat);
  randMesh.position.set(0, 0, -0.038);
  footGroup.add(randMesh);

  // E. Padded Heel Counter (Sturdy rear cup + heel pull tab)
  const heelCounterGeo = new THREE.CylinderGeometry(0.044, 0.048, 0.048, 20, 1, false, -Math.PI / 2, Math.PI);
  const heelCounter = new THREE.Mesh(heelCounterGeo, navyStripeMat);
  heelCounter.rotation.y = Math.PI / 2;
  heelCounter.position.set(-0.045, 0.0, -0.016);
  footGroup.add(heelCounter);

  // Heel pull-tab
  const pullTabGeo = new THREE.BoxGeometry(0.005, 0.014, 0.020);
  const pullTab = new THREE.Mesh(pullTabGeo, accentBlueMat);
  pullTab.position.set(-0.074, 0.0, 0.010);
  footGroup.add(pullTab);

  // F. Padded Ankle Collar (Snugly wrapping around the lower leg)
  const collarGeo = new THREE.TorusGeometry(0.042, 0.009, 14, 28);
  collarGeo.scale(1.15, 0.90, 1.0);
  const collar = new THREE.Mesh(collarGeo, collarPaddingMat);
  collar.position.set(0.005, 0.0, 0.006);
  footGroup.add(collar);

  // G. Instep Tongue & Laces System
  const tongueGeo = new THREE.BoxGeometry(0.095, 0.038, 0.007);
  const tongue = new THREE.Mesh(tongueGeo, overlayDarkMat);
  tongue.position.set(0.055, 0.0, 0.005);
  tongue.rotation.y = -0.32;
  footGroup.add(tongue);

  const badgeGeo = new THREE.BoxGeometry(0.016, 0.024, 0.004);
  const badge = new THREE.Mesh(badgeGeo, accentBlueMat);
  badge.position.set(0.025, 0.0, 0.018);
  badge.rotation.y = -0.32;
  footGroup.add(badge);

  const eyestayGeo = new THREE.BoxGeometry(0.085, 0.007, 0.005);
  const latEyestay = new THREE.Mesh(eyestayGeo, overlayDarkMat);
  latEyestay.position.set(0.058, -0.022, 0.004);
  latEyestay.rotation.y = -0.32;
  footGroup.add(latEyestay);

  const medEyestay = new THREE.Mesh(eyestayGeo, overlayDarkMat);
  medEyestay.position.set(0.058, 0.022, 0.004);
  medEyestay.rotation.y = -0.32;
  footGroup.add(medEyestay);

  // 4 Criss-Cross Tubular Laces
  for (let k = 0; k < 4; k++) {
    const lX = 0.030 + k * 0.018;
    const lZ = 0.016 - k * 0.006;
    const laceGeo = new THREE.CylinderGeometry(0.0022, 0.0022, 0.036, 8);
    const laceMesh = new THREE.Mesh(laceGeo, laceMat);
    laceMesh.position.set(lX, 0.0, lZ);
    laceMesh.rotation.x = Math.PI / 2;
    footGroup.add(laceMesh);
  }

  // H. Lateral Athletic Brand Stripes (Asics style from reference image)
  const stripePoints1 = [
    new THREE.Vector3(0.000, -0.046, -0.010),
    new THREE.Vector3(0.045, -0.052, -0.022),
    new THREE.Vector3(0.095, -0.054, -0.032)
  ];
  const stripeCurve1 = new THREE.CatmullRomCurve3(stripePoints1);
  const stripeGeo1 = new THREE.TubeGeometry(stripeCurve1, 16, 0.0028, 6, false);
  const stripeMesh1 = new THREE.Mesh(stripeGeo1, navyStripeMat);
  footGroup.add(stripeMesh1);

  const stripePoints2 = [
    new THREE.Vector3(0.015, -0.048, -0.026),
    new THREE.Vector3(0.055, -0.052, -0.014),
    new THREE.Vector3(0.085, -0.054, -0.012)
  ];
  const stripeCurve2 = new THREE.CatmullRomCurve3(stripePoints2);
  const stripeGeo2 = new THREE.TubeGeometry(stripeCurve2, 16, 0.0024, 6, false);
  const stripeMesh2 = new THREE.Mesh(stripeGeo2, navyStripeMat);
  footGroup.add(stripeMesh2);

  const diagStripeGeo = new THREE.BoxGeometry(0.030, 0.003, 0.004);
  const diag1 = new THREE.Mesh(diagStripeGeo, navyStripeMat);
  diag1.position.set(0.035, -0.051, -0.018);
  diag1.rotation.y = 0.65;
  footGroup.add(diag1);

  const diag2 = new THREE.Mesh(diagStripeGeo, navyStripeMat);
  diag2.position.set(0.065, -0.053, -0.022);
  diag2.rotation.y = 0.65;
  footGroup.add(diag2);

  // I. Lateral Wearable Connector Puck (Mounted directly on shoe collar)
  const shoePuckGeo = new THREE.CylinderGeometry(0.009, 0.009, 0.006, 20);
  const shoePuckMat = new THREE.MeshStandardMaterial({ color: 0x090d16, roughness: 0.40, metalness: 0.40 });
  const shoePuck = new THREE.Mesh(shoePuckGeo, shoePuckMat);
  shoePuck.position.set(0.012, -0.052, 0.010);
  shoePuck.rotation.x = Math.PI / 2;
  footGroup.add(shoePuck);

  const shoePuckPinGeo = new THREE.CylinderGeometry(0.0035, 0.0035, 0.007, 16);
  const shoePuckPinMat = new THREE.MeshStandardMaterial({ color: 0x38bdf8, metalness: 0.85, roughness: 0.20 });
  const shoePuckPin = new THREE.Mesh(shoePuckPinGeo, shoePuckPinMat);
  shoePuckPin.position.set(0.012, -0.052, 0.010);
  shoePuckPin.rotation.x = Math.PI / 2;
  footGroup.add(shoePuckPin);

  return footGroup;
}

// 5. Thin Flush Plantar FSR Sensor Pad (No Spheres, Embedded Thin Sensor Disc)
function createFSRPad(pos) {
  const padGroup = new THREE.Group();

  // Outer flex-PCB copper/gold perimeter ring
  const ringGeo = new THREE.CylinderGeometry(0.011, 0.011, 0.0016, 24);
  const ringMat = new THREE.MeshStandardMaterial({ color: 0xd97706, metalness: 0.80, roughness: 0.25 });
  const ringMesh = new THREE.Mesh(ringGeo, ringMat);
  ringMesh.rotation.x = Math.PI / 2;
  padGroup.add(ringMesh);

  // Inner piezoresistive sensing disk (Vibrant Red)
  const discGeo = new THREE.CylinderGeometry(0.008, 0.008, 0.0020, 24);
  const discMat = new THREE.MeshStandardMaterial({ color: 0xef4444, roughness: 0.35 });
  const discMesh = new THREE.Mesh(discGeo, discMat);
  discMesh.rotation.x = Math.PI / 2;
  padGroup.add(discMesh);

  // Thin flexible trace tab
  const tabGeo = new THREE.BoxGeometry(0.004, 0.008, 0.0014);
  const tabMat = new THREE.MeshStandardMaterial({ color: 0xd97706, metalness: 0.70 });
  const tabMesh = new THREE.Mesh(tabGeo, tabMat);
  tabMesh.position.set(0, -0.009, 0);
  padGroup.add(tabMesh);

  padGroup.position.copy(pos);
  return padGroup;
}

// 6. Realistic Wearable IMU Module (Compact Black Enclosure + LED + Mounting Base)
function createWearableIMUModule() {
  const imuGroup = new THREE.Group();

  // Mounting bracket / baseplate (slips onto strap)
  const baseGeo = new THREE.BoxGeometry(0.040, 0.004, 0.036);
  const baseMat = new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.75 });
  const baseMesh = new THREE.Mesh(baseGeo, baseMat);
  baseMesh.position.set(0, 0.002, 0);
  imuGroup.add(baseMesh);

  // Main electronics enclosure
  const encGeo = new THREE.BoxGeometry(0.034, 0.011, 0.030);
  const encMat = new THREE.MeshStandardMaterial({ color: 0x090d16, roughness: 0.40, metalness: 0.20 });
  const encMesh = new THREE.Mesh(encGeo, encMat);
  encMesh.position.set(0, 0.009, 0);
  imuGroup.add(encMesh);

  // Central recessed sensor dial / badge
  const badgeGeo = new THREE.CylinderGeometry(0.008, 0.008, 0.002, 20);
  const badgeMat = new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.60 });
  const badgeMesh = new THREE.Mesh(badgeGeo, badgeMat);
  badgeMesh.position.set(0, 0.015, 0);
  imuGroup.add(badgeMesh);

  // Active status indicator LED
  const ledGeo = new THREE.BoxGeometry(0.004, 0.002, 0.004);
  const ledMat = new THREE.MeshBasicMaterial({ color: 0x06b6d4 });
  const ledMesh = new THREE.Mesh(ledGeo, ledMat);
  ledMesh.position.set(0.010, 0.0155, 0.008);
  imuGroup.add(ledMesh);

  return imuGroup;
}

// 7. Realistic Thin Piezo Acoustic Disc (Brass base disc + ceramic center + lead wire)
function createPiezoDisc(pos, thetaRad) {
  const piezoGroup = new THREE.Group();

  // Metallic brass base disc
  const brassGeo = new THREE.CylinderGeometry(0.011, 0.011, 0.0016, 24);
  const brassMat = new THREE.MeshStandardMaterial({ color: 0xd97706, metalness: 0.85, roughness: 0.25 });
  const brassMesh = new THREE.Mesh(brassGeo, brassMat);
  brassMesh.position.set(0, 0.0008, 0);
  piezoGroup.add(brassMesh);

  // Ceramic piezoelectric sensing center
  const cerGeo = new THREE.CylinderGeometry(0.0075, 0.0075, 0.0020, 24);
  const cerMat = new THREE.MeshStandardMaterial({ color: 0xfef3c7, roughness: 0.45 });
  const cerMesh = new THREE.Mesh(cerGeo, cerMat);
  cerMesh.position.set(0, 0.0016, 0);
  piezoGroup.add(cerMesh);

  // Tiny wire lead terminal
  const termGeo = new THREE.BoxGeometry(0.003, 0.002, 0.004);
  const termMat = new THREE.MeshStandardMaterial({ color: 0xef4444 });
  const termMesh = new THREE.Mesh(termGeo, termMat);
  termMesh.position.set(0.009, 0.0018, 0);
  piezoGroup.add(termMesh);

  piezoGroup.position.copy(pos);
  piezoGroup.rotation.z = thetaRad - Math.PI / 2.0;
  return piezoGroup;
}

// 8. MLX90614 Infrared Thermal Sensor Module (Rectangular black enclosure + central optical IR lens)
function createMLX90614Module(pos, thetaRad) {
  const thermGroup = new THREE.Group();

  // Rectangular housing
  const boxGeo = new THREE.BoxGeometry(0.022, 0.010, 0.018);
  const boxMat = new THREE.MeshStandardMaterial({ color: 0x090d16, roughness: 0.45, metalness: 0.20 });
  const boxMesh = new THREE.Mesh(boxGeo, boxMat);
  boxMesh.position.set(0, 0.005, 0);
  thermGroup.add(boxMesh);

  // Side mounting tabs
  const tabGeo = new THREE.BoxGeometry(0.028, 0.003, 0.012);
  const tabMat = new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.70 });
  const tabMesh = new THREE.Mesh(tabGeo, tabMat);
  tabMesh.position.set(0, 0.0015, 0);
  thermGroup.add(tabMesh);

  // Central circular optical IR lens aperture
  const bezelGeo = new THREE.CylinderGeometry(0.005, 0.005, 0.003, 20);
  const bezelMat = new THREE.MeshStandardMaterial({ color: 0x475569, metalness: 0.80, roughness: 0.30 });
  const bezelMesh = new THREE.Mesh(bezelGeo, bezelMat);
  bezelMesh.position.set(0, 0.011, 0);
  thermGroup.add(bezelMesh);

  const lensGeo = new THREE.CylinderGeometry(0.0035, 0.0035, 0.0035, 16);
  const lensMat = new THREE.MeshStandardMaterial({ color: 0x991b1b, metalness: 0.50, roughness: 0.20 });
  const lensMesh = new THREE.Mesh(lensGeo, lensMat);
  lensMesh.position.set(0, 0.0115, 0);
  thermGroup.add(lensMesh);

  thermGroup.position.copy(pos);
  thermGroup.rotation.z = thetaRad - Math.PI / 2.0;
  return thermGroup;
}

// 9. AS5600 Magnetic Rotary Goniometer Dial Module (Lateral Knee Joint Center)
function createAS5600GoniometerDial(pos) {
  const gonioGroup = new THREE.Group();

  // Circular main sensor housing
  const hubGeo = new THREE.CylinderGeometry(0.024, 0.024, 0.010, 32);
  const hubMat = new THREE.MeshStandardMaterial({ color: 0x090d16, roughness: 0.40, metalness: 0.30 });
  const hubMesh = new THREE.Mesh(hubGeo, hubMat);
  hubMesh.rotation.x = Math.PI / 2;
  gonioGroup.add(hubMesh);

  // Printed dial face with tick marks (facing lateral -Y)
  const dialGeo = new THREE.CircleGeometry(0.023, 32);
  const dialTex = createGoniometerDialTexture();
  const dialMat = new THREE.MeshBasicMaterial({ map: dialTex, side: THREE.DoubleSide });
  const dialMesh = new THREE.Mesh(dialGeo, dialMat);
  dialMesh.position.set(0, -0.0055, 0);
  dialMesh.rotation.x = -Math.PI / 2;
  gonioGroup.add(dialMesh);

  // Rotating central indicator needle / dial pointer
  const pointerGroup = new THREE.Group();
  pointerGroup.position.set(0, -0.006, 0);

  const knobGeo = new THREE.CylinderGeometry(0.0065, 0.0065, 0.0035, 20);
  const knobMat = new THREE.MeshStandardMaterial({ color: 0x0284c7, metalness: 0.70, roughness: 0.30 });
  const knobMesh = new THREE.Mesh(knobGeo, knobMat);
  knobMesh.rotation.x = Math.PI / 2;
  pointerGroup.add(knobMesh);

  const needleGeo = new THREE.BoxGeometry(0.0025, 0.0015, 0.016);
  const needleMat = new THREE.MeshStandardMaterial({ color: 0xef4444, metalness: 0.40 });
  const needleMesh = new THREE.Mesh(needleGeo, needleMat);
  needleMesh.position.set(0, -0.002, 0.008);
  pointerGroup.add(needleMesh);

  gonioGroup.add(pointerGroup);
  as5600PointerMesh = pointerGroup;

  // Upper cable entry port (molded socket)
  const upperPortGeo = new THREE.CylinderGeometry(0.005, 0.005, 0.012, 16);
  const portMat = new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.60 });
  const upperPort = new THREE.Mesh(upperPortGeo, portMat);
  upperPort.position.set(0, 0, 0.026);
  gonioGroup.add(upperPort);

  // Lower cable entry port (molded socket)
  const lowerPort = new THREE.Mesh(upperPortGeo, portMat);
  lowerPort.position.set(0, 0, -0.026);
  gonioGroup.add(lowerPort);

  gonioGroup.position.copy(pos);
  return gonioGroup;
}

// 10. Flexible Sensor Wire Route
function createSensorWireMesh(points) {
  const curve = new THREE.CatmullRomCurve3(points);
  const geo = new THREE.TubeGeometry(curve, 20, 0.0018, 8, false);
  const mat = new THREE.MeshStandardMaterial({ color: 0x0f172a, roughness: 0.85 });
  return new THREE.Mesh(geo, mat);
}

// Flat, webbing-style black side strap (not a round cable).
// The strap stays on the lateral side of the limb and follows the leg contour.
function createFlatSideStrap(points, width = 0.016, thickness = 0.003) {
  const curve = new THREE.CatmullRomCurve3(points);
  const segments = 48;
  const halfW = width / 2;
  const halfT = thickness / 2;
  const vertices = [];
  const indices = [];

  for (let i = 0; i <= segments; i++) {
    const t = i / segments;
    const p = curve.getPoint(t);
    // A flat ribbon face, oriented outward from the lateral side.
    vertices.push(
      p.x - halfW, p.y - halfT, p.z,
      p.x + halfW, p.y - halfT, p.z,
      p.x - halfW, p.y + halfT, p.z,
      p.x + halfW, p.y + halfT, p.z
    );

    if (i < segments) {
      const a = i * 4;
      const b = a + 4;
      // Front and back faces; both are visible from either side.
      indices.push(
        a, b, a + 1, a + 1, b, b + 1,
        a + 2, a + 3, b + 2, a + 3, b + 3, b + 2
      );
      // Thin outer edges.
      indices.push(
        a, a + 2, b, a + 2, b + 2, b,
        a + 1, b + 1, a + 3, a + 3, b + 1, b + 3
      );
    }
  }

  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.Float32BufferAttribute(vertices, 3));
  geo.setIndex(indices);
  geo.computeVertexNormals();

  const mat = new THREE.MeshStandardMaterial({
    color: 0x111827,
    roughness: 0.82,
    metalness: 0.02,
    side: THREE.DoubleSide
  });
  return new THREE.Mesh(geo, mat);
}

// Flat, webbing-style posterior strap (following posterior leg contour).
// Oriented so the flat face sits flush against the rear (-X) surface of the limb.
function createFlatPosteriorStrap(points, width = 0.020, thickness = 0.003) {
  const curve = new THREE.CatmullRomCurve3(points);
  const segments = 48;
  const halfW = width / 2;
  const halfT = thickness / 2;
  const vertices = [];
  const indices = [];

  for (let i = 0; i <= segments; i++) {
    const t = i / segments;
    const p = curve.getPoint(t);
    // Flat ribbon face on posterior surface: width along Y (mediolateral), thickness along X (anteroposterior)
    vertices.push(
      p.x - halfT, p.y - halfW, p.z,
      p.x - halfT, p.y + halfW, p.z,
      p.x + halfT, p.y - halfW, p.z,
      p.x + halfT, p.y + halfW, p.z
    );

    if (i < segments) {
      const a = i * 4;
      const b = a + 4;
      indices.push(
        a, b, a + 1, a + 1, b, b + 1,
        a + 2, a + 3, b + 2, a + 3, b + 3, b + 2
      );
      indices.push(
        a, a + 2, b, a + 2, b + 2, b,
        a + 1, b + 1, a + 3, a + 3, b + 1, b + 3
      );
    }
  }

  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.Float32BufferAttribute(vertices, 3));
  geo.setIndex(indices);
  geo.computeVertexNormals();

  const mat = new THREE.MeshStandardMaterial({
    color: 0x111827,
    roughness: 0.82,
    metalness: 0.02,
    side: THREE.DoubleSide
  });
  return new THREE.Mesh(geo, mat);
}

function init3DScene() {
  const container = document.getElementById("webgl-container");
  const width = container.clientWidth || 500;
  const height = container.clientHeight || 550;

  scene = new THREE.Scene();
  window.scene = scene;
  scene.background = new THREE.Color(0xf8fafc);

  // Camera framing entire lower limb and wearable hardware (Front-Lateral View)
  camera = new THREE.PerspectiveCamera(34, width / height, 0.05, 20.0);
  camera.position.set(1.42, -1.42, -0.38);
  camera.up.set(0, 0, 1);

  renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setSize(width, height);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  container.appendChild(renderer.domElement);

  controls = new THREE.OrbitControls(camera, renderer.domElement);
  controls.target.set(0.04, -0.02, -0.48);
  controls.enableDamping = true;
  controls.dampingFactor = 0.08;

  // Natural Medical Studio Lighting
  const ambientLight = new THREE.AmbientLight(0xffffff, 0.90);
  scene.add(ambientLight);

  const dirLight1 = new THREE.DirectionalLight(0xffffff, 0.75);
  dirLight1.position.set(3.5, -2.5, 4.0);
  scene.add(dirLight1);

  const dirLight2 = new THREE.DirectionalLight(0xfff5ea, 0.50);
  dirLight2.position.set(-3.0, 2.0, -2.0);
  scene.add(dirLight2);

  // Ground Grid - Aligned with shoe outsole
  const grid = new THREE.GridHelper(1.8, 18, 0xcbd5e1, 0xe2e8f0);
  grid.position.set(0.15, 0, -0.99);
  grid.rotation.x = Math.PI / 2;
  scene.add(grid);

  // Natural Soft Human Skin Material
  const skinMaterial = new THREE.MeshStandardMaterial({
    color: 0xdfb49e,
    roughness: 0.58,
    metalness: 0.04,
    side: THREE.DoubleSide
  });

  const wearableBlackMat = new THREE.MeshStandardMaterial({ color: 0x090d16, roughness: 0.60, metalness: 0.15 });
  const clipMat = new THREE.MeshStandardMaterial({ color: 0x1e293b, metalness: 0.45, roughness: 0.40 });

  // ==========================================================================
  // HIERARCHY 1: THIGH (FIXED)
  //   THIGH
  //    ├── THIGH STRAP (Circumferential)
  //    │    ├── THIGH IMU (Front)
  //    │    └── LATERAL STRAP BRACKET
  //    ├── CONTINUOUS BLACK SIDE STRAP / CABLE (Upper Thigh Segment)
  //    └── POSTERIOR SPINE
  // ==========================================================================
  const thighGroup = new THREE.Group();
  scene.add(thighGroup);

  // 1. Organic Human Thigh Mesh
  const thighMesh = createRealisticThighMesh(skinMaterial);
  thighGroup.add(thighMesh);

  // 2. Thigh Wearable Strap (Snugly wrapping the mid-thigh at Z = -0.22)
  const thighStrapGeo = new THREE.CylinderGeometry(0.088, 0.086, 0.042, 32);
  const thighStrap = new THREE.Mesh(thighStrapGeo, wearableBlackMat);
  thighStrap.position.set(0.010, 0.0, -0.22);
  thighStrap.rotation.x = Math.PI / 2;
  thighGroup.add(thighStrap);

  // 3. Thigh IMU Module (Mounted firmly ON the front of the strap)
  const thighIMUPos = new THREE.Vector3(0.096, 0.0, -0.22);
  const thighImuModule = createWearableIMUModule();
  thighImuModule.position.copy(thighIMUPos);
  thighImuModule.rotation.z = -Math.PI / 2.0;
  thighGroup.add(thighImuModule);

  const thighImuLbl = createTextSprite("THIGH IMU", 22, "#0f172a");
  thighImuLbl.position.set(thighIMUPos.x + 0.08, thighIMUPos.y, -0.22);
  thighGroup.add(thighImuLbl);

  // 4. CONTINUOUS BLACK SIDE STRAP / CABLE (Thigh Segment)
  // Connects from Thigh Strap lateral bracket down to Lateral Knee Pivot
  const thighSidePoints = [
    new THREE.Vector3(0.008, -0.088, -0.220),
    new THREE.Vector3(0.006, -0.089, -0.280),
    new THREE.Vector3(0.003, -0.090, -0.340),
    new THREE.Vector3(0.001, -0.091, -0.400),
    new THREE.Vector3(0.000, -0.092, -0.450)
  ];
  // Flat black webbing on the lateral side, running neatly toward the knee.
  const thighSideCable = createFlatSideStrap(thighSidePoints, 0.018, 0.0035);
  thighGroup.add(thighSideCable);

  // Thigh Lateral Anchor Bracket (securing cable to thigh strap)
  const thighBracketGeo = new THREE.BoxGeometry(0.016, 0.008, 0.040);
  const thighBracket = new THREE.Mesh(thighBracketGeo, clipMat);
  thighBracket.position.set(0.008, -0.089, -0.220);
  thighGroup.add(thighBracket);

  // Thigh Mid-Length Retaining Clip
  const thighClipGeo = new THREE.BoxGeometry(0.014, 0.006, 0.016);
  const thighClip = new THREE.Mesh(thighClipGeo, clipMat);
  thighClip.position.set(0.006, -0.090, -0.330);
  thighGroup.add(thighClip);

  // THIGH POSTERIOR STRAP & RETENTION FASTENERS
  // 1. Posterior retention buckle & velcro closure pad on the Thigh Strap
  const thighBuckleGeo = new THREE.BoxGeometry(0.008, 0.046, 0.036);
  const thighBuckle = new THREE.Mesh(thighBuckleGeo, clipMat);
  thighBuckle.position.set(-0.078, 0.0, -0.220);
  thighGroup.add(thighBuckle);

  const thighDringGeo = new THREE.TorusGeometry(0.012, 0.0025, 8, 20);
  const thighDring = new THREE.Mesh(thighDringGeo, clipMat);
  thighDring.position.set(-0.082, 0.0, -0.220);
  thighDring.rotation.y = Math.PI / 2;
  thighGroup.add(thighDring);

  // 2. Anatomically contoured posterior tendon/harness webbing
  // Follows hamstring curvature from thigh cuff down to the knee sleeve upper cuff
  const thighPosteriorPoints = [
    new THREE.Vector3(-0.078, 0.0, -0.220),  // Anchoring at Thigh Strap buckle
    new THREE.Vector3(-0.075, 0.0, -0.260),  // Conforming to hamstring curve
    new THREE.Vector3(-0.074, 0.0, -0.300),  // Mid-distal thigh contour
    new THREE.Vector3(-0.076, 0.0, -0.335),  // Approaching knee sleeve
    new THREE.Vector3(-0.080, 0.0, -0.360)   // Anchoring flush into Knee Sleeve upper cuff
  ];
  const thighPosteriorStrap = createFlatPosteriorStrap(thighPosteriorPoints, 0.020, 0.0035);
  thighGroup.add(thighPosteriorStrap);

  // Thigh posterior guide clip
  const thighPostClipGeo = new THREE.BoxGeometry(0.008, 0.026, 0.014);
  const thighPostClip = new THREE.Mesh(thighPostClipGeo, clipMat);
  thighPostClip.position.set(-0.075, 0.0, -0.300);
  thighGroup.add(thighPostClip);

  // ==========================================================================
  // HIERARCHY 2: KNEE (AT ROTATION PIVOT [0, 0, -0.45])
  //   KNEE
  //    └── KNEE SLEEVE
  //         ├── AS5600 GONIOMETER (Lateral Joint Axis Hub + Patella View)
  //         ├── PIEZO 1 (Medial Joint Line)
  //         ├── PIEZO 2 (Lateral Joint Line)
  //         └── MLX90614 (Infrared Thermal Module)
  // ==========================================================================
  const kneeGroup = new THREE.Group();
  kneeGroup.position.set(0, 0, -0.45);
  scene.add(kneeGroup);

  // 1. Organic Knee Joint Mesh (Patella + Condyles + Core)
  const kneeJointMesh = createRealisticKneeJoint(skinMaterial);
  kneeJointMesh.position.set(0, 0, 0.45);
  kneeGroup.add(kneeJointMesh);

  // 2. Wearable Neoprene Compression Knee Sleeve
  const kneeSleeveGroup = new THREE.Group();
  kneeGroup.add(kneeSleeveGroup);

  const kneeSleeveGeo = new THREE.CylinderGeometry(0.092, 0.086, 0.18, 32, 1, true);
  const kneeSleeveMat = new THREE.MeshStandardMaterial({
    color: 0x1e293b,
    roughness: 0.70,
    transparent: true,
    opacity: 0.92,
    side: THREE.DoubleSide
  });
  const kneeSleeveMesh = new THREE.Mesh(kneeSleeveGeo, kneeSleeveMat);
  kneeSleeveMesh.position.set(0.012, 0, 0.0);
  kneeSleeveMesh.rotation.x = Math.PI / 2;
  kneeSleeveGroup.add(kneeSleeveMesh);

  // Reinforced Sleeve Cuffs (Top & Bottom)
  const cuffGeoTop = new THREE.TorusGeometry(0.092, 0.0035, 12, 32);
  const cuffGeoBot = new THREE.TorusGeometry(0.086, 0.0035, 12, 32);

  const cuffTop = new THREE.Mesh(cuffGeoTop, wearableBlackMat);
  cuffTop.position.set(0.012, 0, 0.090);
  kneeSleeveGroup.add(cuffTop);

  const cuffBot = new THREE.Mesh(cuffGeoBot, wearableBlackMat);
  cuffBot.position.set(0.012, 0, -0.090);
  kneeSleeveGroup.add(cuffBot);

  // 3. AS5600 Goniometer Rotary Enclosure (Mounted at Lateral Knee Joint Pivot)
  const as5600LateralDial = createAS5600GoniometerDial(new THREE.Vector3(0.000, -0.094, 0.000));
  kneeSleeveGroup.add(as5600LateralDial);

  const gonioLbl = createTextSprite("AS5600 GONIOMETER", 22, "#0284c7");
  gonioLbl.position.set(0.05, -0.18, -0.45);
  scene.add(gonioLbl);

  // 4. Piezo 1 & Piezo 2 Acoustic Transducers (Mounted on Knee Sleeve)
  // Piezo 1 (Medial Joint Line)
  const p1Theta = 0.55;
  const p1Pos = new THREE.Vector3(0.082, 0.046, -0.028);
  const p1 = createPiezoDisc(p1Pos, p1Theta);
  kneeSleeveGroup.add(p1);

  const p1Lbl = createTextSprite("PIEZO 1 (MEDIAL)", 20, "#c2410c");
  p1Lbl.position.set(0.14, 0.12, -0.48);
  scene.add(p1Lbl);

  // Piezo 2 (Lateral Joint Line)
  const p2Theta = -0.55;
  const p2Pos = new THREE.Vector3(0.082, -0.046, -0.028);
  const p2 = createPiezoDisc(p2Pos, p2Theta);
  kneeSleeveGroup.add(p2);

  const p2Lbl = createTextSprite("PIEZO 2 (LATERAL)", 20, "#c2410c");
  p2Lbl.position.set(0.14, -0.12, -0.48);
  scene.add(p2Lbl);

  // 5. MLX90614 Infrared Thermal Module (Mounted on Anterior Knee Sleeve)
  const thermPos = new THREE.Vector3(0.088, 0.0, -0.060);
  const therm = createMLX90614Module(thermPos, 0.0);
  kneeSleeveGroup.add(therm);

  const thermLbl = createTextSprite("MLX90614 (THERMAL)", 20, "#b91c1c");
  thermLbl.position.set(0.18, 0.0, -0.53);
  scene.add(thermLbl);

  // Piezo lead wires routing into knee device
  const wire1 = createSensorWireMesh([
    p1Pos,
    new THREE.Vector3(0.080, 0.020, -0.015),
    new THREE.Vector3(0.040, -0.050, 0.000)
  ]);
  kneeSleeveGroup.add(wire1);

  const wire2 = createSensorWireMesh([
    p2Pos,
    new THREE.Vector3(0.060, -0.065, -0.015),
    new THREE.Vector3(0.020, -0.085, 0.000)
  ]);
  kneeSleeveGroup.add(wire2);

  // ==========================================================================
  // HIERARCHY 3: SHIN (ROTATES AROUND KNEE PIVOT [0, 0, -0.45])
  //   SHIN
  //    ├── SHIN MESH (Calf & Shin Bone)
  //    ├── SHIN STRAP (Circumferential)
  //    │    ├── SHIN IMU (Front)
  //    │    └── LATERAL STRAP BRACKET
  //    ├── CONTINUOUS BLACK SIDE STRAP / CABLE (Shin Segment -> Shoe)
  //    ├── POSTERIOR SHIN SPINE
  //    └── FOOT
  //         └── ATHLETIC ASSESSMENT SNEAKER
  //              ├── FSR 1 (Heel)
  //              ├── FSR 2 (Medial midfoot)
  //              ├── FSR 3 (Lateral midfoot)
  //              ├── FSR 4 (Forefoot)
  //              └── FSR 5 (Toe)
  // ==========================================================================
  shinGroup = new THREE.Group();
  shinGroup.position.set(0, 0, -0.45);
  scene.add(shinGroup);

  // 1. Organic Human Shin / Calf Mesh
  const shinMesh = createRealisticShinMesh(skinMaterial);
  shinGroup.add(shinMesh);

  // 2. Shin Wearable Strap (Snugly wrapping the calf at Z = -0.20 in shinGroup)
  const shinStrapGeo = new THREE.CylinderGeometry(0.068, 0.064, 0.042, 32);
  const shinStrap = new THREE.Mesh(shinStrapGeo, wearableBlackMat);
  shinStrap.position.set(-0.005, 0.0, -0.20);
  shinStrap.rotation.x = Math.PI / 2;
  shinGroup.add(shinStrap);

  // 3. Shin IMU Module (Mounted firmly on front center of shin strap)
  const shinIMUPos = new THREE.Vector3(0.063, 0.0, -0.20);
  const shinImuModule = createWearableIMUModule();
  shinImuModule.position.copy(shinIMUPos);
  shinImuModule.rotation.z = -Math.PI / 2.0;
  shinGroup.add(shinImuModule);

  const shinImuLbl = createTextSprite("SHIN IMU", 22, "#0f172a");
  shinImuLbl.position.set(shinIMUPos.x + 0.08, shinIMUPos.y, -0.20);
  shinGroup.add(shinImuLbl);

  // 4. CONTINUOUS BLACK SIDE STRAP / CABLE (Shin to Shoe Segment)
  // Connects from Lateral Knee Pivot -> Shin IMU Strap -> Ankle -> Shoe Connector Puck
  const shinSidePoints = [
    new THREE.Vector3(0.000, -0.092, 0.000),   // Lateral Knee Pivot (exact match with thigh cable!)
    new THREE.Vector3(-0.003, -0.088, -0.075), // Exiting bottom cuff of knee sleeve
    new THREE.Vector3(-0.006, -0.083, -0.140), // Upper calf clip
    new THREE.Vector3(-0.004, -0.075, -0.200), // Shin IMU Strap lateral bracket
    new THREE.Vector3(0.002, -0.066, -0.275),  // Mid-shin clip
    new THREE.Vector3(0.008, -0.058, -0.355),  // Supramalleolar clip
    new THREE.Vector3(0.014, -0.055, -0.395),  // Lateral malleolus guide clip
    new THREE.Vector3(0.020, -0.054, -0.425),  // Transitioning to shoe collar
    new THREE.Vector3(0.025, -0.052, -0.445)   // Plugs directly into Shoe Lateral Connector Puck!
  ];
  // Flat black webbing continues down the lateral shin and into the shoe connector.
  const shinSideCable = createFlatSideStrap(shinSidePoints, 0.018, 0.0035);
  shinGroup.add(shinSideCable);

  // Small Black Retaining Clips & Straps along Calf & Ankle
  const shinClipGeo = new THREE.BoxGeometry(0.012, 0.006, 0.016);

  // Clip 1: Upper calf
  const shinClip1 = new THREE.Mesh(shinClipGeo, clipMat);
  shinClip1.position.set(-0.006, -0.083, -0.140);
  shinGroup.add(shinClip1);

  // Clip 2: Shin IMU Strap lateral bracket
  const shinBracketGeo = new THREE.BoxGeometry(0.016, 0.008, 0.040);
  const shinBracket = new THREE.Mesh(shinBracketGeo, clipMat);
  shinBracket.position.set(-0.004, -0.076, -0.200);
  shinGroup.add(shinBracket);

  // Clip 3: Mid-calf
  const shinClip2 = new THREE.Mesh(shinClipGeo, clipMat);
  shinClip2.position.set(0.002, -0.066, -0.275);
  shinGroup.add(shinClip2);

  // Clip 4: Supramalleolar ankle clip
  const shinClip3 = new THREE.Mesh(shinClipGeo, clipMat);
  shinClip3.position.set(0.008, -0.058, -0.355);
  shinGroup.add(shinClip3);

  // Clip 5: Lateral malleolus collar clip
  const shinClip4 = new THREE.Mesh(new THREE.BoxGeometry(0.014, 0.007, 0.020), clipMat);
  shinClip4.position.set(0.014, -0.055, -0.395);
  shinGroup.add(shinClip4);

  // SHIN POSTERIOR STRAP & RETENTION FASTENERS
  // 1. Posterior retention buckle & velcro closure pad on the Shin Strap
  const shinBuckleGeo = new THREE.BoxGeometry(0.008, 0.042, 0.034);
  const shinBuckle = new THREE.Mesh(shinBuckleGeo, clipMat);
  shinBuckle.position.set(-0.073, 0.0, -0.200);
  shinGroup.add(shinBuckle);

  const shinDringGeo = new THREE.TorusGeometry(0.011, 0.0025, 8, 20);
  const shinDring = new THREE.Mesh(shinDringGeo, clipMat);
  shinDring.position.set(-0.077, 0.0, -0.200);
  shinDring.rotation.y = Math.PI / 2;
  shinGroup.add(shinDring);

  // 2. Anatomically contoured posterior calf & Achilles harness webbing
  // Curves smoothly over the gastrocnemius, conforms to Achilles narrowing, and docks to shoe heel
  const shinPosteriorPoints = [
    new THREE.Vector3(-0.074, 0.0, -0.085),  // Exiting lower hem of knee sleeve
    new THREE.Vector3(-0.070, 0.0, -0.140),  // Conforming to upper calf fullness
    new THREE.Vector3(-0.073, 0.0, -0.200),  // Passing through Shin Strap buckle
    new THREE.Vector3(-0.052, 0.0, -0.275),  // Following calf taper towards Achilles
    new THREE.Vector3(-0.038, 0.0, -0.340),  // Contouring snugly over Achilles tendon
    new THREE.Vector3(-0.035, 0.0, -0.395),  // Lower Achilles tendon above ankle
    new THREE.Vector3(-0.046, 0.0, -0.430),  // Transitioning into Shoe Heel Counter
    new THREE.Vector3(-0.050, 0.0, -0.450)   // Anchoring firmly into shoe heel bracket
  ];
  const shinPosteriorStrap = createFlatPosteriorStrap(shinPosteriorPoints, 0.020, 0.0035);
  shinGroup.add(shinPosteriorStrap);

  // Retaining clips along posterior calf & Achilles
  const shinPostClipGeo = new THREE.BoxGeometry(0.008, 0.026, 0.014);
  const shinPostClip1 = new THREE.Mesh(shinPostClipGeo, clipMat);
  shinPostClip1.position.set(-0.071, 0.0, -0.140);
  shinGroup.add(shinPostClip1);

  const shinPostClip2 = new THREE.Mesh(shinPostClipGeo, clipMat);
  shinPostClip2.position.set(-0.052, 0.0, -0.275);
  shinGroup.add(shinPostClip2);

  const shinAchillesClipGeo = new THREE.BoxGeometry(0.007, 0.022, 0.014);
  const shinAchillesClip = new THREE.Mesh(shinAchillesClipGeo, clipMat);
  shinAchillesClip.position.set(-0.036, 0.0, -0.360);
  shinGroup.add(shinAchillesClip);

  // Rear Shoe Heel Connector Puck (anchoring posterior strap to shoe)
  const heelPuckGeo = new THREE.BoxGeometry(0.010, 0.028, 0.018);
  const heelPuck = new THREE.Mesh(heelPuckGeo, clipMat);
  heelPuck.position.set(-0.048, 0.0, -0.440);
  shinGroup.add(heelPuck);

  // 5. Human Foot & Wearable Athletic Assessment Shoe Group
  const footAndShoeGroup = createRealisticFootAndShoe(skinMaterial);
  shinGroup.add(footAndShoeGroup);

  // 6. Exactly 5 Plantar FSR Sensor Pads (Embedded Flush on the Shoe Outsole)
  const plantarFSRs = [
    { label: "FSR 1 (Heel)", pos: new THREE.Vector3(-0.045, 0.000, -0.073) },
    { label: "FSR 2 (Medial)", pos: new THREE.Vector3(0.038, 0.030, -0.073) },
    { label: "FSR 3 (Lateral)", pos: new THREE.Vector3(0.038, -0.030, -0.073) },
    { label: "FSR 4 (Forefoot)", pos: new THREE.Vector3(0.125, 0.010, -0.068) },
    { label: "FSR 5 (Toe)", pos: new THREE.Vector3(0.180, 0.005, -0.059) }
  ];

  plantarFSRs.forEach(f => {
    const fsrPad = createFSRPad(f.pos);
    footAndShoeGroup.add(fsrPad);

    const fLbl = createTextSprite(f.label, 15, "#dc2626");
    fLbl.material.depthTest = true;
    fLbl.position.set(f.pos.x, f.pos.y, f.pos.z - 0.015);
    fLbl.scale.set(0.11, 0.028, 1.0);
    footAndShoeGroup.add(fLbl);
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

  // Anatomical convention in this scene: +X is anterior (kneecap/front),
  // and the leg extends down the -Z axis. Positive knee flexion must move
  // the shin posteriorly (-X), not forward through the kneecap.
  // Rotating the shin by +rad about Y maps its downward vector toward -X.
  if (shinGroup) {
    shinGroup.rotation.y = rad;
  }

  // Counter-rotate only the foot at the ankle so the shoe keeps a neutral
  // pitch while the lower leg flexes around the knee.
  if (footGroup) {
    footGroup.rotation.y = -rad;
  }

  // Keep the goniometer pointer synchronized with the flexion angle.
  if (as5600PointerMesh) {
    as5600PointerMesh.rotation.y = -rad;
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
