import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.widgets import Slider, RadioButtons, Button


# ============================================================
# PARAMETERS
# ============================================================

thigh_length = 0.45
shin_length = 0.45

thigh_radius = 0.075
shin_radius = 0.065

# Shoe
shoe_length = 0.30
shoe_width = 0.16
shoe_height = 0.085

# Initial knee angle
knee_angle_deg = 20


# ============================================================
# DRAW CYLINDRICAL SEGMENT
# ============================================================

def draw_segment(ax, start, end, radius, color, alpha=0.85):

    start = np.array(start)
    end = np.array(end)

    direction = end - start
    length = np.linalg.norm(direction)

    if length == 0:
        return

    direction = direction / length

    if abs(direction[0]) < 0.9:
        temp = np.array([1.0, 0.0, 0.0])
    else:
        temp = np.array([0.0, 1.0, 0.0])

    v = np.cross(direction, temp)
    v = v / np.linalg.norm(v)

    w = np.cross(direction, v)
    w = w / np.linalg.norm(w)

    theta = np.linspace(0, 2 * np.pi, 40)
    t = np.linspace(0, length, 20)

    theta_grid, t_grid = np.meshgrid(theta, t)

    x = (
        start[0]
        + direction[0] * t_grid
        + radius * (
            v[0] * np.cos(theta_grid)
            + w[0] * np.sin(theta_grid)
        )
    )

    y = (
        start[1]
        + direction[1] * t_grid
        + radius * (
            v[1] * np.cos(theta_grid)
            + w[1] * np.sin(theta_grid)
        )
    )

    z = (
        start[2]
        + direction[2] * t_grid
        + radius * (
            v[2] * np.cos(theta_grid)
            + w[2] * np.sin(theta_grid)
        )
    )

    ax.plot_surface(
        x,
        y,
        z,
        color=color,
        alpha=alpha,
        edgecolor="none"
    )


# ============================================================
# DRAW RING / STRAP
# ============================================================

def draw_ring(
    ax,
    center,
    radius,
    height,
    color,
    alpha=0.75
):

    theta = np.linspace(0, 2 * np.pi, 50)

    z = np.linspace(
        center[2] - height / 2,
        center[2] + height / 2,
        10
    )

    theta_grid, z_grid = np.meshgrid(theta, z)

    x = center[0] + radius * np.cos(theta_grid)
    y = center[1] + radius * np.sin(theta_grid)

    ax.plot_surface(
        x,
        y,
        z_grid,
        color=color,
        alpha=alpha,
        edgecolor="none"
    )


# ============================================================
# KNEE SLEEVE
# ============================================================

def draw_knee_sleeve(
    ax,
    center,
    radius,
    height,
    color,
    alpha=0.35
):

    theta = np.linspace(0, 2 * np.pi, 50)

    z = np.linspace(
        center[2] - height / 2,
        center[2] + height / 2,
        15
    )

    theta_grid, z_grid = np.meshgrid(theta, z)

    x = center[0] + radius * np.cos(theta_grid)
    y = center[1] + radius * np.sin(theta_grid)

    ax.plot_surface(
        x,
        y,
        z_grid,
        color=color,
        alpha=alpha,
        edgecolor="none"
    )


# ============================================================
# GONIOMETER
# ============================================================

def draw_goniometer(ax, knee, knee_angle_deg):

    pivot = knee + np.array([
        0.0,
        -0.135,
        0.0
    ])

    # Sensor body
    body_width = 0.04
    body_height = 0.11

    x = np.linspace(
        pivot[0] - body_width / 2,
        pivot[0] + body_width / 2,
        10
    )

    z = np.linspace(
        pivot[2] - body_height / 2,
        pivot[2] + body_height / 2,
        15
    )

    X, Z = np.meshgrid(x, z)
    Y = np.full_like(X, pivot[1])

    ax.plot_surface(
        X,
        Y,
        Z,
        color="black",
        alpha=0.95,
        edgecolor="none"
    )

    # Upper arm
    upper_direction = np.array([
        0.0,
        0.0,
        1.0
    ])

    upper_end = pivot + upper_direction * 0.16

    ax.plot(
        [pivot[0], upper_end[0]],
        [pivot[1], upper_end[1]],
        [pivot[2], upper_end[2]],
        color="black",
        linewidth=5
    )

    # Lower arm
    angle = np.radians(knee_angle_deg)

    lower_direction = np.array([
        np.sin(angle),
        0.0,
        -np.cos(angle)
    ])

    lower_end = pivot + lower_direction * 0.16

    ax.plot(
        [pivot[0], lower_end[0]],
        [pivot[1], lower_end[1]],
        [pivot[2], lower_end[2]],
        color="black",
        linewidth=5
    )

    # Rotation point
    ax.scatter(
        pivot[0],
        pivot[1],
        pivot[2],
        s=110,
        color="white",
        edgecolor="black",
        linewidth=2,
        zorder=10
    )

    # Angle arc
    arc_angles = np.linspace(
        -np.pi / 2,
        -np.pi / 2 + angle,
        40
    )

    arc_radius = 0.075

    arc_x = (
        pivot[0]
        + arc_radius * np.cos(arc_angles)
    )

    arc_z = (
        pivot[2]
        + arc_radius * np.sin(arc_angles)
    )

    arc_y = np.full_like(
        arc_x,
        pivot[1] - 0.005
    )

    ax.plot(
        arc_x,
        arc_y,
        arc_z,
        linewidth=3
    )

    # Labels
    ax.text(
        pivot[0] + 0.035,
        pivot[1] - 0.015,
        pivot[2] + 0.10,
        "GONIOMETER",
        fontsize=9,
        fontweight="bold"
    )

    ax.text(
        pivot[0] + 0.035,
        pivot[1] - 0.015,
        pivot[2] + 0.055,
        f"Angle: {knee_angle_deg:.0f}°",
        fontsize=10,
        fontweight="bold"
    )


