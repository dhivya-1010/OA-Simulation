"""
Visualization Module - OsteoSense
==================================
Interactive 3D lower-limb and wearable visualization using Plotly, plus
real-time 2D sensor trend and gait trajectory charts.
"""

from __future__ import annotations
from typing import Dict, Any, List, Tuple
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from src.sensors import calculate_fsr_values, calculate_extra_sensor_values, calculate_imu_values


# Anatomical & Physical Dimensions (SI Units: Meters)
THIGH_LENGTH = 0.45
SHIN_LENGTH = 0.45
THIGH_RADIUS = 0.075
SHIN_RADIUS = 0.065
SHOE_LENGTH = 0.30
SHOE_WIDTH = 0.16


def _create_cylinder_surface(
    p1: np.ndarray,
    p2: np.ndarray,
    radius: float,
    color: str,
    opacity: float = 0.85,
    n_theta: int = 24,
    n_length: int = 10,
    name: str = "Segment",
) -> go.Surface:
    """Generate a 3D Plotly Surface for a cylinder aligned between points p1 and p2."""
    p1 = np.array(p1, dtype=float)
    p2 = np.array(p2, dtype=float)
    direction = p2 - p1
    length = float(np.linalg.norm(direction))
    if length < 1e-6:
        return None

    d = direction / length
    # Choose orthogonal vector
    if abs(d[0]) < 0.9:
        temp = np.array([1.0, 0.0, 0.0])
    else:
        temp = np.array([0.0, 1.0, 0.0])

    v = np.cross(d, temp)
    v = v / np.linalg.norm(v)
    w = np.cross(d, v)
    w = w / np.linalg.norm(w)

    theta = np.linspace(0, 2 * np.pi, n_theta)
    t = np.linspace(0, length, n_length)
    theta_grid, t_grid = np.meshgrid(theta, t)

    X = p1[0] + d[0] * t_grid + radius * (v[0] * np.cos(theta_grid) + w[0] * np.sin(theta_grid))
    Y = p1[1] + d[1] * t_grid + radius * (v[1] * np.cos(theta_grid) + w[1] * np.sin(theta_grid))
    Z = p1[2] + d[2] * t_grid + radius * (v[2] * np.cos(theta_grid) + w[2] * np.sin(theta_grid))

    colorscale = [[0.0, color], [1.0, color]]
    surface_color = np.zeros_like(X)

    return go.Surface(
        x=X,
        y=Y,
        z=Z,
        surfacecolor=surface_color,
        colorscale=colorscale,
        showscale=False,
        opacity=opacity,
        name=name,
        hoverinfo="skip",
    )


def _create_ring_surface(
    center: np.ndarray,
    radius: float,
    height: float,
    color: str,
    opacity: float = 0.9,
    n_theta: int = 24,
) -> go.Surface:
    """Generate a 3D cylindrical ring/strap."""
    theta = np.linspace(0, 2 * np.pi, n_theta)
    z = np.linspace(center[2] - height / 2.0, center[2] + height / 2.0, 6)
    theta_grid, z_grid = np.meshgrid(theta, z)

    X = center[0] + radius * np.cos(theta_grid)
    Y = center[1] + radius * np.sin(theta_grid)
    Z = z_grid

    colorscale = [[0.0, color], [1.0, color]]
    return go.Surface(
        x=X,
        y=Y,
        z=Z,
        surfacecolor=np.zeros_like(X),
        colorscale=colorscale,
        showscale=False,
        opacity=opacity,
        hoverinfo="skip",
    )


