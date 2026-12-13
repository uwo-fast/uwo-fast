"""SUBLIME concept rendering: a benchtop open-source freeze dryer.

The defining feature is the round vacuum chamber behind a thick acrylic
viewport, with shelves of vials lit from inside. The refrigeration and vacuum
hardware is implied by the body and a vent strip, not modelled. Dimensions are
a plausible benchtop unit, not the project's design.
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import studio as s  # noqa: E402

W, D, H, FOOT = 0.62, 0.52, 0.50, 0.02
FRONT = D / 2
CHAMBER = (-0.10, 0.29)  # x, z of the chamber axis
R = 0.165                # chamber bore radius
AZIMUTH = -32


def build():
    m = s.materials()
    zc = FOOT + H / 2
    body = s.box((W, D, H), (0, 0, zc), m["powder"], bevel=0.012)
    fascia = s.box((W - 0.004, 0.014, H - 0.004), (0, FRONT + 0.007, zc), m["stainless"], bevel=0.004)

    # The chamber bore, cut through the fascia and into the body.
    x, z = CHAMBER
    for target in (body, fascia):
        cutter = s.cylinder(R, 0.9, (x, FRONT - 0.3, z), rotation=(math.pi / 2, 0, 0), bevel=0)
        s.cut(target, cutter)

    # Chamber liner and back wall in machined steel.
    liner = s.cylinder(R, 0.32, (x, FRONT - 0.16, z), m["machined"], bevel=0,
                       rotation=(math.pi / 2, 0, 0))
    s.cut(liner, s.cylinder(R - 0.006, 0.31, (x, FRONT - 0.15, z), rotation=(math.pi / 2, 0, 0), bevel=0))

    # Three shelves of vials.
    for i, dz in enumerate((-0.085, 0.0, 0.085)):
        zs = z + dz - 0.03
        half = math.sqrt(R ** 2 - (dz - 0.03) ** 2) - 0.012
        s.box((2 * half, 0.24, 0.006), (x, FRONT - 0.15, zs), m["machined"], bevel=0.001)
        count = int(2 * half / 0.034)
        for j in range(count):
            vx = x - half + 0.02 + j * 0.034
            for vy in (FRONT - 0.09, FRONT - 0.16, FRONT - 0.23):
                s.cylinder(0.011, 0.038, (vx, vy, zs + 0.022), m["vial_glass"], bevel=0.001, vertices=32)
                s.cylinder(0.0125, 0.008, (vx, vy, zs + 0.044), m["polymer"], bevel=0.001, vertices=32)

    # Internal lamp: the one place light is let in on purpose.
    s.area_light("chamber_lamp", (x, FRONT - 0.05, z + 0.12), (x, FRONT - 0.2, z - 0.1),
                 s.PALETTE["neutral_light"], energy=18, size=0.12, size_y=0.05)

    # Door: flange ring, thick acrylic viewport, hinge and clamp.
    yd = FRONT + 0.03
    s.torus(R + 0.012, 0.016, (x, yd, z), m["machined"], rotation=(math.pi / 2, 0, 0))
    s.cylinder(R + 0.004, 0.028, (x, yd, z), m["pane"], bevel=0.003, rotation=(math.pi / 2, 0, 0))
    s.box((0.03, 0.05, 0.11), (x - R - 0.04, FRONT + 0.03, z), m["anodized"], bevel=0.004)
    s.cylinder(0.008, 0.13, (x - R - 0.04, FRONT + 0.03, z), m["machined"], bevel=0.001)
    s.box((0.03, 0.04, 0.05), (x + R + 0.035, FRONT + 0.025, z), m["anodized"], bevel=0.004)
    s.cylinder(0.022, 0.035, (x + R + 0.035, FRONT + 0.06, z), m["polymer"], bevel=0.003,
               rotation=(math.pi / 2, 0, 0))

    # Controls on the right: one dark screen, one knob, one indicator.
    xr = 0.205
    s.box((0.13, 0.008, 0.085), (xr, FRONT + 0.016, 0.38), m["screen"], bevel=0.003)
    s.cylinder(0.022, 0.025, (xr, FRONT + 0.026, 0.25), m["machined"], bevel=0.003,
               rotation=(math.pi / 2, 0, 0))
    s.cylinder(0.004, 0.006, (xr + 0.055, FRONT + 0.016, 0.25), m["indicator"], bevel=0,
               rotation=(math.pi / 2, 0, 0))

    # Vent strip low on the right: the refrigeration lives behind it.
    for k in range(6):
        s.box((0.15, 0.006, 0.006), (xr, FRONT + 0.012, 0.06 + k * 0.014), m["rubber"], bevel=0.001)

    # Vacuum port on top, towards the back.
    s.cylinder(0.028, 0.03, (0.12, -0.12, FOOT + H + 0.015), m["machined"], bevel=0.002)
    s.cylinder(0.038, 0.008, (0.12, -0.12, FOOT + H + 0.032), m["machined"], bevel=0.002)

    for fx in (-W / 2 + 0.05, W / 2 - 0.05):
        for fy in (-D / 2 + 0.05, D / 2 - 0.05):
            s.cylinder(0.02, FOOT, (fx, fy, FOOT / 2), m["rubber"], bevel=0.002)


def main():
    out = s.output_path("sublime-concept.png")
    preview = "preview" in sys.argv
    s.reset()
    build()
    s.studio(subject_height=H + FOOT, subject_width=W, azimuth_deg=AZIMUTH)
    s.camera(target=(0, 0, 0.27), distance=3.6, height=0.95, azimuth_deg=AZIMUTH)
    if preview:
        s.render(out, width=900, height=525, samples=48)
    else:
        s.render(out)


main()
