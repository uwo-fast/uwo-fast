"""QUACK concept rendering: an automated duckweed cultivation rack.

Three shallow trays on a black aluminium-extrusion rack, their water surfaces
covered in floating duckweed fronds and lit from slim LED bars above. A linear
harvesting gantry rides over the middle tray, its head left in shadow. The
reservoir and fluid handling sit in a closed bay below. Dimensions are
plausible, not the project's design.
"""

import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import studio as s  # noqa: E402

W, D, H = 0.92, 0.56, 1.36
POST = 0.03
BAY = 0.34
TIERS = (0.48, 0.80, 1.12)
TRAY_W, TRAY_D, TRAY_H = W - 0.12, D - 0.12, 0.05


def duckweed(z, mat, rng, count=4800):
    """Fronds as one mesh: small flat ovals, clumped, covering most of the surface."""
    verts, faces = [], []
    clumps = [(rng.uniform(-TRAY_W / 2, TRAY_W / 2), rng.uniform(-TRAY_D / 2, TRAY_D / 2))
              for _ in range(140)]
    for _ in range(count):
        cx, cy = rng.choice(clumps)
        x = max(-TRAY_W / 2 + 0.01, min(TRAY_W / 2 - 0.01, cx + rng.gauss(0, 0.045)))
        y = max(-TRAY_D / 2 + 0.01, min(TRAY_D / 2 - 0.01, cy + rng.gauss(0, 0.045)))
        r, a = rng.uniform(0.0045, 0.0075), rng.uniform(0, math.pi)
        base = len(verts)
        verts.append((x, y, z + rng.uniform(0, 0.0015)))
        for k in range(8):
            t = 2 * math.pi * k / 8
            px, py = r * math.cos(t), r * 0.7 * math.sin(t)
            verts.append((x + px * math.cos(a) - py * math.sin(a),
                          y + px * math.sin(a) + py * math.cos(a), z))
        faces += [(base, base + 1 + k, base + 1 + (k + 1) % 8) for k in range(8)]
    mesh = s.bpy.data.meshes.new("duckweed")
    mesh.from_pydata(verts, [], faces)
    obj = s.bpy.data.objects.new("duckweed", mesh)
    s.bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)


def build(m):
    rng = random.Random(3)
    frond = s.material("frond", "#5E9E3A", roughness=0.4)
    water = s.material("water", "#0B1410", roughness=0.05, **{"Specular IOR Level": 0.6})
    acrylic = s.material("acrylic", "#FFFFFF", roughness=0.08, **{"Transmission Weight": 1.0, "IOR": 1.05})

    for x in (-W / 2 + POST / 2, W / 2 - POST / 2):
        for y in (-D / 2 + POST / 2, D / 2 - POST / 2):
            s.box((POST, POST, H), (x, y, H / 2), m["anodized"], bevel=0.002)
    for z in (0.02, BAY) + tuple(t - 0.03 for t in TIERS) + (H - 0.015,):
        for y in (-D / 2 + POST / 2, D / 2 - POST / 2):
            s.box((W, POST, POST), (0, y, z), m["anodized"], bevel=0.002)
        for x in (-W / 2 + POST / 2, W / 2 - POST / 2):
            s.box((POST, D, POST), (x, 0, z), m["anodized"], bevel=0.002)

    # Closed reservoir bay.
    s.box((W - 2 * POST, D - 2 * POST, BAY - 0.04), (0, 0, BAY / 2), m["powder"], bevel=0.004)
    s.cylinder(0.005, 0.006, (W / 2 - 0.09, D / 2 - POST + 0.002, BAY - 0.06), m["indicator"], bevel=0,
               rotation=(math.pi / 2, 0, 0))

    for zt in TIERS:
        # A shallow clear tray, water inside, fronds on the surface.
        tray = s.box((TRAY_W, TRAY_D, TRAY_H), (0, 0, zt), acrylic, bevel=0.003)
        s.cut(tray, s.box((TRAY_W - 0.012, TRAY_D - 0.012, TRAY_H), (0, 0, zt + 0.006), bevel=0))
        s.box((TRAY_W - 0.014, TRAY_D - 0.014, TRAY_H * 0.6), (0, 0, zt - TRAY_H * 0.1), water, bevel=0)
        duckweed(zt + TRAY_H * 0.2 + 0.0005, frond, rng)
        # Slim LED bar above each tray, and the soft light it gives the surface.
        led_z = zt + 0.25
        s.box((TRAY_W - 0.04, 0.05, 0.012), (0, 0, led_z), m["anodized"], bevel=0.002)
        glow = s.material(f"led_{zt}", "#000000", **{"Emission Color": s.PALETTE["neutral_light"],
                                                      "Emission Strength": 9.0})
        s.box((TRAY_W - 0.06, 0.04, 0.003), (0, 0, led_z - 0.0075), glow, bevel=0)
        s.area_light(f"grow_{zt}", (0, 0, led_z - 0.02), (0, 0, zt), s.PALETTE["neutral_light"],
                     energy=16, size=TRAY_W - 0.08, size_y=0.2)

    # Harvesting gantry over the middle tray: two rails along x, a carriage
    # across them, and a head kept in shadow.
    zg = TIERS[1] + 0.13
    for y in (-TRAY_D / 2 - 0.005, TRAY_D / 2 + 0.005):
        s.box((W - 2 * POST, 0.02, 0.02), (0, y, zg), m["machined"], bevel=0.002)
    s.box((0.05, TRAY_D + 0.06, 0.03), (0.12, 0, zg + 0.012), m["anodized"], bevel=0.003)
    s.box((0.06, 0.07, 0.07), (0.12, 0.02, zg - 0.03), m["powder"], bevel=0.006)


s.shoot(build, width=W, height=H, apparent_width=W * 0.85 + D * 0.53,
        default_out="quack-concept.png", fill_h=0.75, elevation_deg=16, exposure=0.4)
