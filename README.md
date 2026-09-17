# OA Sensor Simulation Prototype

**Prototype using Simulated Sensor Data**

A beginner-friendly Python and Streamlit prototype for the Smart India Hackathon 2026 concept: **AI-Assisted Early Detection System for Osteoarthritis (OA) Risk Markers**.

This project simulates a wearable lower-limb device in software. It does not use ROS, Gazebo, Arduino, ESP32, physical sensors, or machine-learning training.

## Features

- IMU simulation: accelerometer X/Y/Z and gyroscope X/Y/Z with walking patterns and noise.
- Knee goniometer simulation: cyclic knee angle and dynamic range of motion.
- Five FSR sensors: heel, medial midfoot, lateral midfoot, left forefoot, and right forefoot.
- Gait cycles with stance/swing phases, step timing, and controllable asymmetry.
- Feature extraction for knee ROM, mean angle, peak flexion, angular velocity, angular jerk, pressure distribution, medial/lateral pressure ratio, gait symmetry, and stance/swing ratio.
- Transparent demonstration risk engine with a score from 0 to 100 and LOW, MODERATE, or HIGH category.
- Live Streamlit dashboard with Plotly charts, sensor cards, and a five-sensor foot map.
- Three simulation modes: normal, moderate-risk, and high-risk demonstration gait.

## Windows installation

Open PowerShell in this folder:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If PowerShell blocks activation, run this once in PowerShell for your user account:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

## Run the dashboard

```powershell
.\.venv\Scripts\Activate.ps1
python -m streamlit run app.py
```

Streamlit will print a local URL, normally `http://localhost:8501`.

## Generate the sample CSV

The included CSV is a small starter sample. To generate a full 60-second deterministic dataset:

```powershell
python sensor_simulator.py
```

The output is written to `data/simulated_sensor_data.csv`.

## Architecture

- `sensor_simulator.py`: generates synchronized simulated IMU, goniometer, FSR, and gait data.
- `feature_extraction.py`: calculates interpretable movement, pressure, and gait features.
- `risk_engine.py`: applies a small heuristic scoring demonstration.
- `app.py`: renders the live Streamlit dashboard and controls.
- `data/simulated_sensor_data.csv`: example generated sensor data.
- `requirements.txt`: runtime dependencies.

## Limitations and safety

The simulated signals, thresholds, weights, and risk categories are for software demonstration only. They are **not clinically validated**, are not a diagnosis, and must not be used to make health decisions. A real system would require calibrated hardware, clinical datasets, signal validation, privacy controls, and review by qualified clinicians.