# ============================================================
# IMU SENSOR
# ============================================================

def draw_imu(ax, center, label):

    center = np.array(center)

    width = 0.055
    depth = 0.035
    height = 0.025

    x = np.array([
        center[0] - width / 2,
        center[0] + width / 2
    ])

    y = np.array([
        center[1] - depth / 2,
        center[1] + depth / 2
    ])

    z = np.array([
        center[2] - height / 2,
        center[2] + height / 2
    ])

    # Bottom
    X, Y = np.meshgrid(x, y)

    ax.plot_surface(
        X,
        Y,
        np.full_like(X, z[0]),
        color="black",
        alpha=0.95
    )

    # Top
    ax.plot_surface(
        X,
        Y,
        np.full_like(X, z[1]),
        color="black",
        alpha=0.95
    )

    # Front
    X, Z = np.meshgrid(x, z)

    ax.plot_surface(
        X,
        np.full_like(X, y[0]),
        Z,
        color="black",
        alpha=0.95
    )

    # Back
    ax.plot_surface(
        X,
        np.full_like(X, y[1]),
        Z,
        color="black",
        alpha=0.95
    )

    # Left
    Y, Z = np.meshgrid(y, z)

    ax.plot_surface(
        np.full_like(Y, x[0]),
        Y,
        Z,
        color="black",
        alpha=0.95
    )

    # Right
    ax.plot_surface(
        np.full_like(Y, x[1]),
        Y,
        Z,
        color="black",
        alpha=0.95
    )

    # Center
    ax.scatter(
        center[0],
        center[1],
        center[2],
        s=25,
        color="white"
    )

    # Label
    ax.text(
        center[0] + 0.04,
        center[1],
        center[2],
        label,
        fontsize=9,
        fontweight="bold"
    )


# ============================================================
# VIRTUAL IMU DATA
# ============================================================

def calculate_imu_values(angle_deg):

    angle = np.radians(angle_deg)

    # --------------------------------------------------------
    # THIGH IMU
    # --------------------------------------------------------

    # Thigh is stationary in this simulation
    thigh_ax = 0.05
    thigh_ay = 0.02
    thigh_az = 9.81

    thigh_gx = 0.0
    thigh_gy = 0.0
    thigh_gz = 0.0

    # --------------------------------------------------------
    # SHIN IMU
    # --------------------------------------------------------

    shin_ax = 2.0 * np.sin(angle)

    shin_ay = 0.15 * np.cos(angle)

    shin_az = 9.81 * np.cos(angle)

    shin_gx = 0.0

    shin_gy = 45.0 * np.sin(angle)

    shin_gz = 0.0

    return {
        "thigh": (
            thigh_ax,
            thigh_ay,
            thigh_az,
            thigh_gx,
            thigh_gy,
            thigh_gz
        ),

        "shin": (
            shin_ax,
            shin_ay,
            shin_az,
            shin_gx,
            shin_gy,
            shin_gz
        )
    }


# ============================================================
# VIRTUAL FSR VALUES
# ============================================================

def calculate_fsr_values(angle_deg):

    angle = np.radians(angle_deg)

    # --------------------------------------------------------
    # 5 VIRTUAL FSR SENSORS
    # --------------------------------------------------------

    # Heel
    fsr1 = 18 + 6 * np.cos(angle)

    # Medial midfoot
    fsr2 = 22 + 8 * np.sin(angle)

    # Lateral midfoot
    fsr3 = 20 + 5 * np.cos(angle)

    # Medial forefoot
    fsr4 = 25 + 10 * np.sin(angle)

    # Toe
    fsr5 = 15 + 7 * np.sin(angle)

    return np.array([
        fsr1,
        fsr2,
        fsr3,
        fsr4,
        fsr5
    ])


# ============================================================
# VIRTUAL ACOUSTIC + THERMAL SENSOR VALUES
# ============================================================

