# OA Wearable Digital Twin: React + FastAPI

This is the React/FastAPI version of the software-only OA screening prototype. It uses simulated sensor data only and is not a clinically validated diagnostic system.

## Run on Windows

Backend terminal:

```powershell
cd C:\Users\kanak\Downloads\OA_SIM\backend
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload --port 8000
```

Frontend terminal:

```powershell
cd C:\Users\kanak\Downloads\OA_SIM\frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

The backend exposes `GET /health` and streams JSON over `ws://localhost:8000/ws/sensors`. The browser keeps only the latest 70 points. Simulation modes change the generated gait profile; all score thresholds and indicators are illustrative, not medical guidance.
