"""SPROUT concept rendering: an open-source plant growth chamber.

A tall cabinet on black aluminium extrusion with tinted double doors. Two
growing tiers of leafy plants sit under slim LED bars; the fluid handling and
controls are hidden in a closed bay below. Dimensions are plausible, not the
project's design.
"""

import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import studio as s  # noqa: E402

W, D, H = 0.72, 0.62, 1.62
POST = 0.03
BAY = 0.42            # height of the closed equipment bay
TIERS = (0.50, 1.02)  # tray heights


def plant(x, y, z, size, mat, rng):
    """A leafy rosette: flattened ellipsoid leaves fanned around a centre."""
    leaves = rng.randint(7, 10)
    for i in range(leaves):
        a = 2 * math.pi * i / leaves + rng.uniform(-0.2, 0.2)
        tilt = rng.uniform(0.35, 0.75)
        r = size * rng.uniform(0.35, 0.5)
        s.bpy.ops.mesh.primitive_uv_sphere_add(
            radius=1, segments=16, ring_count=10,
            location=(x + r * math.cos(a), y + r * math.sin(a), z + size * 0.35))
        leaf = s.bpy.context.object
        leaf.scale = (size * 0.42, size * 0.24, size * 0.06)
        leaf.rotation_euler = (0, -tilt, a)
        s.bpy.ops.object.shade_smooth()
        leaf.data.materials.append(mat)


def build(m):
    rng = random.Random(7)
    leaf = s.material("leaf", "#3F7A2E", roughness=0.55)
    leaf_dark = s.material("leaf_dark", "#2F6324", roughness=0.6)
    tray = s.material("tray", "#15121A", roughness=0.6)

    # Extrusion frame: four posts and top/bottom/tier rails.
    for x in (-W / 2 + POST / 2, W / 2 - POST / 2):
        for y in (-D / 2 + POST / 2, D / 2 - POST / 2):
            s.box((POST, POST, H), (x, y, H / 2), m["anodized"], bevel=0.002)
    for z in (0.02, BAY, H - 0.02):
        for y in (-D / 2 + POST / 2, D / 2 - POST / 2):
            s.box((W, POST, POST), (0, y, z), m["anodized"], bevel=0.002)

    # Closed panels: back, sides, top, and the equipment bay front.
    s.box((W - 0.01, 0.008, H - 0.02), (0, -D / 2 + 0.004, H / 2), m["powder"], bevel=0.002)
    for x in (-W / 2 + 0.004, W / 2 - 0.004):
        s.box((0.008, D - 0.01, H - 0.02), (x, 0, H / 2), m["powder"], bevel=0.002)
    s.box((W, D, 0.01), (0, 0, H - 0.005), m["powder"], bevel=0.002)
    s.box((W - 2 * POST, 0.01, BAY - 0.04), (0, D / 2 - 0.005, BAY / 2 + 0.01), m["powder"], bevel=0.002)
    for k in range(5):
        s.box((0.22, 0.004, 0.006), (0.12, D / 2 + 0.001, 0.08 + k * 0.016), m["rubber"], bevel=0.001)
    s.cylinder(0.005, 0.006, (-0.24, D / 2 + 0.002, 0.30), m["indicator"], bevel=0, rotation=(math.pi / 2, 0, 0))

    # Two growing tiers: a tray, a grid of plants, and an LED bar above.
    for zt in TIERS:
        s.box((W - 2 * POST - 0.02, D - 0.12, 0.05), (0, -0.01, zt), tray, bevel=0.004)
        for ix in range(4):
            for iy in range(2):
                x = -0.24 + ix * 0.16 + rng.uniform(-0.015, 0.015)
                y = -0.12 + iy * 0.19 + rng.uniform(-0.015, 0.015)
                plant(x, y, zt + 0.025, rng.uniform(0.09, 0.115), leaf if (ix + iy) % 2 else leaf_dark, rng)
        led_z = zt + 0.40
        # The LED bars glow but are too thin to light the canopy, so a soft
        # area light under them does: the tiers are the lit feature.
        s.area_light(f"grow_{zt}", (0, -0.03, led_z - 0.03), (0, -0.03, zt), s.PALETTE["neutral_light"],
                     energy=36, size=W - 0.12, size_y=0.3)
        for y in (-0.12, 0.05):
            s.box((W - 2 * POST - 0.06, 0.03, 0.012), (0, y, led_z), m["anodized"], bevel=0.002)
            glow = s.material("led", "#000000", **{"Emission Color": s.PALETTE["neutral_light"],
                                                   "Emission Strength": 9.0})
            s.box((W - 2 * POST - 0.08, 0.022, 0.003), (0, y, led_z - 0.0075), glow, bevel=0)

    # Double doors over the growing tiers: tinted panes with slim frames and handles.
    door_h, door_z = H - BAY - 0.05, BAY + (H - BAY) / 2
    for side in (-1, 1):
        xc = side * (W / 4 - 0.004)
        s.box((W / 2 - 0.016, 0.012, door_h), (xc, D / 2 + 0.008, door_z), m["pane"], bevel=0.002)
        for dz in (-door_h / 2, door_h / 2):
            s.box((W / 2 - 0.016, 0.016, 0.02), (xc, D / 2 + 0.008, door_z + dz), m["anodized"], bevel=0.002)
        s.box((0.012, 0.03, 0.22), (side * 0.03, D / 2 + 0.03, door_z), m["machined"], bevel=0.003)


s.shoot(build, width=W, height=H, apparent_width=W * 0.85 + D * 0.53,
        default_out="sprout-concept.png", fill_h=0.78, exposure=0.5)
