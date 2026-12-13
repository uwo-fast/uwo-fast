"""Shared studio for FAST concept renderings: palette, backdrop, lights, camera.

Every concept image is built in this one studio so the set reads as a single
campaign: a seamless near-black sweep with a Western-purple glow behind the
product, purple rim lights that trace its silhouette, and a soft neutral key
that reveals only the main functional features. A project script builds its
machine from the helpers here and calls ``render``.

Run a project script with Blender, e.g.
    blender -b --factory-startup --python posters/concepts/sublime.py -- out.png
"""

import math
import sys

import bpy
from mathutils import Vector

PALETTE = {
    "near_black": "#100B18",
    "deep_violet": "#241338",
    "western_purple": "#4F2683",
    "rim_light": "#9676BE",
    "neutral_light": "#D7D3DF",
}


def linear(hex_colour):
    """sRGB hex to the linear RGBA Blender expects."""
    def channel(c):
        c /= 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    h = hex_colour.lstrip("#")
    return tuple(channel(int(h[i:i + 2], 16)) for i in (0, 2, 4)) + (1.0,)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    world = bpy.data.worlds.new("studio")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = linear(PALETTE["near_black"])
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.15
    scene.world = world
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    return scene


# --- materials -------------------------------------------------------------

def material(name, colour, metallic=0.0, roughness=0.5, **inputs):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = linear(colour) if isinstance(colour, str) else colour
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    for key, value in inputs.items():
        bsdf.inputs[key].default_value = linear(value) if isinstance(value, str) else value
    return mat


def materials():
    """The shared material library; projects pick from it rather than inventing finishes."""
    return {
        "stainless": material("stainless", "#A9A5B0", metallic=1.0, roughness=0.36, **{"Anisotropic": 0.5}),
        "machined": material("machined", "#D8D5DD", metallic=1.0, roughness=0.18),
        "powder": material("powder", "#1A1622", roughness=0.55),
        "anodized": material("anodized", "#16131C", metallic=0.8, roughness=0.35),
        "polymer": material("polymer", "#24202B", roughness=0.45),
        "rubber": material("rubber", "#0C0A10", roughness=0.8),
        "glass": material("glass", "#FFFFFF", roughness=0.02, **{"Transmission Weight": 1.0, "IOR": 1.49}),
        "vial_glass": material("vial_glass", "#F2F0F5", roughness=0.05, **{"Transmission Weight": 1.0, "IOR": 1.5}),
        "screen": material("screen", "#0B0910", roughness=0.15,
                           **{"Emission Color": PALETTE["rim_light"], "Emission Strength": 0.1}),
        # A viewport pane: thin enough that it should not act as a lens.
        "pane": material("pane", "#FFFFFF", roughness=0.03, **{"Transmission Weight": 1.0, "IOR": 1.05}),
        "indicator": material("indicator", "#000000",
                              **{"Emission Color": PALETTE["rim_light"], "Emission Strength": 6.0}),
    }


# --- geometry helpers ------------------------------------------------------

def _finish(obj, mat, bevel):
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        mod = obj.modifiers.new("bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 4
        mod.limit_method = "ANGLE"
        mod.use_clamp_overlap = True
        mod.harden_normals = True
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(30))
    if mat:
        obj.data.materials.append(mat)
    return obj