def calculate_extra_sensor_values(angle_deg):

    angle = np.radians(angle_deg)

    # These are synthetic values for simulation/demo only.
    # They are NOT calibrated clinical measurements.

    # Piezo acoustic sensors
    piezo1 = 0.35 + 0.15 * abs(np.sin(angle))
    piezo2 = 0.28 + 0.12 * abs(np.cos(angle))

    # MLX90614 simulated skin/joint temperature
    temperature = 34.5 + 0.8 * abs(np.sin(angle))

    return {
        "piezo1": piezo1,
        "piezo2": piezo2,
        "temperature": temperature
    }


# ============================================================
# DRAW SMALL SENSOR MARKER
# ============================================================

def draw_sensor_marker(
    ax,
    center,
    label,
    color="black",
    marker_size=100
):

    center = np.array(center)

    ax.scatter(
        center[0],
        center[1],
        center[2],
        s=marker_size,
        color=color,
        edgecolor="black",
        linewidth=1.2,
        zorder=25
    )

    ax.text(
        center[0] + 0.025,
        center[1],
        center[2] + 0.025,
        label,
        fontsize=7,
        fontweight="bold"
    )


# ============================================================
# DRAW PIEZO + THERMAL SENSORS
# ============================================================

def draw_extra_sensors(ax, knee, ankle_point):

    # Two acoustic sensors around the knee sleeve
    piezo1_position = knee + np.array([
        0.075,
        -0.125,
        0.055
    ])

    piezo2_position = knee + np.array([
        -0.075,
        -0.125,
        -0.055
    ])

    # MLX90614 near the knee
    thermal_position = knee + np.array([
        0.0,
        -0.145,
        0.075
    ])

    draw_sensor_marker(
        ax,
        piezo1_position,
        "PIEZO 1",
        color="darkorange",
        marker_size=95
    )

    draw_sensor_marker(
        ax,
        piezo2_position,
        "PIEZO 2",
        color="darkorange",
        marker_size=95
    )

    draw_sensor_marker(
        ax,
        thermal_position,
        "MLX90614",
        color="crimson",
        marker_size=95
    )

# ============================================================
# COMPLETE VIRTUAL SENSOR DATA PANEL
# ============================================================

def draw_sensor_panel(fig, angle_deg):

    imu_data = calculate_imu_values(angle_deg)

    thigh = imu_data["thigh"]
    shin = imu_data["shin"]

    fsr = calculate_fsr_values(angle_deg)

    extra = calculate_extra_sensor_values(angle_deg)

    piezo1 = extra["piezo1"]
    piezo2 = extra["piezo2"]
    temperature = extra["temperature"]

    text = (
        "OSTEOSENSE - VIRTUAL SENSOR DATA\n\n"

        "AS5600 / GONIOMETER\n"
        f"  Knee Angle : {angle_deg:6.1f} deg\n\n"

        "THIGH IMU\n"
        f"  Acc  X : {thigh[0]:6.2f} m/s2\n"
        f"  Acc  Y : {thigh[1]:6.2f} m/s2\n"
        f"  Acc  Z : {thigh[2]:6.2f} m/s2\n"
        f"  Gyro X : {thigh[3]:6.2f} deg/s\n"
        f"  Gyro Y : {thigh[4]:6.2f} deg/s\n"
        f"  Gyro Z : {thigh[5]:6.2f} deg/s\n\n"

        "SHIN IMU\n"
        f"  Acc  X : {shin[0]:6.2f} m/s2\n"
        f"  Acc  Y : {shin[1]:6.2f} m/s2\n"
        f"  Acc  Z : {shin[2]:6.2f} m/s2\n"
        f"  Gyro X : {shin[3]:6.2f} deg/s\n"
        f"  Gyro Y : {shin[4]:6.2f} deg/s\n"
        f"  Gyro Z : {shin[5]:6.2f} deg/s\n\n"

        "PLANTAR FSR ARRAY\n"
        f"  FSR 1 Heel      : {fsr[0]:6.2f} N\n"
        f"  FSR 2 Medial    : {fsr[1]:6.2f} N\n"
        f"  FSR 3 Lateral   : {fsr[2]:6.2f} N\n"
        f"  FSR 4 Forefoot  : {fsr[3]:6.2f} N\n"
        f"  FSR 5 Toe       : {fsr[4]:6.2f} N\n\n"

        "ACOUSTIC SENSORS\n"
        f"  Piezo 1 Level   : {piezo1:6.3f}\n"
        f"  Piezo 2 Level   : {piezo2:6.3f}\n\n"

        "THERMAL SENSOR\n"
        f"  MLX90614        : {temperature:6.2f} C\n\n"

        "NOTE: All sensor values are synthetic."
    )

    fig.text(
        0.018,
        0.985,
        text,
        fontsize=7.2,
        family="monospace",
        verticalalignment="top"
    )



# ============================================================
# LEGEND
# ============================================================


# ============================================================
# SHOE
# ============================================================

