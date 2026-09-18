"""
OA Risk Assessment Engine (Demonstration Only)
==============================================
Multi-factor heuristic screening algorithm for early knee osteoarthritis risk indicators:
1. Joint Range of Motion (ROM) / Stiffness Deficit (up to 40 pts)
2. Medial vs Lateral Plantar Pressure Asymmetry (up to 30 pts)
3. Kinematic Movement Smoothness Deficit (up to 20 pts)
4. Vibroacoustic / Acoustic Emission Proxy (up to 5 pts)
5. Peri-patellar Thermal Elevation Proxy (up to 5 pts)

Total Score Range: 0 - 100
Risk Categorization:
  - LOW: < 30.0
  - MODERATE: 30.0 - 65.0
  - HIGH: > 65.0

CRITICAL NOTICE:
This engine is a software prototype intended for non-clinical demonstration
and educational screening simulation only. It is NOT a clinical diagnostic tool
and has not been clinically validated.
"""

from __future__ import annotations
from typing import Dict, Any
import numpy as np
from src.sensors import calculate_fsr_values, calculate_extra_sensor_values
from src.gait import calculate_gait_parameters


def calculate_oa_risk(angle_deg: float) -> Dict[str, Any]:
    """
    Compute multi-factor OA risk score and individual parameter contributions.
    
    Parameters:
        angle_deg: Current knee flexion angle in degrees.
        
    Returns:
        Dict containing total score, risk level, and component breakdown.
    """
    gait = calculate_gait_parameters(angle_deg)
    fsr = calculate_fsr_values(angle_deg)
    extra = calculate_extra_sensor_values(angle_deg)

    # --------------------------------------------------------
    # 1. Stiffness / ROM Deficit Component (Max: 40 pts)
    # --------------------------------------------------------
    if angle_deg < 95.0:
        rom_component = 40.0
    elif angle_deg < 105.0:
        rom_component = 25.0
    else:
        rom_component = 0.0

    # --------------------------------------------------------
    # 2. Plantar Pressure Asymmetry Component (Max: 30 pts)
    # --------------------------------------------------------
    medial = fsr[1]
    lateral = fsr[2]
    pressure_asymmetry = float(
        abs(medial - lateral) / max((medial + lateral) / 2.0, 1e-6) * 100.0
    )

    if pressure_asymmetry > 10.0:
        pressure_component = 30.0
    elif pressure_asymmetry > 6.0:
        pressure_component = 18.0
    else:
        pressure_component = 0.0

    # --------------------------------------------------------
    # 3. Movement Smoothness Deficit Component (Max: 20 pts)
    # --------------------------------------------------------
    smoothness_component = float(
        max(0.0, 80.0 - gait["movement_smoothness"]) / 80.0 * 20.0
    )

    # --------------------------------------------------------
    # 4. Acoustic Emission Component (Max: 5 pts)
    # --------------------------------------------------------
    acoustic_level = (extra["piezo1"] + extra["piezo2"]) / 2.0
    acoustic_component = float(
        np.clip((acoustic_level - 0.30) / 0.20 * 5.0, 0.0, 5.0)
    )

    # --------------------------------------------------------
    # 5. Peri-patellar Thermal Component (Max: 5 pts)
    # --------------------------------------------------------
    thermal_component = float(
        np.clip((extra["temperature"] - 35.0) / 1.5 * 5.0, 0.0, 5.0)
    )

    # Total aggregate score (0 to 100)
    score = float(
        np.clip(
            rom_component
            + pressure_component
            + smoothness_component
            + acoustic_component
            + thermal_component,
            0.0,
            100.0,
        )
    )

    # Stratification
    if score < 30.0:
        level = "LOW"
        color = "#10b981"  # Emerald green
    elif score <= 65.0:
        level = "MODERATE"
        color = "#f59e0b"  # Amber
    else:
        level = "HIGH"
        color = "#ef4444"  # Red / Coral

    return {
        "score": score,
        "level": level,
        "level_color": color,
        "rom_component": rom_component,
        "pressure_component": pressure_component,
        "smoothness_component": smoothness_component,
        "acoustic_component": acoustic_component,
        "thermal_component": thermal_component,
        "pressure_asymmetry": pressure_asymmetry,
        "max_components": {
            "rom": 40.0,
            "pressure": 30.0,
            "smoothness": 20.0,
            "acoustic": 5.0,
            "thermal": 5.0,
        },
    }
