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
    running = True
    try:
        while True:
            try:
                command = await asyncio.wait_for(websocket.receive_text(), timeout=0.08)
                payload = json.loads(command)
                action = payload.get("action")
                if action == "start":
                    running = True
                elif action == "stop":
                    running = False
                elif action == "reset":
                    simulator.reset()
                    extractor.reset()
                elif action == "mode" and payload.get("mode") in MODES:
                    simulator.set_mode(payload["mode"])
                    extractor.reset()
            except asyncio.TimeoutError:
                pass

            if running:
                sample = simulator.next_sample()
                features = extractor.update(sample)
            else:
                sample = simulator.next_sample()
                sample["paused"] = True
                features = extractor.update(sample)

            await websocket.send_json(
                {
                    **sample,
                    "mode": simulator.mode,
                    "features": features,
                    "gait": {
                        "symmetry": round(features["gait_symmetry"] * 100, 1),
                        "stance_ratio": round(features["stance_ratio"] * 100, 1),
                        "swing_ratio": round(features["swing_ratio"] * 100, 1),
                    },
                    "risk": calculate_risk(features),
                }
            )
            if not running:
                await asyncio.sleep(0.16)
    except WebSocketDisconnect:
        return
    finally:
        with suppress(Exception):
            await websocket.close()