def draw_shoe(ax, ankle_point):

    shoe_start = ankle_point + np.array([
        0.015,
        0.0,
        -0.025
    ])

    length = shoe_length
    width = shoe_width

    nx = 45
    ny = 25

    x = np.linspace(
        shoe_start[0],
        shoe_start[0] + length,
        nx
    )

    y = np.linspace(
        -width / 2,
        width / 2,
        ny
    )

    X, Y = np.meshgrid(x, y)

    u = (
        X - shoe_start[0]
    ) / length

    # Width
    width_profile = (
        0.84
        + 0.16 * np.sin(np.pi * u)
    )

    Y_shoe = Y * width_profile

    # Sole
    sole_bottom = shoe_start[2]

    sole_thickness = 0.028

    sole_curve = (
        0.006 * np.sin(np.pi * u)
    )

    Z_sole_bottom = (
        sole_bottom
        + sole_curve
    )

    Z_sole_top = (
        Z_sole_bottom
        + sole_thickness
    )

    # Toe rise
    toe_rise = (
        0.035
        * np.clip(
            (u - 0.68) / 0.32,
            0,
            1
        ) ** 2
    )

    # Heel rise
    heel_raise = (
        0.012
        * np.exp(
            -(
                (u - 0.08) / 0.16
            ) ** 2
        )
    )

    # Upper
    upper_height = 0.075

    Z_upper = (
        Z_sole_top
        + upper_height
        + toe_rise
        + heel_raise
    )

    side_factor = (
        1
        - 0.18
        * (
            np.abs(Y) / (width / 2)
        ) ** 2
    )

    Z_upper = (
        Z_sole_top
        + (
            Z_upper - Z_sole_top
        ) * side_factor
    )

    # Sole bottom
    ax.plot_surface(
        X,
        Y_shoe,
        Z_sole_bottom,
        color="black",
        alpha=0.95,
        edgecolor="none"
    )

    # Sole top
    ax.plot_surface(
        X,
        Y_shoe,
        Z_sole_top,
        color="black",
        alpha=0.95,
        edgecolor="none"
    )

    # Upper
    ax.plot_surface(
        X,
        Y_shoe,
        Z_upper,
        color="lightgray",
        alpha=0.97,
        edgecolor="none"
    )

    # Left side
    ax.plot_surface(
        np.vstack([
            X[0, :],
            X[0, :]
        ]),
        np.vstack([
            Y_shoe[0, :],
            Y_shoe[0, :]
        ]),
        np.vstack([
            Z_sole_top[0, :],
            Z_upper[0, :]
        ]),
        color="lightgray",
        alpha=0.97,
        edgecolor="none"
    )

    # Right side
    ax.plot_surface(
        np.vstack([
            X[-1, :],
            X[-1, :]
        ]),
        np.vstack([
            Y_shoe[-1, :],
            Y_shoe[-1, :]
        ]),
        np.vstack([
            Z_sole_top[-1, :],
            Z_upper[-1, :]
        ]),
        color="lightgray",
        alpha=0.97,
        edgecolor="none"
    )

    # Heel wall
    ax.plot_surface(
        np.vstack([
            X[:, 0],
            X[:, 0]
        ]),
        np.vstack([
            Y_shoe[:, 0],
            Y_shoe[:, 0]
        ]),
        np.vstack([
            Z_sole_bottom[:, 0],
            Z_upper[:, 0]
        ]),
        color="lightgray",
        alpha=0.97,
        edgecolor="none"
    )

    # Toe wall
    ax.plot_surface(
        np.vstack([
            X[:, -1],
            X[:, -1]
        ]),
        np.vstack([
            Y_shoe[:, -1],
            Y_shoe[:, -1]
        ]),
        np.vstack([
            Z_sole_bottom[:, -1],
            Z_upper[:, -1]
        ]),
        color="lightgray",
        alpha=0.97,
        edgecolor="none"
    )

    # Outline
    ax.plot(
        x,
        Y_shoe[0, :],
        Z_upper[0, :],
        color="black",
        linewidth=2
    )

    ax.plot(
        x,
        Y_shoe[-1, :],
        Z_upper[-1, :],
        color="black",
        linewidth=2
    )


# ============================================================
# DRAW 5 FSR SENSORS
# ============================================================

def draw_fsr_sensors(ax, ankle_point, angle_deg):

    # Same shoe starting point
    shoe_start = ankle_point + np.array([
        0.015,
        0.0,
        -0.025
    ])

    # Sensor positions
    sensor_positions = [

        # FSR 1 - Heel
        np.array([
            0.045,
            0.0,
            0.005
        ]),

        # FSR 2 - Medial midfoot
        np.array([
            0.115,
            0.045,
            0.005
        ]),

        # FSR 3 - Lateral midfoot
        np.array([
            0.115,
            -0.045,
            0.005
        ]),

        # FSR 4 - Forefoot
        np.array([
            0.205,
            0.045,
            0.008
        ]),

        # FSR 5 - Toe
        np.array([
            0.265,
            0.0,
            0.015
        ])
    ]

    fsr_values = calculate_fsr_values(angle_deg)

    labels = [
        "FSR1",
        "FSR2",
        "FSR3",
        "FSR4",
        "FSR5"
    ]

    for i in range(5):

        position = shoe_start + sensor_positions[i]

        # Sensor marker
        ax.scatter(
            position[0],
            position[1],
            position[2],
            s=80,
            color="red",
            edgecolor="black",
            linewidth=1.2,
            zorder=20
        )

        # Sensor label
        ax.text(
            position[0],
            position[1],
            position[2] + 0.025,
            labels[i],
            fontsize=7,
            fontweight="bold"
        )


