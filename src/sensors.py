"""
Sensors Module - OsteoSense Multi-Sensor Simulation
====================================================
Simulates lower-limb wearable sensing components:
1. AS5600 Magnetic Angle Sensor / Goniometer
2. Thigh IMU (6-DOF: Accel X/Y/Z, Gyro X/Y/Z)
3. Shin IMU (6-DOF: Accel X/Y/Z, Gyro X/Y/Z)
4. Plantar FSR Array (5 Channels: Heel, Medial, Lateral, Forefoot, Toe)
5. Acoustic Sensors (Piezo 1 & Piezo 2)
6. Thermal Sensor (MLX90614 Non-contact IR Thermometer)

NOTE: All sensor signals generated in this module are synthetic demonstration
proxies for software screening prototypes and are not calibrated clinical measurements.
"""

from __future__ import annotations
from typing import Dict, Any, Tuple
import numpy as np


def calculate_imu_values(angle_deg: float) -> Dict[str, Tuple[float, float, float, float, float, float]]:
    """
    Calculate synthetic 6-DOF IMU data for Thigh and Shin based on knee flexion angle.
    
    Returns:
        Dict with keys 'thigh' and 'shin', each mapping to:
        (accel_x, accel_y, accel_z, gyro_x, gyro_y, gyro_z)
    """
    angle_rad = np.radians(angle_deg)

    # Thigh IMU (quasi-stationary reference segment)
    thigh_ax = 0.05
    thigh_ay = 0.02
    thigh_az = 9.81
    thigh_gx = 0.0
    thigh_gy = 0.0
    thigh_gz = 0.0

    # Shin IMU (rotates with lower leg relative to vertical)
    shin_ax = 2.0 * np.sin(angle_rad)
    shin_ay = 0.15 * np.cos(angle_rad)
    shin_az = 9.81 * np.cos(angle_rad)
    shin_gx = 0.0
    shin_gy = 45.0 * np.sin(angle_rad)
    shin_gz = 0.0

    return {
        "thigh": (thigh_ax, thigh_ay, thigh_az, thigh_gx, thigh_gy, thigh_gz),
        "shin": (shin_ax, shin_ay, shin_az, shin_gx, shin_gy, shin_gz),
    }


def calculate_fsr_values(angle_deg: float) -> np.ndarray:
    """
    Calculate synthetic plantar force values across 5 anatomical locations.
    
    Locations:
        FSR 1: Heel (N)
        FSR 2: Medial midfoot (N)
        FSR 3: Lateral midfoot (N)
        FSR 4: Forefoot / Metatarsal (N)
        FSR 5: Hallux / Toe (N)
    
    Returns:
        numpy.ndarray of 5 float force values [fsr1, fsr2, fsr3, fsr4, fsr5]
    """
    angle_rad = np.radians(angle_deg)

    # Heel contact force proxy
    fsr1 = 18.0 + 6.0 * np.cos(angle_rad)
    # Medial midfoot loading
    fsr2 = 22.0 + 8.0 * np.sin(angle_rad)
    # Lateral midfoot loading
    fsr3 = 20.0 + 5.0 * np.cos(angle_rad)
    # Medial forefoot loading
    fsr4 = 25.0 + 10.0 * np.sin(angle_rad)
    # Toe off force proxy
    fsr5 = 15.0 + 7.0 * np.sin(angle_rad)

    return np.array([fsr1, fsr2, fsr3, fsr4, fsr5], dtype=float)