def _create_shoe_surfaces(shoe_start: np.ndarray) -> List[go.Surface]:
    """Generate 3D shoe sole and upper surfaces."""
    length = SHOE_LENGTH
    width = SHOE_WIDTH
    nx, ny = 20, 12

    x = np.linspace(shoe_start[0], shoe_start[0] + length, nx)
    y = np.linspace(-width / 2.0, width / 2.0, ny)
    X, Y = np.meshgrid(x, y)

    u = (X - shoe_start[0]) / length
    width_profile = 0.84 + 0.16 * np.sin(np.pi * u)
    Y_shoe = Y * width_profile

    sole_bottom = shoe_start[2]
    sole_thickness = 0.028
    sole_curve = 0.006 * np.sin(np.pi * u)
    Z_sole_bottom = sole_bottom + sole_curve
    Z_sole_top = Z_sole_bottom + sole_thickness

    toe_rise = 0.035 * np.clip((u - 0.68) / 0.32, 0, 1) ** 2
    heel_raise = 0.012 * np.exp(-((u - 0.08) / 0.16) ** 2)
    upper_height = 0.075
    side_factor = 1.0 - 0.18 * (np.abs(Y) / (width / 2.0)) ** 2
    Z_upper = Z_sole_top + (upper_height + toe_rise + heel_raise) * side_factor

    sole_surface = go.Surface(
        x=X,
        y=Y_shoe,
        z=Z_sole_bottom,
        surfacecolor=np.zeros_like(X),
        colorscale=[[0.0, "#1f2937"], [1.0, "#1f2937"]],
        showscale=False,
        opacity=0.95,
        hoverinfo="skip",
    )

    upper_surface = go.Surface(
        x=X,
        y=Y_shoe,
        z=Z_upper,
        surfacecolor=np.zeros_like(X),
        colorscale=[[0.0, "#475569"], [1.0, "#475569"]],
        showscale=False,
        opacity=0.85,
        hoverinfo="skip",
    )

    return [sole_surface, upper_surface]