# ============================================================
# CALCULATE JOINT POSITIONS
# ============================================================

def calculate_positions(angle_deg):

    angle = np.radians(angle_deg)

    hip = np.array([
        0.0,
        0.0,
        0.0
    ])

    knee = np.array([
        0.0,
        0.0,
        -thigh_length
    ])

    ankle = knee + np.array([
        np.sin(angle) * shin_length,
        0.0,
        -np.cos(angle) * shin_length
    ])

    ankle_point = ankle + np.array([
        0.015,
        0.0,
        -0.055
    ])

    return hip, knee, ankle, ankle_point


# ============================================================
# DRAW COMPLETE MODEL
# ============================================================

def draw_model(ax, angle_deg):

    hip, knee, ankle, ankle_point = calculate_positions(
        angle_deg
    )

    # --------------------------------------------------------
    # THIGH
    # --------------------------------------------------------

    draw_segment(
        ax,
        hip,
        knee,
        thigh_radius,
        "steelblue",
        0.80
    )

    # --------------------------------------------------------
    # SHIN
    # --------------------------------------------------------

    draw_segment(
        ax,
        knee,
        ankle,
        shin_radius,
        "seagreen",
        0.80
    )

    # --------------------------------------------------------
    # THIGH STRAP
    # --------------------------------------------------------

    thigh_strap_center = np.array([
        0.0,
        0.0,
        -0.12
    ])

    draw_ring(
        ax,
        thigh_strap_center,
        radius=0.087,
        height=0.055,
        color="black",
        alpha=0.85
    )

    # --------------------------------------------------------
    # THIGH IMU
    # --------------------------------------------------------

    thigh_imu_position = np.array([
        0.0,
        -0.08,
        -0.22
    ])

    draw_imu(
        ax,
        thigh_imu_position,
        "THIGH IMU"
    )

    # --------------------------------------------------------
    # KNEE SLEEVE
    # --------------------------------------------------------

    draw_knee_sleeve(
        ax,
        knee,
        radius=0.105,
        height=0.20,
        color="dimgray",
        alpha=0.35
    )

    # --------------------------------------------------------
    # SHIN STRAP
    # --------------------------------------------------------

    shin_strap_center = (
        knee
        + 0.65 * (ankle - knee)
    )

    draw_ring(
        ax,
        shin_strap_center,
        radius=0.078,
        height=0.055,
        color="black",
        alpha=0.85
    )

    # --------------------------------------------------------
    # SHIN IMU
    # --------------------------------------------------------

    shin_imu_position = (
        knee
        + 0.35 * (ankle - knee)
    )

    shin_imu_position = (
        shin_imu_position
        + np.array([
            0.0,
            -0.08,
            0.0
        ])
    )

    draw_imu(
        ax,
        shin_imu_position,
        "SHIN IMU"
    )

    # --------------------------------------------------------
    # KNEE JOINT
    # --------------------------------------------------------

    ax.scatter(
        knee[0],
        knee[1] - 0.105,
        knee[2],
        s=260,
        color="black",
        edgecolor="white",
        linewidth=1.5
    )

    # --------------------------------------------------------
    # GONIOMETER
    # --------------------------------------------------------

    draw_goniometer(
        ax,
        knee,
        angle_deg
    )

    # --------------------------------------------------------
    # ANKLE CONNECTOR
    # --------------------------------------------------------

    draw_segment(
        ax,
        ankle,
        ankle_point,
        radius=0.035,
        color="black",
        alpha=0.95
    )

    # --------------------------------------------------------
    # ANKLE POINT
    # --------------------------------------------------------

    ax.scatter(
        ankle_point[0],
        ankle_point[1],
        ankle_point[2],
        s=140,
        color="black"
    )

    # --------------------------------------------------------
    # SHOE CONNECTOR
    # --------------------------------------------------------

    shoe_connector = ankle_point + np.array([
        0.035,
        0.0,
        -0.025
    ])

    draw_segment(
        ax,
        ankle_point,
        shoe_connector,
        radius=0.025,
        color="black",
        alpha=0.95
    )

    ax.scatter(
        shoe_connector[0],
        shoe_connector[1],
        shoe_connector[2],
        s=120,
        color="black"
    )

    # --------------------------------------------------------
    # SHOE
    # --------------------------------------------------------

    draw_shoe(
        ax,
        ankle_point
    )

    # --------------------------------------------------------
    # 5 FSR SENSORS
    # --------------------------------------------------------

    draw_fsr_sensors(
        ax,
        ankle_point,
        angle_deg
    )

    # --------------------------------------------------------
    # PIEZO + THERMAL SENSORS
    # --------------------------------------------------------

    draw_extra_sensors(
        ax,
        knee,
        ankle_point
    )

    # --------------------------------------------------------
    # LABELS
    # --------------------------------------------------------

    ax.text(
        hip[0],
        hip[1],
        hip[2] + 0.03,
        "THIGH",
        fontsize=12
    )

    ax.text(
        knee[0] + 0.10,
        knee[1] + 0.01,
        knee[2] + 0.02,
        "KNEE SLEEVE",
        fontsize=10
    )

    ax.text(
        ankle_point[0] + 0.05,
        ankle_point[1],
        ankle_point[2] + 0.04,
        "ANKLE",
        fontsize=10
    )

    ax.text(
        ankle_point[0] + shoe_length * 0.55,
        0,
        ankle_point[2] - 0.08,
        "SHOE",
        fontsize=10
    )



