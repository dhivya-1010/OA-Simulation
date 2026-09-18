"""
Gait Analysis Module - OsteoSense
==================================
Computes derived kinematic and kinetic gait parameters from wearable sensor data:
- Knee Range of Motion (ROM) proxy
- Angular Velocity (deg/s)
- Angular Acceleration (deg/s^2)
- Movement Smoothness Index (%)
- Medial/Lateral Plantar Pressure Index
- Total Plantar Force (N)
- Heel Loading Ratio (%)
- Stance Phase Ratio Proxy (%)
- Swing Phase Ratio Proxy (%)

NOTE: All derived parameters are synthetic demonstration proxies and
are not clinically calibrated diagnostic measurements.
"""

from __future__ import annotations
from typing import Dict, Any
import numpy as np
from src.sensors import calculate_fsr_values


def calculate_gait_parameters(angle_deg: float) -> Dict[str, float]:
    """
    Derive instantaneous demonstration gait parameters from the current knee angle.
    
    Parameters:
        angle_deg: Current knee flexion angle in degrees.
        
    Returns:
        Dictionary of calculated gait metrics.
    """
    angle = float(angle_deg)
    rad = np.radians(angle)

    # Angular velocity proxy from lower-leg kinematics
    angular_velocity = 45.0 * np.sin(rad)

    # Angular acceleration proxy
    angular_acceleration = 20.0 * np.cos(rad)

    # Movement smoothness proxy (inverse of acceleration spikes)
    movement_smoothness = float(
        100.0 - min(abs(angular_acceleration) * 1.5, 100.0)
    )

    # FSR-derived plantar loading features
    fsr = calculate_fsr_values(angle)
    total_pressure = float(np.sum(fsr))

    # Medial vs Lateral balance (important OA compartment loading proxy)
    medial_lateral_ratio = float(
        fsr[1] / max(fsr[2], 1e-6)
    )

    # Heel loading ratio
    heel_loading_ratio = float(
        (fsr[0] / max(total_pressure, 1e-6)) * 100.0
    )

    # Stance / Swing demonstration phase proxies
    stance_ratio = float(
        np.clip(60.0 - 0.15 * angle, 35.0, 65.0)
    )
    swing_ratio = float(100.0 - stance_ratio)

    return {
        "rom_proxy": angle,
        "angular_velocity": float(angular_velocity),
        "angular_acceleration": float(angular_acceleration),
        "movement_smoothness": movement_smoothness,
        "medial_lateral_ratio": medial_lateral_ratio,
        "total_pressure": total_pressure,
        "heel_loading_ratio": heel_loading_ratio,
        "stance_ratio": stance_ratio,
        "swing_ratio": swing_ratio,
    }
