"""Software-only wearable sensor simulation for OA screening demonstrations."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict

import numpy as np
import pandas as pd


MODE_SETTINGS: Dict[str, Dict[str, float]] = {
    "Normal gait": {
        "cycle_seconds": 1.05,
        "stance_fraction": 0.62,
        "flexion_amplitude": 47.0,
        "asymmetry": 0.02,
        "pressure_bias": 0.03,
        "noise": 1.0,
    },
    "Moderate-risk gait": {
        "cycle_seconds": 1.22,
        "stance_fraction": 0.68,
        "flexion_amplitude": 35.0,
        "asymmetry": 0.14,
        "pressure_bias": 0.16,
        "noise": 1.5,
    },
    "High-risk demonstration gait": {
        "cycle_seconds": 1.42,
        "stance_fraction": 0.75,
        "flexion_amplitude": 24.0,
        "asymmetry": 0.28,
        "pressure_bias": 0.30,
        "noise": 2.0,
    },
}


@dataclass(frozen=True)
class SimulationConfig:
    duration_seconds: float = 60.0
    sample_rate_hz: int = 50
    seed: int = 42


def _smooth_pulse(phase: np.ndarray, start: float, end: float) -> np.ndarray:
    """Return a smooth pulse between two points in a gait cycle."""
    pulse = np.zeros_like(phase)
    active = (phase >= start) & (phase < end)
    progress = (phase[active] - start) / max(end - start, 1e-9)
    pulse[active] = np.sin(np.pi * progress) ** 1.4
    return pulse


def generate_sensor_data(
    mode: str = "Normal gait", config: SimulationConfig | None = None
) -> pd.DataFrame:
    """Generate synchronized IMU, knee goniometer, FSR, and gait signals."""
    config = config or SimulationConfig()
    if mode not in MODE_SETTINGS:
        raise ValueError(f"Unknown simulation mode: {mode}")

    settings = MODE_SETTINGS[mode]
    rng = np.random.default_rng(config.seed)
    sample_count = int(config.duration_seconds * config.sample_rate_hz)
    time = np.arange(sample_count) / config.sample_rate_hz
    phase = (time / settings["cycle_seconds"]) % 1.0
    cycle_number = np.floor(time / settings["cycle_seconds"]).astype(int)
    stance = phase < settings["stance_fraction"]

    # The pulse is strongest during swing, when knee flexion naturally rises.
    swing_pulse = _smooth_pulse(phase, settings["stance_fraction"] - 0.04, 0.98)
    stance_pulse = _smooth_pulse(phase, 0.04, settings["stance_fraction"] - 0.08)
    # Keep a small persistent side bias while adding cycle-to-cycle variation.
    asymmetry_wave = settings["asymmetry"] * (
        0.75 + 0.25 * np.sin(2 * np.pi * cycle_number / 2)
    )
    knee_angle = (
        12.0
        + settings["flexion_amplitude"] * swing_pulse
        + 4.0 * stance_pulse
        + 2.0 * asymmetry_wave
        + rng.normal(0, settings["noise"] * 0.18, sample_count)
    )
    knee_angle = np.clip(knee_angle, 5.0, 100.0)

    sample_period = 1.0 / config.sample_rate_hz
    angular_velocity = np.gradient(knee_angle, sample_period)
    # IMU values are demonstration signals, not calibrated clinical measurements.
    accel_x = 0.08 * np.sin(2 * np.pi * phase) + rng.normal(0, 0.025, sample_count)
    accel_y = 0.10 * np.cos(2 * np.pi * phase) + rng.normal(0, 0.025, sample_count)
    accel_z = 1.0 + 0.15 * stance.astype(float) + 0.04 * np.sin(4 * np.pi * phase)
    accel_z += rng.normal(0, 0.02, sample_count)
    gyro_x = 7.0 * np.sin(2 * np.pi * phase) + rng.normal(0, 0.7, sample_count)
    gyro_y = 3.0 * np.cos(2 * np.pi * phase) + rng.normal(0, 0.5, sample_count)
    gyro_z = angular_velocity + rng.normal(0, settings["noise"] * 0.7, sample_count)

    stance_pulse = np.maximum(stance_pulse, 0.02)
    heel = 75.0 * stance_pulse * (1.0 - 0.15 * asymmetry_wave)
    medial = 52.0 * stance_pulse * (1.0 + settings["pressure_bias"])
    lateral = 45.0 * stance_pulse * (1.0 - settings["pressure_bias"])
    forefoot_pulse = _smooth_pulse(phase, 0.35, 0.78)
    left_forefoot = 68.0 * forefoot_pulse * (1.0 + asymmetry_wave)
    right_forefoot = 68.0 * forefoot_pulse * (1.0 - asymmetry_wave)
    pressure_columns = [heel, medial, lateral, left_forefoot, right_forefoot]
    pressure_data = [
        np.clip(values + rng.normal(0, settings["noise"] * 0.9, sample_count), 0, 100)
        for values in pressure_columns
    ]

    return pd.DataFrame(
        {
            "timestamp": time,
            "accel_x": accel_x,
            "accel_y": accel_y,
            "accel_z": accel_z,
            "gyro_x": gyro_x,
            "gyro_y": gyro_y,
            "gyro_z": gyro_z,
            "knee_angle": knee_angle,
            "fsr_heel": pressure_data[0],
            "fsr_medial": pressure_data[1],
            "fsr_lateral": pressure_data[2],
            "fsr_forefoot_left": pressure_data[3],
            "fsr_forefoot_right": pressure_data[4],
            "gait_phase": phase,
            "gait_phase_type": np.where(stance, "stance", "swing"),
            "step_id": cycle_number,
        }
    )


if __name__ == "__main__":
    sample = generate_sensor_data()
    sample.to_csv("data/simulated_sensor_data.csv", index=False)
    print(f"Generated {len(sample)} samples in data/simulated_sensor_data.csv")