# ============================================================
# DERIVED GAIT PARAMETERS
# ============================================================

def calculate_gait_parameters(angle_deg):
    """
    Derived demonstration parameters from the current
    manually selected knee angle.

    IMPORTANT:
    These values are synthetic simulation proxies.
    They are NOT clinically validated measurements.
    """

    angle = float(angle_deg)
    rad = np.radians(angle)

    # Angular velocity proxy from shin motion
    angular_velocity = 45.0 * np.sin(rad)

    # Angular acceleration proxy
    angular_acceleration = 20.0 * np.cos(rad)

    # Simple smoothness proxy
    movement_smoothness = (
        100.0
        - min(abs(angular_acceleration) * 1.5, 100.0)
    )

    # FSR-derived pressure features
    fsr = calculate_fsr_values(angle)

    total_pressure = np.sum(fsr)

    medial_lateral_ratio = (
        fsr[1] / max(fsr[2], 1e-6)
    )

    heel_loading_ratio = (
        fsr[0]
        / max(total_pressure, 1e-6)
        * 100.0
    )

    # Stance / swing demonstration proxies
    stance_ratio = (
        60.0
        - 0.15 * angle
    )

    stance_ratio = float(
        np.clip(
            stance_ratio,
            35.0,
            65.0
        )
    )

    swing_ratio = 100.0 - stance_ratio

    return {
        "rom_proxy": angle,
        "angular_velocity": angular_velocity,
        "angular_acceleration": angular_acceleration,
        "movement_smoothness": movement_smoothness,
        "medial_lateral_ratio": medial_lateral_ratio,
        "total_pressure": total_pressure,
        "heel_loading_ratio": heel_loading_ratio,
        "stance_ratio": stance_ratio,
        "swing_ratio": swing_ratio
    }


# ============================================================
# OA RISK ENGINE - DEMONSTRATION
# ============================================================

def calculate_oa_risk(angle_deg):
    """
    Demonstration-only risk engine.

    IMPORTANT:
    The score is a software prototype using synthetic sensor data.
    It is NOT a clinical diagnostic model and the thresholds require
    validation with clinically labelled data before real-world use.
    """

    gait = calculate_gait_parameters(angle_deg)
    fsr = calculate_fsr_values(angle_deg)
    extra = calculate_extra_sensor_values(angle_deg)

    # --------------------------------------------------------
    # 1. Stiffness / ROM proxy
    # Proposal threshold: <105 deg indicates a stiffness marker.
    # --------------------------------------------------------

    if angle_deg < 95:
        rom_component = 40.0
    elif angle_deg < 105:
        rom_component = 25.0
    else:
        rom_component = 0.0

    # --------------------------------------------------------
    # 2. Plantar pressure asymmetry proxy
    # --------------------------------------------------------

    medial = fsr[1]
    lateral = fsr[2]

    pressure_asymmetry = (
        abs(medial - lateral)
        / max((medial + lateral) / 2.0, 1e-6)
        * 100.0
    )

    if pressure_asymmetry > 10.0:
        pressure_component = 30.0
    elif pressure_asymmetry > 6.0:
        pressure_component = 18.0
    else:
        pressure_component = 0.0

    # --------------------------------------------------------
    # 3. Movement smoothness proxy
    # --------------------------------------------------------

    smoothness_component = (
        max(0.0, 80.0 - gait["movement_smoothness"])
        / 80.0
        * 20.0
    )

    # --------------------------------------------------------
    # 4. Acoustic + thermal demonstration contribution
    # --------------------------------------------------------

    acoustic_level = (
        extra["piezo1"] + extra["piezo2"]
    ) / 2.0

    acoustic_component = np.clip(
        (acoustic_level - 0.30) / 0.20 * 5.0,
        0.0,
        5.0
    )

    thermal_component = np.clip(
        (extra["temperature"] - 35.0) / 1.5 * 5.0,
        0.0,
        5.0
    )

    score = (
        rom_component
        + pressure_component
        + smoothness_component
        + acoustic_component
        + thermal_component
    )

    score = float(np.clip(score, 0.0, 100.0))

    if score < 30.0:
        level = "LOW"
    elif score <= 65.0:
        level = "MODERATE"
    else:
        level = "HIGH"

    return {
        "score": score,
        "level": level,
        "rom_component": rom_component,
        "pressure_component": pressure_component,
        "smoothness_component": smoothness_component,
        "acoustic_component": float(acoustic_component),
        "thermal_component": float(thermal_component),
        "pressure_asymmetry": pressure_asymmetry
    }


