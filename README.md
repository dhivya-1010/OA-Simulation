# OsteoSense — Multi-Sensor OA Screening Web Simulation

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://streamlit.io)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

**OsteoSense** is a lightweight, browser-based digital simulation of a multi-sensor lower-limb wearable screening system for osteoarthritis (OA) risk markers. It directly translates the Python + Matplotlib prototype into an interactive single-page web application powered by **Streamlit** and **Plotly 3D**.

---

> [!IMPORTANT]
> **SIMULATION & DEMONSTRATION NOTICE**:
> - **Screening Aid Only — NOT a Diagnosis**: This software is an engineering demonstration prototype for multi-sensor data fusion.
> - **Synthetic Demonstration Data**: All sensor values, gait parameters, and OA risk scores generated are **synthetic simulation proxies**.
> - **No Clinical Validation**: The rule-based risk weights, thresholds, and sensor values are demonstration heuristics and must not be used for clinical diagnosis or medical decision-making.

---

## 🎯 Features Preserved From Prototype

1. **Interactive 3D Lower-Leg Simulation**:
   - Thigh segment (steelblue)
   - Shin segment (seagreen)
   - Knee sleeve (semi-transparent compression sleeve)
   - Thigh & Shin retention straps
   - Thigh IMU & Shin IMU
   - AS5600 Goniometer with dynamic lower arm & flexion arc
   - 3D Shoe (sole bottom, sole top, and upper contour)
   - 5 Plantar FSR sensors (Heel, Medial midfoot, Lateral midfoot, Forefoot, Toe)
   - 2 Acoustic Piezo sensors (Piezo 1 & Piezo 2)
   - MLX90614 Infrared Thermal sensor
   - 3D anatomical & component labels

2. **Live Synthetic Sensor Telemetry**:
   - AS5600 Knee Flexion Angle (°), Thigh IMU (6-DOF Accel & Gyro), Shin IMU (6-DOF Accel & Gyro), Plantar FSR Array (FSR 1–5 in N), Acoustic Piezos (Piezo 1 & 2), MLX90614 Joint Temperature (°C).

3. **Derived Biomechanical Gait Parameters**:
   - Knee ROM Proxy, Angular Velocity, Angular Acceleration, Movement Smoothness Index, Medial/Lateral Index, Total FSR Pressure, Heel Loading Ratio, Stance Ratio Proxy, Swing Ratio Proxy.

4. **OA Risk Assessment [Demo]**:
   - Risk Score ($0 - 100$), Risk Level (`LOW`, `MODERATE`, `HIGH`), ROM/Stiffness contribution, Pressure Asymmetry contribution, Movement Smoothness contribution, Acoustic Proxy, Thermal Proxy.

5. **Gait Simulation Modes & Controls**:
   - **Manual Mode**: Direct slider control of knee angle ($0^\circ - 120^\circ$).
   - **Walking Mode**: Continuous sinusoidal gait cycle simulation.
   - **Sit-to-Stand Mode**: Biomechanically smoothed transition between sitting ($90^\circ$) and standing ($20^\circ$).
   - **Controls**: Start, Stop, Reset, and Knee Angle slider.

---

## 🚀 Running Locally

### Prerequisites
- Python 3.10+
- `pip`

### 1. Clone & Install
```bash
git clone https://github.com/dhivya-1010/OA-Simulation.git
cd OA-Simulation
pip install -r requirements.txt
```

### 2. Run Application
```bash
streamlit run app.py
```
The application will open in your browser at `http://localhost:8501`.

---

## ☁️ Deployment on Render

This project is optimized for 1-click deployment on [Render](https://render.com) as a Web Service:

1. Create a new **Web Service** on Render and connect your GitHub repository.
2. Configure the service settings:
   - **Environment**: `Python 3`
   - **Build Command**:
     ```bash
     pip install -r requirements.txt
     ```
   - **Start Command**:
     ```bash
     streamlit run app.py --server.port $PORT --server.address 0.0.0.0
     ```
3. Click **Create Web Service**. Render will automatically build the environment and host your live Streamlit web application.

---

## 📄 License
This project is licensed under the MIT License.
