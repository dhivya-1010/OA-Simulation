"""Small rolling-window feature calculations for live simulated samples."""

from __future__ import annotations

from collections import deque
from typing import Any

import numpy as np


class FeatureExtractor:
    def __init__(self, sample_rate: float = 10.0, max_samples: int = 120) -> None:
        self.sample_rate = sample_rate
        self.samples: deque[dict] = deque(maxlen=max_samples)

    def reset(self) -> None:
        self.samples.clear()

    def update(self, sample: dict) -> dict[str, Any]:
        self.samples.append(sample)
        angles = np.array([item["goniometer"]["knee_angle"] for item in self.samples], dtype=float)
        pressures = {name: np.array([item["fsr"][name] for item in self.samples], dtype=float) for name in sample["fsr"]}
        velocity = np.gradient(angles, 1 / self.sample_rate) if len(angles) > 1 else np.array([0.0])
        acceleration = np.gradient(velocity, 1 / self.sample_rate) if len(velocity) > 1 else np.array([0.0])
        jerk = np.gradient(acceleration, 1 / self.sample_rate) if len(acceleration) > 1 else np.array([0.0])
        medial = float(pressures["medial"].mean())
        lateral = float(pressures["lateral"].mean())
        left = float(pressures["forefoot_left"].mean())
        right = float(pressures["forefoot_right"].mean())
        symmetry = 1 - abs(left - right) / max(left + right, 1.0)
        stance = sum(item["gait_phase_type"] == "STANCE" for item in self.samples) / len(self.samples)

        return {
            "knee_rom": float(angles.max() - angles.min()),
            "mean_knee_angle": float(angles.mean()),
            "peak_knee_flexion": float(angles.min()),
            "angular_velocity": float(np.mean(np.abs(velocity))),
            "angular_jerk": float(np.sqrt(np.mean(jerk**2))),
            "mean_pressure": float(np.mean([values.mean() for values in pressures.values()])),
            "medial_lateral_ratio": medial / max(lateral, 1.0),
            "gait_symmetry": float(np.clip(symmetry, 0, 1)),
            "stance_ratio": float(stance),
            "swing_ratio": float(1 - stance),
        }