# ============================================================
# OA RISK PANEL
# ============================================================

def draw_risk_panel(fig, angle_deg):

    r = calculate_oa_risk(angle_deg)

    text = (
        "OA RISK ASSESSMENT  [DEMO]\n"
        f"  Risk Score : {r['score']:5.1f} / 100\n"
        f"  Risk Level : {r['level']}\n\n"
        "  CONTRIBUTIONS\n"
        f"  ROM/Stiffness       : {r['rom_component']:5.1f}\n"
        f"  Pressure Asymmetry  : {r['pressure_component']:5.1f}\n"
        f"  Movement Smoothness : {r['smoothness_component']:5.1f}\n"
        f"  Acoustic Proxy      : {r['acoustic_component']:5.1f}\n"
        f"  Thermal Proxy       : {r['thermal_component']:5.1f}\n\n"
        "  Screening aid only — not a diagnosis."
    )

    fig.text(
        0.018,
        0.455,
        text,
        fontsize=6.8,
        family="monospace",
        verticalalignment="top",
        bbox=dict(
            boxstyle="round,pad=0.35",
            facecolor="white",
            edgecolor="black",
            linewidth=0.8
        )
    )


# ============================================================
# DERIVED GAIT PARAMETER PANEL
# ============================================================

def draw_gait_panel(fig, angle_deg):

    p = calculate_gait_parameters(angle_deg)

    text = (
        "DERIVED GAIT PARAMETERS\n\n"
        f"  Knee ROM Proxy       : {p['rom_proxy']:6.1f} deg\n"
        f"  Angular Velocity     : {p['angular_velocity']:6.2f} deg/s\n"
        f"  Angular Acceleration : {p['angular_acceleration']:6.2f} deg/s2\n"
        f"  Movement Smoothness  : {p['movement_smoothness']:6.1f} %\n\n"
        f"  Medial/Lateral Index : {p['medial_lateral_ratio']:6.2f}\n"
        f"  Total FSR Pressure   : {p['total_pressure']:6.2f} N\n"
        f"  Heel Loading Ratio   : {p['heel_loading_ratio']:6.1f} %\n\n"
        f"  Stance Ratio Proxy   : {p['stance_ratio']:6.1f} %\n"
        f"  Swing Ratio Proxy    : {p['swing_ratio']:6.1f} %\n\n"
        "All derived values are synthetic demo proxies."
    )

    fig.text(
        0.018,
        0.305,
        text,
        fontsize=7.2,
        family="monospace",
        verticalalignment="top"
    )


# ============================================================
# GAIT SIMULATION CONTROL PANEL
# ============================================================

def draw_gait_controls(fig, angle_deg):

    panel_text = (
        "GAIT SIMULATION\n\n"
        f"Knee Angle: {angle_deg:.0f}°"
    )

    fig.text(
        0.205,
        0.305,
        panel_text,
        fontsize=8.0,
        family="monospace",
        verticalalignment="top",
        fontweight="bold"
    )


# ------------------------------------------------------------
# MODE STATE
# ------------------------------------------------------------

movement_mode = "Manual"
animation_running = False
animation = None


def update_mode(label):
    global movement_mode
    movement_mode = label

    # Manual mode returns control to the slider.
    if label == "Manual":
        try:
            angle_slider.eventson = True
        except NameError:
            pass


def start_simulation(event):
    global animation_running

    if movement_mode == "Manual":
        return

    animation_running = True
    if animation is not None:
        animation.event_source.start()


def stop_simulation(event):
    global animation_running

    animation_running = False
    if animation is not None:
        animation.event_source.stop()


def reset_simulation(event):
    global animation_running

    animation_running = False

    if animation is not None:
        animation.event_source.stop()

    mode_radio.set_active(0)
    angle_slider.set_val(knee_angle_deg)


# ============================================================
# CREATE FIGURE
# ============================================================

fig = plt.figure(
    figsize=(14, 10)
)

ax = fig.add_axes(
    [
        0.33,
        0.17,
        0.63,
        0.76
    ],
    projection="3d"
)


# ============================================================
# INITIAL MODEL
# ============================================================

draw_model(
    ax,
    knee_angle_deg
)


# ============================================================
# INITIAL SENSOR DATA
# ============================================================

draw_sensor_panel(
    fig,
    knee_angle_deg
)

draw_gait_panel(
    fig,
    knee_angle_deg
)

