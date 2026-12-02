"""Magic Water concept rendering: a two-piece HOCl generator family.

A clear jar of salt water under a charcoal electrolysis lid, its two electrodes
faintly visible through the glass, beside a slim handheld immersion pen in the
same finish. No bubbles, glow or loose boards. Dimensions are plausible, not
the project's design.
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import studio as s  # noqa: E402

JAR_R, JAR_H = 0.048, 0.11
JX = -0.045           # jar centre x
PEN_R, PEN_L = 0.011, 0.155


def build(m):
    water = s.material("water", "#FFFFFF", roughness=0.0, **{"Transmission Weight": 1.0, "IOR": 1.33})

    # Jar: a glass cylinder hollowed out, water inside.
    jar = s.cylinder(JAR_R, JAR_H, (JX, 0, JAR_H / 2), m["vial_glass"], bevel=0.003, vertices=96)
    s.cut(jar, s.cylinder(JAR_R - 0.003, JAR_H, (JX, 0, JAR_H / 2 + 0.003), bevel=0, vertices=96))
    s.cylinder(JAR_R - 0.0032, JAR_H * 0.72, (JX, 0, 0.003 + JAR_H * 0.36), water, bevel=0.001, vertices=96)

    # Electrolysis lid: charcoal body, a machined ring, one status light.
    zl = JAR_H + 0.016
    s.cylinder(JAR_R + 0.004, 0.032, (JX, 0, zl), m["anodized"], bevel=0.004, vertices=96)
    s.cylinder(JAR_R + 0.0045, 0.003, (JX, 0, zl - 0.012), m["machined"], bevel=0.0005, vertices=96)
    s.cylinder(0.0028, 0.002, (JX, 0, zl + 0.0165), m["indicator"], bevel=0, vertices=24)
    # Two electrode plates hanging from the lid into the water.
    for dx in (-0.012, 0.012):
        s.box((0.003, 0.022, 0.075), (JX + dx, 0, JAR_H - 0.045), m["machined"], bevel=0.0005)

    # Handheld pen lying beside the jar, angled towards the camera.
    a = math.radians(-35)
    px, py = 0.075, 0.03
    s.cylinder(PEN_R, PEN_L, (px, py, PEN_R), m["polymer"], bevel=0.003,
               rotation=(0, math.pi / 2, a), vertices=64)
    tip = (px - (PEN_L / 2 + 0.008) * math.cos(a), py - (PEN_L / 2 + 0.008) * math.sin(a), PEN_R)
    s.cylinder(PEN_R * 0.55, 0.018, tip, m["machined"], bevel=0.002, rotation=(0, math.pi / 2, a), vertices=48)
    s.cylinder(PEN_R + 0.0003, 0.002, (px - 0.035 * math.cos(a), py - 0.035 * math.sin(a), PEN_R),
               m["machined"], bevel=0, rotation=(0, math.pi / 2, a), vertices=64)
    s.cylinder(0.0035, 0.002, (px + 0.02 * math.cos(a), py + 0.02 * math.sin(a), 2 * PEN_R),
               m["machined"], bevel=0.0005, vertices=32)


s.shoot(build, width=0.26, height=JAR_H + 0.035, apparent_width=0.26,
        default_out="magic-water-concept.png", fill_w=0.5, fill_h=0.5, elevation_deg=5, exposure=0.3,
        upscale=2.5)
