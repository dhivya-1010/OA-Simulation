"""Simple, non-clinical demonstration risk scoring for the prototype."""

from __future__ import annotations

from typing import Any, Dict


def calculate_risk(features: Dict[str, Any]) -> Dict[str, Any]:
    """Return a 0-100 heuristic score and category from extracted features.

    These weights and thresholds are illustrative only and are not clinically validated.
    """
    score = 0.0
    score += max(0.0, 35.0 - features["knee_rom"]) * 1.35
    score += max(0.0, features["mean_knee_angle"] - 30.0) * 0.35
    score += max(0.0, features["medial_lateral_pressure_ratio"] - 1.25) * 18.0
    score += max(0.0, 0.92 - features["gait_symmetry"]) * 100.0
    score += max(0.0, features["stance_swing_ratio"] - 2.0) * 5.0
    score += min(features["angular_jerk_rms"] / 250.0, 1.0) * 8.0
    score = round(min(max(score, 0.0), 100.0), 1)

    if score < 30:
        category = "LOW"
    elif score < 60:
        category = "MODERATE"
    else:
        category = "HIGH"
    return {"risk_score": score, "risk_category": category}