def create_3d_limb_figure(angle_deg: float) -> go.Figure:
    """
    Build the complete interactive 3D model of the lower limb, knee sleeve,
    goniometer, straps, IMUs, acoustic piezos, thermal sensor, and 5-point FSR array.
    """
    angle_rad = np.radians(angle_deg)

    # 1. Kinematics Joint Calculations
    hip = np.array([0.0, 0.0, 0.0])
    knee = np.array([0.0, 0.0, -THIGH_LENGTH])
    ankle = knee + np.array([
        np.sin(angle_rad) * SHIN_LENGTH,
        0.0,
        -np.cos(angle_rad) * SHIN_LENGTH,
    ])
    ankle_point = ankle + np.array([0.015, 0.0, -0.055])
    shoe_start = ankle_point + np.array([0.015, 0.0, -0.025])

    # Sensor live values for tooltips
    imu = calculate_imu_values(angle_deg)
    fsr = calculate_fsr_values(angle_deg)
    extra = calculate_extra_sensor_values(angle_deg)

    fig = go.Figure()

    # 2. Add 3D Anatomical & Hardware Surfaces
    # Thigh Segment
    thigh_surf = _create_cylinder_surface(hip, knee, THIGH_RADIUS, "#38bdf8", opacity=0.75, name="Thigh")
    if thigh_surf:
        fig.add_trace(thigh_surf)

    # Shin Segment
    shin_surf = _create_cylinder_surface(knee, ankle, SHIN_RADIUS, "#34d399", opacity=0.75, name="Shin")
    if shin_surf:
        fig.add_trace(shin_surf)

    # Thigh Retention Strap
    thigh_strap_center = np.array([0.0, 0.0, -0.12])
    fig.add_trace(_create_ring_surface(thigh_strap_center, radius=0.087, height=0.055, color="#0f172a", opacity=0.9))

    # Knee Sleeve (Semi-transparent compression sleeve)
    fig.add_trace(_create_ring_surface(knee, radius=0.105, height=0.20, color="#64748b", opacity=0.4))

    # Shin Retention Strap
    shin_strap_center = knee + 0.65 * (ankle - knee)
    fig.add_trace(_create_ring_surface(shin_strap_center, radius=0.078, height=0.055, color="#0f172a", opacity=0.9))

    # Shoe Model
    for s in _create_shoe_surfaces(shoe_start):
        fig.add_trace(s)

    # 3. Ankle Connector Line & Joint Node
    fig.add_trace(
        go.Scatter3d(
            x=[ankle[0], ankle_point[0], shoe_start[0]],
            y=[ankle[1], ankle_point[1], shoe_start[1]],
            z=[ankle[2], ankle_point[2], shoe_start[2]],
            mode="lines+markers",
            line=dict(color="#0f172a", width=6),
            marker=dict(size=4, color="#0f172a"),
            hoverinfo="skip",
            showlegend=False,
        )
    )

    # 4. AS5600 Goniometer Geometry
    gonio_pivot = knee + np.array([0.0, -0.135, 0.0])
    gonio_upper_end = gonio_pivot + np.array([0.0, 0.0, 0.16])
    gonio_lower_end = gonio_pivot + np.array([np.sin(angle_rad) * 0.16, 0.0, -np.cos(angle_rad) * 0.16])

    # Goniometer Arms
    fig.add_trace(
        go.Scatter3d(
            x=[gonio_upper_end[0], gonio_pivot[0], gonio_lower_end[0]],
            y=[gonio_upper_end[1], gonio_pivot[1], gonio_lower_end[1]],
            z=[gonio_upper_end[2], gonio_pivot[2], gonio_lower_end[2]],
            mode="lines",
            line=dict(color="#0ea5e9", width=8),
            name="Goniometer Arms",
            hoverinfo="skip",
            showlegend=False,
        )
    )

    # Goniometer Angle Arc
    arc_angles = np.linspace(-np.pi / 2.0, -np.pi / 2.0 + angle_rad, 25)
    arc_radius = 0.075
    arc_x = gonio_pivot[0] + arc_radius * np.cos(arc_angles)
    arc_z = gonio_pivot[2] + arc_radius * np.sin(arc_angles)
    arc_y = np.full_like(arc_x, gonio_pivot[1] - 0.005)

    fig.add_trace(
        go.Scatter3d(
            x=arc_x,
            y=arc_y,
            z=arc_z,
            mode="lines",
            line=dict(color="#38bdf8", width=4),
            hoverinfo="skip",
            showlegend=False,
        )
    )

    # 5. Sensor Nodes & Interactive Tooltips (Scatter3D)
    sensor_names: List[str] = []
    sensor_x: List[float] = []
    sensor_y: List[float] = []
    sensor_z: List[float] = []
    sensor_colors: List[str] = []
    sensor_sizes: List[int] = []
    sensor_hovers: List[str] = []

    # AS5600 Goniometer Pivot
    sensor_names.append(f"AS5600 Goniometer ({angle_deg:.1f}°)")
    sensor_x.append(float(gonio_pivot[0]))
    sensor_y.append(float(gonio_pivot[1]))
    sensor_z.append(float(gonio_pivot[2]))
    sensor_colors.append("#0284c7")
    sensor_sizes.append(10)
    sensor_hovers.append(
        f"<b>AS5600 Goniometer</b><br>Knee Flexion Angle: <b>{angle_deg:.1f}°</b><br>Proxy: Magnetic encoder (Synthetic)"
    )

    # Thigh IMU
    thigh_imu_pos = np.array([0.0, -0.08, -0.22])
    sensor_names.append("Thigh IMU")
    sensor_x.append(float(thigh_imu_pos[0]))
    sensor_y.append(float(thigh_imu_pos[1]))
    sensor_z.append(float(thigh_imu_pos[2]))
    sensor_colors.append("#6366f1")
    sensor_sizes.append(9)
    thigh_acc = imu["thigh"]
    sensor_hovers.append(
        f"<b>Thigh IMU (6-DOF)</b><br>Accel: [{thigh_acc[0]:.2f}, {thigh_acc[1]:.2f}, {thigh_acc[2]:.2f}] m/s²<br>Gyro: [{thigh_acc[3]:.1f}, {thigh_acc[4]:.1f}, {thigh_acc[5]:.1f}] °/s"
    )

    # Shin IMU
    shin_imu_pos = knee + 0.35 * (ankle - knee) + np.array([0.0, -0.08, 0.0])
    sensor_names.append("Shin IMU")
    sensor_x.append(float(shin_imu_pos[0]))
    sensor_y.append(float(shin_imu_pos[1]))
    sensor_z.append(float(shin_imu_pos[2]))
    sensor_colors.append("#8b5cf6")
    sensor_sizes.append(9)
    shin_acc = imu["shin"]
    sensor_hovers.append(
        f"<b>Shin IMU (6-DOF)</b><br>Accel: [{shin_acc[0]:.2f}, {shin_acc[1]:.2f}, {shin_acc[2]:.2f}] m/s²<br>Gyro: [{shin_acc[3]:.1f}, {shin_acc[4]:.1f}, {shin_acc[5]:.1f}] °/s"
    )

    # Piezo 1 Acoustic
    p1_pos = knee + np.array([0.075, -0.125, 0.055])
    sensor_names.append("Piezo 1 (Acoustic)")
    sensor_x.append(float(p1_pos[0]))
    sensor_y.append(float(p1_pos[1]))
    sensor_z.append(float(p1_pos[2]))
    sensor_colors.append("#f97316")
    sensor_sizes.append(8)
    sensor_hovers.append(f"<b>Piezo Acoustic 1</b><br>Emission Level: <b>{extra['piezo1']:.3f} AU</b>")

    # Piezo 2 Acoustic
    p2_pos = knee + np.array([-0.075, -0.125, -0.055])
    sensor_names.append("Piezo 2 (Acoustic)")
    sensor_x.append(float(p2_pos[0]))
    sensor_y.append(float(p2_pos[1]))
    sensor_z.append(float(p2_pos[2]))
    sensor_colors.append("#f97316")
    sensor_sizes.append(8)
    sensor_hovers.append(f"<b>Piezo Acoustic 2</b><br>Emission Level: <b>{extra['piezo2']:.3f} AU</b>")

    # MLX90614 Thermal Sensor
    thermal_pos = knee + np.array([0.0, -0.145, 0.075])
    sensor_names.append(f"MLX90614 ({extra['temperature']:.1f}°C)")
    sensor_x.append(float(thermal_pos[0]))
    sensor_y.append(float(thermal_pos[1]))
    sensor_z.append(float(thermal_pos[2]))
    sensor_colors.append("#ef4444")
    sensor_sizes.append(9)
    sensor_hovers.append(f"<b>MLX90614 IR Thermal</b><br>Joint Temp: <b>{extra['temperature']:.2f} °C</b>")

    # 5 Plantar FSR Sensors
    fsr_offsets = [
        ("FSR 1: Heel", np.array([0.045, 0.0, 0.005]), fsr[0]),
        ("FSR 2: Medial", np.array([0.115, 0.045, 0.005]), fsr[1]),
        ("FSR 3: Lateral", np.array([0.115, -0.045, 0.005]), fsr[2]),
        ("FSR 4: Forefoot", np.array([0.205, 0.045, 0.008]), fsr[3]),
        ("FSR 5: Toe", np.array([0.265, 0.0, 0.015]), fsr[4]),
    ]

    for label, offset, force_val in fsr_offsets:
        pos = shoe_start + offset
        sensor_names.append(label)
        sensor_x.append(float(pos[0]))
        sensor_y.append(float(pos[1]))
        sensor_z.append(float(pos[2]))
        sensor_colors.append("#e11d48")
        sensor_sizes.append(8)
        sensor_hovers.append(f"<b>{label}</b><br>Force: <b>{force_val:.2f} N</b>")

    # Add all sensor markers to figure
    fig.add_trace(
        go.Scatter3d(
            x=sensor_x,
            y=sensor_y,
            z=sensor_z,
            mode="markers+text",
            marker=dict(
                size=sensor_sizes,
                color=sensor_colors,
                symbol="circle",
                line=dict(color="#ffffff", width=1.5),
            ),
            text=[f"  {n}" for n in sensor_names],
            textposition="top right",
            textfont=dict(size=10, color="#1e293b"),
            hovertext=sensor_hovers,
            hoverinfo="text",
            name="Sensors",
            showlegend=False,
        )
    )

    # 6. Camera, Lighting, and Layout Settings
    fig.update_layout(
        scene=dict(
            xaxis=dict(
                title="X",
                range=[-0.25, 0.75],
                backgroundcolor="#f8fafc",
                gridcolor="#e2e8f0",
                showbackground=True,
                zerolinecolor="#cbd5e1",
            ),
            yaxis=dict(
                title="Y",
                range=[-0.35, 0.25],
                backgroundcolor="#f8fafc",
                gridcolor="#e2e8f0",
                showbackground=True,
                zerolinecolor="#cbd5e1",
            ),
            zaxis=dict(
                title="Z",
                range=[-1.10, 0.15],
                backgroundcolor="#f8fafc",
                gridcolor="#e2e8f0",
                showbackground=True,
                zerolinecolor="#cbd5e1",
            ),
            aspectratio=dict(x=1.0, y=0.55, z=1.35),
            camera=dict(
                eye=dict(x=1.55, y=-1.55, z=0.55),
                center=dict(x=0.1, y=-0.05, z=-0.45),
            ),
        ),
        margin=dict(l=0, r=0, t=10, b=0),
        height=520,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )

    return fig


