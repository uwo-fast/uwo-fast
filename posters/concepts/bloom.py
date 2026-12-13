"""BLOOM concept rendering: a modular mushroom fruiting chamber.

A compact stainless cabinet with a gasketed glass door. Inside, standard
baking-sheet trays hold colonised substrate blocks with oyster mushrooms and
lion's mane fruiting from them. Humidification and filtered ventilation are
implied by a small top module and a side filter housing, not modelled in
detail. Dimensions are plausible, not the project's design.
"""

import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import studio as s  # noqa: E402

W, D, H = 0.56, 0.50, 1.02
FOOT = 0.03
TRAYS = (0.24, 0.44, 0.64, 0.84)


def oyster(x, y, z, scale, cap, rng):
    """A cluster fruiting from the block's front face: overlapping fan-shaped
    caps, each tipped outwards and slightly up, larger ones lower down."""
    for i in range(rng.randint(7, 9)):
        size = scale * rng.uniform(0.45, 0.8) * (1.1 - 0.06 * i)
        cx = x + rng.uniform(-0.5, 0.5) * scale
        cz = z + rng.uniform(0.0, 0.9) * scale
        s.bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=32, ring_count=16,
                                              location=(cx, y + 0.012 + size * 0.7, cz))
        c = s.bpy.context.object
        # A shallow fan: wide, deep towards the viewer, thin.
        c.scale = (size, size * 0.8, size * 0.16)
        c.rotation_euler = (math.radians(rng.uniform(8, 24)), math.radians(rng.uniform(-12, 12)),
                            math.radians(rng.uniform(-25, 25)))
        s.bpy.ops.object.shade_smooth()
        c.data.materials.append(cap)


def lions_mane(x, y, z, scale, mat):
    s.bpy.ops.mesh.primitive_ico_sphere_add(radius=1, subdivisions=4, location=(x, y, z + scale * 0.7))
    b = s.bpy.context.object
    b.scale = (scale, scale * 0.9, scale * 0.8)
    disp = b.modifiers.new("shag", "DISPLACE")
    tex = s.bpy.data.textures.new("shag", "CLOUDS")
    tex.noise_scale = 0.12
    disp.texture = tex
    disp.strength = scale * 0.25
    s.bpy.ops.object.shade_smooth()
    b.data.materials.append(mat)


def build(m):
    rng = random.Random(11)
    substrate = s.material("substrate", "#4A3C2F", roughness=1.0)
    cap = s.material("oyster", "#C9BBA6", roughness=0.7)
    mane = s.material("mane", "#E6DFD2", roughness=0.85)

    zc = FOOT + H / 2
    body = s.box((W, D, H), (0, 0, zc), m["stainless"], bevel=0.01)
    door_w, door_h = W - 0.07, H - 0.12
    # The growing cavity, open at the front behind the door.
    s.cut(body, s.box((door_w, D - 0.04, door_h), (0, 0.04, zc - 0.01), bevel=0))
    # Dark structural frame around the door opening.
    frame = s.box((door_w + 0.04, 0.012, door_h + 0.04), (0, D / 2 + 0.006, zc - 0.01), m["powder"], bevel=0.006)
    s.cut(frame, s.box((door_w, 0.1, door_h), (0, D / 2, zc - 0.01), bevel=0))

    for zt in TRAYS:
        z = FOOT + zt
        # A baking sheet: a thin pan with a raised rim.
        s.box((door_w - 0.04, D - 0.16, 0.004), (0, 0, z), m["stainless"], bevel=0.001)
        for y in (-(D - 0.16) / 2, (D - 0.16) / 2):
            s.box((door_w - 0.04, 0.004, 0.018), (0, y, z + 0.009), m["stainless"], bevel=0.001)
        for xb in (-0.12, 0.12):
            s.box((0.17, 0.2, 0.08), (xb, 0.0, z + 0.042), substrate, bevel=0.012)
            if zt in (0.44, 0.84) and xb > 0:
                lions_mane(xb, 0.05, z + 0.08, 0.05, mane)
            else:
                oyster(xb, 0.1, z + 0.03, 0.075, cap, rng)

    # A soft light under each shelf, so every tray of fruiting blocks reads.
    for zt in TRAYS:
        s.area_light(f"tray_lamp_{zt}", (0, 0.2, FOOT + zt + 0.16), (0, 0.06, FOOT + zt + 0.03),
                     s.PALETTE["neutral_light"], energy=7, size=door_w - 0.1, size_y=0.12)

    # Gasketed door: a glass pane in a rubber seal, with hinges and a latch.
    s.box((door_w, 0.012, door_h), (0, D / 2 + 0.02, zc - 0.01), m["pane"], bevel=0.003)
    for dx, sx, dz, sz in ((0, door_w + 0.012, door_h / 2, 0.012), (0, door_w + 0.012, -door_h / 2, 0.012),
                           (door_w / 2, 0.012, 0, door_h), (-door_w / 2, 0.012, 0, door_h)):
        s.box((sx, 0.016, sz), (dx, D / 2 + 0.02, zc - 0.01 + dz), m["rubber"], bevel=0.003)
    for dz in (-0.3, 0.3):
        s.box((0.02, 0.03, 0.07), (-W / 2 + 0.02, D / 2 + 0.02, zc + dz), m["anodized"], bevel=0.003)
    s.box((0.025, 0.04, 0.12), (W / 2 - 0.03, D / 2 + 0.04, zc), m["machined"], bevel=0.004)

    # Humidifier module on top and a filter housing on the far side, in shadow.
    s.box((0.2, 0.16, 0.045), (-0.08, -0.1, FOOT + H + 0.0225), m["powder"], bevel=0.008)
    s.cylinder(0.08, 0.05, (W / 2 + 0.025, -0.05, FOOT + H * 0.7), m["anodized"], bevel=0.004,
               rotation=(0, math.pi / 2, 0))
    s.cylinder(0.005, 0.006, (W / 2 - 0.03, D / 2 + 0.008, FOOT + H - 0.04), m["indicator"], bevel=0,
               rotation=(math.pi / 2, 0, 0))

    for fx in (-W / 2 + 0.05, W / 2 - 0.05):
        for fy in (-D / 2 + 0.05, D / 2 - 0.05):
            s.cylinder(0.022, FOOT, (fx, fy, FOOT / 2), m["rubber"], bevel=0.002)


s.shoot(build, width=W, height=H + FOOT + 0.05, apparent_width=W * 0.85 + D * 0.53,
        default_out="bloom-concept.png", fill_h=0.72, exposure=0.4)
