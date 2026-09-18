"""Deterministic software sensor generator for the OA digital twin."""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np


MODES = {
    "NORMAL": {"cycle": 1.05, "stance": 0.62, "rom": 17.0, "asymmetry": 0.03, "pressure_bias": 0.02},
    "MODERATE": {"cycle": 1.20, "stance": 0.68, "rom": 12.0, "asymmetry": 0.12, "pressure_bias": 0.14},
    "HIGH": {"cycle": 1.40, "stance": 0.75, "rom": 8.0, "asymmetry": 0.25, "pressure_bias": 0.28},
}


@dataclass
class SensorSimulator:
    mode: str = "NORMAL"
    seed: int = 42
    sample_rate: float = 10.0

    def __post_init__(self) -> None:
        self.rng = np.random.default_rng(self.seed)
        self.elapsed = 0.0
        self._last_angle = 112.0
        self._last_velocity = 0.0

    def reset(self) -> None:
        self.elapsed = 0.0
        self._last_angle = 112.0
        self._last_velocity = 0.0
        self.rng = np.random.default_rng(self.seed)

    def set_mode(self, mode: str) -> None:
        if mode not in MODES:
            raise ValueError(f"Unsupported mode: {mode}")
        self.mode = mode

    def next_sample(self) -> dict:
        settings = MODES[self.mode]
        time = self.elapsed
        phase = (time / settings["cycle"]) % 1.0
        stance = phase < settings["stance"]
        # Smooth gait phases: heel strike, stance, toe-off, then swing.
        heel_strike = math.exp(-((phase - 0.03) / 0.07) ** 2)
        stance_load = math.exp(-((phase - 0.36) / 0.23) ** 2) if stance else 0.0
        toe_off = math.exp(-((phase - 0.60) / 0.10) ** 2)
        swing_progress = np.clip((phase - settings["stance"]) / (1 - settings["stance"]), 0, 1)
        flexion_pulse = math.sin(math.pi * swing_progress) ** 1.15 if not stance else 0.0
        side_bias = settings["asymmetry"] * (0.82 + 0.18 * math.sin(2 * math.pi * phase))
        noise = settings["asymmetry"] * 0.8 + 0.18

        knee_angle = 112.0 - settings["rom"] * flexion_pulse
        knee_angle += float(self.rng.normal(0, noise))
        dt = 1.0 / self.sample_rate
        velocity = (knee_angle - self._last_angle) / dt
        jerk = (velocity - self._last_velocity) / dt
        self._last_angle = knee_angle
        self._last_velocity = velocity

        contact = max(0.0, 0.95 * heel_strike + 0.75 * stance_load) if stance else 0.0
        toe_contact = max(0.0, 0.85 * toe_off + 0.45 * stance_load)
        fsr = {
            "heel": np.clip(72 * contact * (1 - side_bias) + self.rng.normal(0, 1.2), 0, 100),
            "medial": np.clip(52 * contact * (1 + settings["pressure_bias"]) + self.rng.normal(0, 1.0), 0, 100),
            "lateral": np.clip(48 * contact * (1 - settings["pressure_bias"]) + self.rng.normal(0, 1.0), 0, 100),
            "forefoot_left": np.clip(65 * toe_contact * (1 + side_bias) + self.rng.normal(0, 1.0), 0, 100),
            "forefoot_right": np.clip(65 * toe_contact * (1 - side_bias) + self.rng.normal(0, 1.0), 0, 100),
        }
        imu = {
            "acc_x": 0.45 * math.sin(2 * math.pi * phase) + self.rng.normal(0, 0.04),
            "acc_y": 0.22 * math.cos(2 * math.pi * phase) + self.rng.normal(0, 0.04),
            "acc_z": 9.81 + 0.65 * heel_strike + 0.25 * stance_load + self.rng.normal(0, 0.06),
            "gyro_x": 4.0 * math.sin(2 * math.pi * phase) + self.rng.normal(0, 0.25),
            "gyro_y": 2.0 * math.cos(2 * math.pi * phase) + self.rng.normal(0, 0.2),
            "gyro_z": velocity + self.rng.normal(0, 0.35),
        }
        self.elapsed += dt
        return {
            "timestamp": round(time, 3),
            "imu": {key: round(float(value), 3) for key, value in imu.items()},
            "goniometer": {"knee_angle": round(float(knee_angle), 2)},
            "fsr": {key: round(float(value), 2) for key, value in fsr.items()},
            "gait_phase": round(float(phase), 3),
            "gait_phase_type": "STANCE" if stance else "SWING",
        }