def create_trend_charts(history_df: pd.DataFrame) -> Tuple[go.Figure, go.Figure, go.Figure]:
    """
    Generate three synchronized real-time trend charts:
    1. Knee Flexion Angle vs Time
    2. Shin Angular Velocity vs Time
    3. Plantar FSR Array Pressures vs Time
    """
    if history_df.empty:
        history_df = pd.DataFrame({
            "time_s": [0.0],
            "angle_deg": [20.0],
            "angular_velocity": [0.0],
            "fsr1_heel": [24.0],
            "fsr2_medial": [22.0],
            "fsr3_lateral": [25.0],
            "fsr4_forefoot": [25.0],
            "fsr5_toe": [15.0],
        })

    # Common layout styles
    chart_layout_base = dict(
        height=210,
        margin=dict(l=40, r=20, t=30, b=30),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#f8fafc",
        xaxis=dict(
            title="Time (s)",
            showgrid=True,
            gridcolor="#f1f5f9",
            zeroline=False,
            color="#64748b",
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor="#e2e8f0",
            zeroline=False,
            color="#64748b",
        ),
        hovermode="x unified",
        legend=dict(orientation="h", y=1.2, x=0.0, font=dict(size=10)),
    )

    # 1. Knee Angle Chart
    fig_angle = go.Figure()
    fig_angle.add_trace(
        go.Scatter(
            x=history_df["time_s"],
            y=history_df["angle_deg"],
            mode="lines",
            name="Knee Angle (°)",
            line=dict(color="#0284c7", width=2.5),
            fill="tozeroy",
            fillcolor="rgba(2, 132, 199, 0.08)",
        )
    )
    fig_angle.update_layout(
        title=dict(text="<b>Knee Flexion Angle vs Time</b>", font=dict(size=12, color="#1e293b")),
        yaxis_title="Angle (°)",
        **chart_layout_base,
    )

    # 2. Angular Velocity Chart
    fig_vel = go.Figure()
    fig_vel.add_trace(
        go.Scatter(
            x=history_df["time_s"],
            y=history_df["angular_velocity"],
            mode="lines",
            name="Shin Ang. Velocity (°/s)",
            line=dict(color="#10b981", width=2.2),
            fill="tozeroy",
            fillcolor="rgba(16, 185, 129, 0.08)",
        )
    )
    fig_vel.update_layout(
        title=dict(text="<b>Shin Angular Velocity vs Time</b>", font=dict(size=12, color="#1e293b")),
        yaxis_title="Velocity (°/s)",
        **chart_layout_base,
    )

    # 3. 5-Channel FSR Pressure Chart
    fig_fsr = go.Figure()
    fsr_colors = {
        "fsr1_heel": ("Heel", "#e11d48"),
        "fsr2_medial": ("Medial", "#0d9488"),
        "fsr3_lateral": ("Lateral", "#4f46e5"),
        "fsr4_forefoot": ("Forefoot", "#d97706"),
        "fsr5_toe": ("Toe", "#9333ea"),
    }
    for col, (label, color) in fsr_colors.items():
        if col in history_df.columns:
            fig_fsr.add_trace(
                go.Scatter(
                    x=history_df["time_s"],
                    y=history_df[col],
                    mode="lines",
                    name=label,
                    line=dict(color=color, width=1.8),
                )
            )
    fig_fsr.update_layout(
        title=dict(text="<b>Plantar FSR Array Pressures vs Time</b>", font=dict(size=12, color="#1e293b")),
        yaxis_title="Force (N)",
        **chart_layout_base,
    )

    return fig_angle, fig_vel, fig_fsr
