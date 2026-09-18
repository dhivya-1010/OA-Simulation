import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle

fig, ax = plt.subplots(figsize=(7, 10))

# Thigh
thigh = Rectangle(
    (0.35, 5.0),
    1.3,
    3.2,
    linewidth=2,
    edgecolor="black",
    facecolor="lightgray"
)

ax.add_patch(thigh)

# Thigh strap
thigh_strap = Rectangle(
    (0.2, 7.2),
    1.6,
    0.35,
    linewidth=2,
    edgecolor="black",
    facecolor="dimgray"
)

ax.add_patch(thigh_strap)

# Label
ax.text(
    1.0,
    6.5,
    "THIGH",
    ha="center",
    va="center",
    fontsize=14
)

ax.set_xlim(0, 2)
ax.set_ylim(4.5, 8.5)

ax.set_aspect("equal")
ax.axis("off")

plt.title("Smart Knee Wearable - V2")
plt.show()