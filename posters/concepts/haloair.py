"""HaloAir concept rendering: a compact closed-loop air-treatment instrument.

A charcoal tabletop enclosure with rounded corners, a perforated front grille,
outlet slots on top, and a narrow window onto a removable liquid cartridge.
One status light. No vapour, readings or room are shown. Dimensions are
plausible, not the project's design.
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import studio as s  # noqa: E402

W, D, H = 0.30, 0.24, 0.36
FOOT = 0.008
FRONT = D / 2


def build(m):
    liquid = s.material("liquid", "#E4DEEB", roughness=0.02, **{"Transmission Weight": 1.0, "IOR": 1.43})
    zc = FOOT + H / 2
    body = s.box((W, D, H), (0, 0, zc), m["powder"], bevel=0.022)

    # Perforated grille: a recessed panel with a grid of dark holes.
    gw, gh, gz = W - 0.07, 0.17, FOOT + H - 0.115
    s.cut(body, s.box((gw, 0.02, gh), (0, FRONT, gz), bevel=0))
    s.box((gw, 0.004, gh), (0, FRONT - 0.008, gz), m["stainless"], bevel=0.002)
    hole = s.material("hole", "#000000", roughness=1.0, **{"Specular IOR Level": 0.0})
    cols, rows = 11, 8
    for i in range(cols):
        for j in range(rows):
            x = -gw / 2 + 0.017 + i * (gw - 0.034) / (cols - 1)
            z = gz - gh / 2 + 0.017 + j * (gh - 0.034) / (rows - 1)
            s.cylinder(0.0045, 0.002, (x, FRONT - 0.0055, z), hole, bevel=0, vertices=24,
                       rotation=(math.pi / 2, 0, 0))

    # Cartridge window, low left: a slot with a pane, the cartridge lit behind it.
    wx, wz, ww, wh = -W / 2 + 0.065, FOOT + 0.105, 0.04, 0.13
    s.cut(body, s.box((ww, 0.06, wh), (wx, FRONT - 0.02, wz), bevel=0))
    s.box((ww, 0.004, wh), (wx, FRONT - 0.004, wz), m["pane"], bevel=0.002)
    s.cylinder(0.016, 0.12, (wx, FRONT - 0.03, wz), m["vial_glass"], bevel=0.002, vertices=48)
    s.cylinder(0.0145, 0.075, (wx, FRONT - 0.03, wz - 0.02), liquid, bevel=0.001, vertices=48)
    s.cylinder(0.017, 0.012, (wx, FRONT - 0.03, wz + 0.064), m["polymer"], bevel=0.002, vertices=48)
    # Inside the window pocket (it spans wz +/- wh/2), above and in front of the cartridge.
    s.area_light("cartridge_lamp", (wx, FRONT - 0.012, wz + 0.055), (wx, FRONT - 0.03, wz - 0.03),
                 s.PALETTE["neutral_light"], energy=1.2, size=0.025, size_y=0.01)

    # Status light and a single recessed button, right of the window.
    s.cylinder(0.003, 0.004, (W / 2 - 0.05, FRONT + 0.001, FOOT + 0.13), m["indicator"], bevel=0,
               rotation=(math.pi / 2, 0, 0))
    s.cylinder(0.011, 0.006, (W / 2 - 0.05, FRONT + 0.001, FOOT + 0.09), m["machined"], bevel=0.0015,
               rotation=(math.pi / 2, 0, 0))

    # Outlet slots on top.
    for k in range(6):
        s.box((W - 0.1, 0.006, 0.003), (0, -0.05 + k * 0.016, FOOT + H + 0.0005), m["rubber"], bevel=0)

    for fx in (-W / 2 + 0.035, W / 2 - 0.035):
        for fy in (-D / 2 + 0.035, D / 2 - 0.035):
            s.cylinder(0.012, FOOT, (fx, fy, FOOT / 2), m["rubber"], bevel=0.001)


s.shoot(build, width=W, height=H + FOOT, apparent_width=W * 0.85 + D * 0.53,
        default_out="haloair-concept.png", fill_h=0.62, exposure=0.4)