def box(size, location, mat=None, bevel=0.004, rotation=(0, 0, 0)):
    """A bevelled box; size and location in metres, location is its centre."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=location, rotation=rotation)
    obj = bpy.context.object
    obj.scale = size
    return _finish(obj, mat, bevel)


def cylinder(radius, depth, location, mat=None, bevel=0.002, rotation=(0, 0, 0), vertices=96):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=location,
                                        rotation=rotation, vertices=vertices)
    return _finish(bpy.context.object, mat, bevel)


def torus(major, minor, location, mat=None, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, location=location,
                                     rotation=rotation, major_segments=128, minor_segments=24)
    obj = bpy.context.object
    bpy.ops.object.shade_smooth()
    if mat:
        obj.data.materials.append(mat)
    return obj


def cut(target, cutter):
    """Boolean-subtract cutter from target, then delete the cutter."""
    mod = target.modifiers.new("cut", "BOOLEAN")
    mod.operation = "DIFFERENCE"
    mod.object = cutter
    # The bevel must run after the cut so the new edges are rounded too.
    bevels = [m for m in target.modifiers if m.type == "BEVEL"]
    for m in bevels:
        bpy.context.view_layer.objects.active = target
        bpy.ops.object.modifier_move_to_index(modifier=m.name, index=len(target.modifiers) - 1)
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier="cut")
    bpy.data.objects.remove(cutter, do_unlink=True)
    return target


# --- studio ----------------------------------------------------------------

def _aim(obj, target):
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def area_light(name, location, target, colour, energy, size, size_y=None, spread=180):
    light = bpy.data.lights.new(name, "AREA")
    light.spread = math.radians(spread)
    light.shape = "RECTANGLE"
    light.size = size
    light.size_y = size_y or size
    light.energy = energy
    light.color = linear(colour)[:3]
    obj = bpy.data.objects.new(name, light)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    _aim(obj, target)
    return obj


def backdrop(scale=1.0):
    """A seamless sweep: floor curving up into a back wall, in near-black."""
    radius, depth, height, width, steps = 2.2, 6.0, 5.0, 14.0, 32
    profile = [(y, 0.0) for y in (depth, 0.0)]
    for i in range(1, steps + 1):
        a = (math.pi / 2) * i / steps
        profile.append((-radius * math.sin(a), radius - radius * math.cos(a)))
    profile.append((-radius, height))
    verts, faces = [], []
    for x in (-width / 2, width / 2):
        verts += [(x, y - 1.0, z) for y, z in profile]
    n = len(profile)
    faces = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]
    mesh = bpy.data.meshes.new("backdrop")
    mesh.from_pydata(verts, [], faces)
    obj = bpy.data.objects.new("backdrop", mesh)
    obj.scale = (scale, scale, scale)
    bpy.context.collection.objects.link(obj)
    for poly in mesh.polygons:
        poly.use_smooth = True
    obj.data.materials.append(material("backdrop", PALETTE["near_black"], roughness=0.55,
                                       **{"Specular IOR Level": 0.35}))
    return obj


def studio(subject_height, subject_width, azimuth_deg=-32):
    """Backdrop and lights, scaled to the subject and turned to face the camera.

    Everything is built facing +Y and then rotated with the camera's azimuth,
    so the glow always sits directly behind the product in frame.
    """
    # Light falls off with distance, and the lights sit at distances that scale
    # with the subject, so energy scales with its square. The reference is
    # SUBLIME (0.62 m wide), the first image in the set.
    k = (subject_width / 0.62) ** 2
    before = set(bpy.data.objects)
    # The subject is everything built so far. Rim and fill lights are linked to
    # it alone, so their beams cannot light the floor or backdrop behind it.
    subject = bpy.data.collections.new("subject")
    bpy.context.scene.collection.children.link(subject)
    for obj in before:
        if obj.type != "LIGHT":
            subject.objects.link(obj)
    # Small subjects pull the camera in, which would show the sweep's curve as a
    # horizon; shrink the backdrop and glow with them. Capped at 1, so subjects
    # at least SUBLIME's size get the unscaled studio.
    b = min(1.0, max(subject_width, subject_height) / 0.62)
    backdrop(b)
    h, w = subject_height, subject_width
    # Purple glow on the back wall, behind the product: the halo it sits in.
    area_light("glow", (0, -1.5 * b, 0.9 * h), (0, -3.2 * b, 1.0 * h), PALETTE["western_purple"],
               energy=558 * b * b, size=0.992 * b, size_y=0.676 * b)
    # Rim lights behind each side, grazing the silhouette.
    for side in (-1, 1):
        # Narrow and aimed at the upper edges, so the beam grazes the product
        # instead of carrying on past it onto the floor in front.
        rim = area_light(f"rim_{side}", (side * 1.0 * w, -2.0 * w, 1.1 * h), (side * 0.4 * w, 0, 0.7 * h),
                         PALETTE["rim_light"], energy=136.4 * k, size=0.2 * w, size_y=1.4 * h, spread=30)
        rim.light_linking.receiver_collection = subject
    # Soft neutral key, front left and high, kept low so most detail stays in shadow.
    area_light("key", (-1.8 * w, 2.4 * w, 2.2 * h), (0, 0, 0.5 * h), PALETTE["neutral_light"],
               energy=9.92 * k, size=1.6 * w, spread=35)
    # A faint purple fill from below the camera, so the front edges are not lost.
    fill = area_light("fill", (0.6 * w, 2.6 * w, 0.2 * h), (0, 0, 0.4 * h), PALETTE["western_purple"],
                      energy=3.72 * k, size=1.2 * w, spread=35)
    fill.light_linking.receiver_collection = subject
    pivot = bpy.data.objects.new("studio_pivot", None)
    bpy.context.collection.objects.link(pivot)
    pivot.rotation_euler = (0, 0, math.radians(azimuth_deg))
    for obj in set(bpy.data.objects) - before - {pivot}:
        obj.parent = pivot


def camera(target, distance, height, azimuth_deg=-32, lens=85):
    """Three-quarter front view; a long lens keeps perspective distortion low."""
    a = math.radians(azimuth_deg)
    cam = bpy.data.cameras.new("camera")
    cam.lens = lens
    obj = bpy.data.objects.new("camera", cam)
    bpy.context.collection.objects.link(obj)
    obj.location = (target[0] - distance * math.sin(a), target[1] + distance * math.cos(a), height)
    _aim(obj, target)
    bpy.context.scene.camera = obj
    return obj


def frame(target_z, apparent_width, height, azimuth_deg=-32, fill_w=0.5, fill_h=0.6, elevation_deg=10):
    """Place the camera so the subject fills a set share of the frame.

    With the 85 mm lens the frame is 0.425 x distance wide and, at the render's
    1.71:1 aspect, 0.2485 x distance tall.
    """
    distance = max(apparent_width / (fill_w * 0.425), height / (fill_h * 0.2485))
    return camera((0, 0, target_z), distance,
                  target_z + distance * math.tan(math.radians(elevation_deg)), azimuth_deg)


def render(path, width=1800, height=1050, samples=512, exposure=0.0):
    scene = bpy.context.scene
    scene.view_settings.exposure = exposure
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.01
    # Debian's Blender has no OpenImageDenoise, so denoising stays off and
    # fireflies are tamed by clamping instead.
    scene.cycles.use_denoising = False
    scene.cycles.sample_clamp_indirect = 3.0
    scene.cycles.max_bounces = 10
    # Caustics through the glass only add grain; a studio shot does not need them.
    scene.cycles.caustics_reflective = False
    scene.cycles.caustics_refractive = False
    scene.cycles.transmission_bounces = 10
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def shoot(build, width, height, apparent_width, default_out, azimuth_deg=-32,
          fill_w=0.5, fill_h=0.6, elevation_deg=10, exposure=0.0, upscale=1.0):
    """Build a subject, light it, frame it and render it.

    width and height are the subject's footprint width and overall height (m);
    apparent_width is how wide it reads from the camera. Add `preview` after
    the output path for a fast, low-sample render.

    upscale enlarges a small subject after it is built. With no depth of field
    the camera cannot tell scale, so a tabletop object shot at SUBLIME's size
    gets the same studio, light and composition as the rest of the set.
    """
    out = output_path(default_out)
    reset()
    build(materials())
    if upscale != 1.0:
        for obj in bpy.data.objects:
            obj.location = obj.location * upscale
            obj.scale = obj.scale * upscale
            if obj.type == "LIGHT":
                obj.data.energy *= upscale ** 2
        width, height, apparent_width = width * upscale, height * upscale, apparent_width * upscale
    studio(subject_height=height, subject_width=width, azimuth_deg=azimuth_deg)
    frame(height / 2, apparent_width, height, azimuth_deg, fill_w, fill_h, elevation_deg)
    if "preview" in sys.argv:
        render(out, width=900, height=525, samples=48, exposure=exposure)
    else:
        render(out, exposure=exposure)


def output_path(default):
    """The path after `--` on the Blender command line, else the default."""
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    return args[0] if args else default
