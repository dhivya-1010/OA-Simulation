"""FastAPI WebSocket server for the simulated OA wearable."""

from __future__ import annotations

import asyncio
import json
from contextlib import suppress

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from feature_extraction import FeatureExtractor
from risk_engine import calculate_risk
from sensor_simulator import MODES, SensorSimulator

app = FastAPI(title="OA Wearable Digital Twin API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "service": "simulated-oa-sensors", "modes": list(MODES)}


@app.websocket("/ws/sensors")
async def sensor_stream(websocket: WebSocket) -> None:
    await websocket.accept()
    simulator = SensorSimulator()
    extractor = FeatureExtractor()
    running = False
    session = {"age": None, "weight_kg": None, "height_cm": None}
    try:
        while True:
            try:
                command = await asyncio.wait_for(websocket.receive_text(), timeout=0.1)
                payload = json.loads(command)
                action = payload.get("action")
                if action == "start":
                    if payload.get("mode") in MODES:
                        simulator.set_mode(payload["mode"])
                    session = {
                        "age": payload.get("age"),
                        "weight_kg": payload.get("weight_kg"),
                        "height_cm": payload.get("height_cm"),
                    }
                    simulator.reset()
                    extractor.reset()
                    running = True
                elif action == "stop":
                    running = False
                elif action == "reset":
                    running = False
                    simulator.reset()
                    extractor.reset()
                elif action == "mode" and payload.get("mode") in MODES:
                    simulator.set_mode(payload["mode"])
                    if running:
                        extractor.reset()
            except asyncio.TimeoutError:
                pass

            if not running:
                continue

            sample = simulator.next_sample()
            features = extractor.update(sample)

            await websocket.send_json(
                {
                    **sample,
                    "mode": simulator.mode,
                    "session": session,
                    "features": features,
                    "gait": {
                        "symmetry": round(features["gait_symmetry"] * 100, 1),
                        "stance_ratio": round(features["stance_ratio"] * 100, 1),
                        "swing_ratio": round(features["swing_ratio"] * 100, 1),
                    },
                    "risk": calculate_risk(features),
                }
            )
    except WebSocketDisconnect:
        return
    finally:
        with suppress(Exception):
            await websocket.close()
