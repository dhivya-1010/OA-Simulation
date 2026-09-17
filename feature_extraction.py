"""Feature calculations for simulated gait and lower-limb sensor data."""

from __future__ import annotations

from typing import Any, Dict

import numpy as np
import pandas as pd


PRESSURE_COLUMNS = [
    "fsr_heel",
    "fsr_medial",
    "fsr_lateral",
    "fsr_forefoot_left",
    "fsr_forefoot_right",
]


def extract_features(data: pd.DataFrame, sample_rate_hz: int = 50) -> Dict[str, Any]:
    """Calculate interpretable movement, pressure, and gait summary features."""
    if data.empty:
        raise ValueError("At least one sensor sample is required")

    angle = data["knee_angle"].to_numpy(dtype=float)
    dt = 1.0 / sample_rate_hz
    angular_velocity = np.gradient(angle, dt)
    angular_acceleration = np.gradient(angular_velocity, dt)
    angular_jerk = np.gradient(angular_acceleration, dt)

    pressure_means = data[PRESSURE_COLUMNS].mean()
    medial_lateral_ratio = float(
        pressure_means["fsr_medial"] / max(pressure_means["fsr_lateral"], 1e-6)
    )
    left = float(data["fsr_forefoot_left"].mean())
    right = float(data["fsr_forefoot_right"].mean())
    gait_symmetry = 1.0 - abs(left - right) / max(left + right, 1e-6)
    stance_fraction = float((data["gait_phase_type"] == "stance").mean())
    swing_fraction = 1.0 - stance_fraction

    return {
        "knee_rom": float(angle.max() - angle.min()),
        "mean_knee_angle": float(angle.mean()),
        "peak_knee_flexion": float(angle.max()),
        "mean_angular_velocity": float(np.mean(np.abs(angular_velocity))),
        "peak_angular_velocity": float(np.max(np.abs(angular_velocity))),
        "angular_jerk_rms": float(np.sqrt(np.mean(angular_jerk**2))),
        "pressure_distribution": {
            name.replace("fsr_", ""): float(value)
            for name, value in pressure_means.items()
        },
        "medial_lateral_pressure_ratio": medial_lateral_ratio,
        "gait_symmetry": float(np.clip(gait_symmetry, 0, 1)),
        "stance_swing_ratio": float(stance_fraction / max(swing_fraction, 1e-6)),
        "stance_fraction": stance_fraction,
        "swing_fraction": swing_fraction,
        "step_count": int(data["step_id"].nunique()),
        "step_duration_seconds": float(data["timestamp"].iloc[-1] / max(data["step_id"].iloc[-1], 1)),
    }