draw_risk_panel(
    fig,
    knee_angle_deg
)

draw_gait_controls(
    fig,
    knee_angle_deg
)

# ============================================================
# AXES SETTINGS
# ============================================================

ax.set_xlim(
    -0.25,
    0.75
)

ax.set_ylim(
    -0.35,
    0.25
)

ax.set_zlim(
    -1.10,
    0.15
)

ax.set_box_aspect(
    (1.0, 0.55, 1.4)
)

ax.set_xlabel("X")
ax.set_ylabel("Y")
ax.set_zlabel("Z")

ax.view_init(
    elev=12,
    azim=-65
)

ax.set_title(
    "OsteoSense - Multi-Sensor OA Screening Simulation",
    fontsize=14,
    pad=18
)


# ============================================================
# SLIDER
# ============================================================

slider_ax = fig.add_axes([
    0.34,
    0.055,
    0.57,
    0.028
])

angle_slider = Slider(
    slider_ax,
    "Knee Angle",
    0,
    120,
    valinit=knee_angle_deg,
    valstep=1
)

# ------------------------------------------------------------
# GAIT MODE SELECTOR
# ------------------------------------------------------------

mode_ax = fig.add_axes([
    0.205,
    0.185,
    0.105,
    0.095
])

mode_radio = RadioButtons(
    mode_ax,
    ("Manual", "Walking", "Sit-to-Stand"),
    active=0
)

for label in mode_radio.labels:
    label.set_fontsize(7.0)

mode_ax.set_title(
    "Movement Mode",
    fontsize=7.0,
    loc="left",
    pad=2
)


# ------------------------------------------------------------
# START / STOP / RESET
# ------------------------------------------------------------

start_ax = fig.add_axes([
    0.205,
    0.145,
    0.060,
    0.026
])

stop_ax = fig.add_axes([
    0.270,
    0.145,
    0.060,
    0.026
])

reset_ax = fig.add_axes([
    0.205,
    0.112,
    0.125,
    0.026
])

start_button = Button(start_ax, "Start")
stop_button = Button(stop_ax, "Stop")
reset_button = Button(reset_ax, "Reset")

mode_radio.on_clicked(update_mode)
start_button.on_clicked(start_simulation)
stop_button.on_clicked(stop_simulation)
reset_button.on_clicked(reset_simulation)


# ============================================================
# AUTOMATIC GAIT SIMULATION
# ============================================================

simulation_frame = 0


def simulation_step(frame):

    global simulation_frame

    if movement_mode == "Walking":
        # Smooth knee motion representing one simplified gait cycle.
        # Range: approximately 15° to 55°.
        angle = 35.0 + 20.0 * np.sin(
            2.0 * np.pi * frame / 80.0
        )

    elif movement_mode == "Sit-to-Stand":
        # Smooth transition from a flexed sitting position
        # toward standing, then repeat.
        phase = (frame % 100) / 100.0

        if phase < 0.55:
            t = phase / 0.55
            angle = 90.0 - 70.0 * (3*t*t - 2*t*t*t)
        else:
            t = (phase - 0.55) / 0.45
            angle = 20.0 + 70.0 * (3*t*t - 2*t*t*t)

    else:
        return

    angle_slider.set_val(float(np.clip(angle, 0.0, 120.0)))


# ============================================================
# SLIDER UPDATE
# ============================================================

def update(val):

    angle = angle_slider.val

    # Clear model
    ax.clear()

    # Redraw everything
    draw_model(
        ax,
        angle
    )

    # Restore axes
    ax.set_xlim(
        -0.25,
        0.75
    )

    ax.set_ylim(
        -0.35,
        0.25
    )

    ax.set_zlim(
        -1.10,
        0.15
    )

    ax.set_box_aspect(
        (1.0, 0.55, 1.4)
    )

    ax.set_xlabel("X")
    ax.set_ylabel("Y")
    ax.set_zlabel("Z")

    ax.view_init(
        elev=12,
        azim=-65
    )

    ax.set_title(
        "OsteoSense - Multi-Sensor OA Screening Simulation",
        fontsize=14,
        pad=18
    )

    # Remove only the dynamic sensor/gait text panels.
    # Keep the GAIT SIMULATION control panel and widget controls.
    for text_obj in fig.texts[:]:
        text_obj.remove()

    # Re-add the fixed control-panel title/value.
    draw_gait_controls(
        fig,
        angle
    )

    # Update sensor values
    draw_sensor_panel(
        fig,
        angle
    )

    draw_gait_panel(
        fig,
        angle
    )

    draw_risk_panel(
        fig,
        angle
    )

    fig.canvas.draw_idle()


angle_slider.on_changed(update)

# ------------------------------------------------------------
# ANIMATION TIMER
# ------------------------------------------------------------

animation = FuncAnimation(
    fig,
    simulation_step,
    interval=50,
    blit=False,
    cache_frame_data=False
)

animation.event_source.stop()



# ============================================================
# SHOW
# ============================================================

plt.show()