def calculate_extra_sensor_values(angle_deg: float, velocity_deg_s: float = 0.0) -> Dict[str, float]:
    """
    Calculate synthetic acoustic (Piezo 1/2) and joint temperature (MLX90614) values.
    Dynamically responds to movement velocity and joint flexion kinematics.
    
    Returns:
        Dict with keys 'piezo1' (AU), 'piezo2' (AU), 'temperature' (deg C)
    """
    angle_rad = np.radians(angle_deg)
    abs_vel_norm = min(abs(float(velocity_deg_s)) / 45.0, 1.5)

    angle_acoustic = 0.12 * abs(np.sin(angle_rad * 2.0)) + 0.08 * abs(np.sin(angle_rad * 3.5))

    flexion_bias = 0.15 * abs_vel_norm if velocity_deg_s > 0 else 0.05 * abs_vel_norm
    piezo1 = 0.16 + 0.38 * abs_vel_norm + angle_acoustic + flexion_bias

    extension_bias = 0.14 * abs_vel_norm if velocity_deg_s < 0 else 0.04 * abs_vel_norm
    piezo2 = 0.14 + 0.32 * abs_vel_norm + 0.10 * abs(np.cos(angle_rad)) + extension_bias

    # MLX90614 simulated peri-patellar skin temperature (°C)
    temperature = 34.5 + 0.8 * abs(np.sin(angle_rad))

    return {
        "piezo1": float(piezo1),
        "piezo2": float(piezo2),
        "temperature": float(temperature),
    }


def get_movement_angle(mode: str, frame: int, manual_angle: float = 20.0) -> float:
    """
    Compute current knee flexion angle (degrees) based on movement mode and animation frame.
    
    Modes:
        - 'Manual': Returns user-selected manual slider angle (0° to 120°).
        - 'Walking': Smooth continuous harmonic Fourier gait cycle reaching ~2° extension and ~38° swing.
        - 'Sit-to-Stand': Smooth continuous transition between seated (85°) and standing (1.5°).
    """
    if mode == "Manual":
        return float(np.clip(manual_angle, 0.0, 120.0))

    elif mode == "Walking":
        # Harmonic Fourier gait curve strictly >= 0° reaching ~2° extension
        t = (frame % 90) / 90.0
        phi = t * 2.0 * np.pi
        angle = (
            18.86
            - 8.15 * np.cos(phi)
            - 7.78 * np.sin(phi)
            - 7.12 * np.cos(2.0 * phi)
            + 6.79 * np.sin(2.0 * phi)
            - 1.12 * np.cos(3.0 * phi)
            + 0.09 * np.sin(3.0 * phi)
        )
        return float(np.clip(angle, 0.0, 120.0))

    elif mode == "Sit-to-Stand":
        # Smooth continuous cosine oscillation between seated (85°) and standing (1.5°)
        t = (frame % 120) / 120.0
        phi = t * 2.0 * np.pi
        angle = 43.25 + 41.75 * np.cos(phi)
        return float(np.clip(angle, 0.0, 120.0))

    return float(np.clip(manual_angle, 0.0, 120.0))


def get_all_sensor_readings(angle_deg: float) -> Dict[str, Any]:
    """
    Convenience aggregator for all synthetic sensor channels at a given knee angle.
    """
    imu = calculate_imu_values(angle_deg)
    fsr = calculate_fsr_values(angle_deg)
    extra = calculate_extra_sensor_values(angle_deg)

    return {
        "angle_deg": angle_deg,
        "thigh_imu": {
            "accel_x": imu["thigh"][0],
            "accel_y": imu["thigh"][1],
            "accel_z": imu["thigh"][2],
            "gyro_x": imu["thigh"][3],
            "gyro_y": imu["thigh"][4],
            "gyro_z": imu["thigh"][5],
        },
        "shin_imu": {
            "accel_x": imu["shin"][0],
            "accel_y": imu["shin"][1],
            "accel_z": imu["shin"][2],
            "gyro_x": imu["shin"][3],
            "gyro_y": imu["shin"][4],
            "gyro_z": imu["shin"][5],
        },
        "fsr": {
            "fsr1_heel": fsr[0],
            "fsr2_medial": fsr[1],
            "fsr3_lateral": fsr[2],
            "fsr4_forefoot": fsr[3],
            "fsr5_toe": fsr[4],
            "total_pressure": float(np.sum(fsr)),
        },
        "acoustic": {
            "piezo1": extra["piezo1"],
            "piezo2": extra["piezo2"],
            "mean_level": (extra["piezo1"] + extra["piezo2"]) / 2.0,
        },
        "thermal": {
            "temperature_c": extra["temperature"],
        },
    }
