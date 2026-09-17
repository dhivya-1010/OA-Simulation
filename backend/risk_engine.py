"""Illustrative risk scoring. It is not clinically validated."""

from __future__ import annotations


def calculate_risk(features: dict) -> dict:
    """Map rolling features to a 0-100 demonstration risk score."""
    score = 0.0
    score += max(0.0, 16.0 - features["knee_rom"]) * 3.2
    score += max(0.0, 0.98 - features["gait_symmetry"]) * 160.0
    score += max(0.0, features["medial_lateral_ratio"] - 1.05) * 18.0
    score += min(features["angular_jerk"] / 500.0, 1.0) * 6.0
    score = round(min(max(score, 0.0), 100.0), 1)
    category = "LOW" if score < 30 else "MODERATE" if score < 65 else "HIGH"
    return {"score": score, "category": category}
