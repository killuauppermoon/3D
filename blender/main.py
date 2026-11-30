"""Create a short, self-contained engineering motion-graphics test."""

import argparse
import json
import math
import os
import sys

import bpy
from mathutils import Vector


def parse_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="config/video.json")
    return parser.parse_args(argv)


def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for datablocks in (bpy.data.materials, bpy.data.curves, bpy.data.cameras, bpy.data.lights):
        for block in list(datablocks):
            if block.users == 0:
                datablocks.remove(block)


def principled(name, color, metallic=0.0, roughness=0.35):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return mat


def add_text(body, name, location, size, material, align="CENTER"):
    curve = bpy.data.curves.new(name, "FONT")
    curve.body = body
    curve.size = size
    curve.align_x = align
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    obj.data.materials.append(material)
    return obj


def animate_rotation(obj, axis, end_angle, frame_end):
    obj.rotation_mode = "XYZ"
    obj.rotation_euler[axis] = 0
    obj.keyframe_insert(data_path="rotation_euler", frame=1)
    obj.rotation_euler[axis] = end_angle
    obj.keyframe_insert(data_path="rotation_euler", frame=frame_end)


def build_scene(cfg):
    clear_scene()
    scene = bpy.context.scene
    scene.render.engine = cfg.get("render_engine", "BLENDER_EEVEE_NEXT")
    scene.render.resolution_x = int(cfg["width"])
    scene.render.resolution_y = int(cfg["height"])
    scene.render.resolution_percentage = int(cfg.get("resolution_percentage", 100))
    scene.render.fps = int(cfg["fps"])
    scene.frame_start = int(cfg.get("frame_start", 1))
    scene.frame_end = scene.frame_start + int(cfg["duration_seconds"]) * scene.render.fps - 1
    scene.world.color = (0.025, 0.035, 0.06)
    scene.view_settings.view_transform = "Standard"

    navy = principled("Deep navy", (0.025, 0.045, 0.08), roughness=0.6)
    steel = principled("Brushed titanium", (0.32, 0.43, 0.55), metallic=0.82)
    cyan = principled("Signal cyan", (0.02, 0.65, 0.95), metallic=0.35)
    white = principled("Soft white", (0.82, 0.91, 1.0), roughness=0.45)
    orange = principled("Warning orange", (1.0, 0.28, 0.045), metallic=0.2)

    # Central rotating mechanical demonstration: a shaft, hub, and radial blades.
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=0.42, depth=2.8, location=(0, 0, 0))
    shaft = bpy.context.object
    shaft.name = "Central steel shaft"
    shaft.data.materials.append(steel)
    shaft.rotation_euler[0] = math.radians(90)

    rotor = bpy.data.objects.new("Rotor assembly", None)
    bpy.context.collection.objects.link(rotor)
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=1.05, depth=0.28, location=(0, 0, 0))
    hub = bpy.context.object
    hub.name = "Rotor hub"
    hub.data.materials.append(cyan)
    hub.parent = rotor

    for index in range(8):
        angle = index * math.tau / 8
        bpy.ops.mesh.primitive_cube_add(size=1, location=(math.cos(angle) * 1.12, math.sin(angle) * 1.12, 0))
        blade = bpy.context.object
        blade.name = f"Radial blade {index + 1}"
        blade.dimensions = (1.25, 0.22, 0.18)
        blade.rotation_euler[2] = angle
        blade.data.materials.append(orange if index == 0 else steel)
        blade.parent = rotor

    bpy.ops.mesh.primitive_torus_add(major_radius=1.9, minor_radius=0.045, major_segments=96, minor_segments=12)
    ring = bpy.context.object
    ring.name = "Reference ring"
    ring.data.materials.append(cyan)
    ring.location.z = -0.55

    animate_rotation(rotor, 2, math.tau * 2, scene.frame_end)

    # Ground plane and restrained technical labels.
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -2.0))
    bpy.context.object.name = "Matte floor"
    bpy.context.object.data.materials.append(navy)

    add_text(cfg["title"], "Title", (0, 0, 3.15), 0.48, white)
    add_text(cfg["subtitle"], "Subtitle", (0, 0, 2.62), 0.22, cyan)

    # Camera and lighting.
    bpy.ops.object.camera_add(location=(6.8, -8.8, 6.0))
    camera = bpy.context.object
    direction = Vector((0, 0, 0)) - camera.location
    camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 10.5
    scene.camera = camera

    bpy.ops.object.light_add(type="AREA", location=(1, -4, 7))
    key = bpy.context.object
    key.data.energy = 1250
    key.data.shape = "DISK"
    key.data.size = 7

    bpy.ops.object.light_add(type="AREA", location=(-5, 2, 3))
    fill = bpy.context.object
    fill.data.energy = 850
    fill.data.size = 6

    scene.render.image_settings.file_format = "FFMPEG"
    scene.render.ffmpeg.format = "MPEG4"
    scene.render.ffmpeg.codec = "H264"
    scene.render.ffmpeg.constant_rate_factor = "MEDIUM"
    scene.render.filepath = os.path.abspath(cfg["output"])
    scene.render.use_file_extension = True
    scene.render.film_transparent = False
    scene.render.image_settings.color_mode = "RGB"

    # Keep CPU use predictable on standard GitHub-hosted runners.
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 4
    scene.render.resolution_percentage = int(cfg.get("resolution_percentage", 100))
    scene.camera.data.lens = 50
    scene.render.filepath = os.path.abspath(cfg["output"])
    scene.frame_set(scene.frame_start)
    return scene


def main():
    args = parse_args()
    with open(args.config, "r", encoding="utf-8") as handle:
        cfg = json.load(handle)
    os.makedirs(os.path.dirname(cfg["output"]), exist_ok=True)
    scene = build_scene(cfg)
    bpy.ops.render.render(animation=True)
    print(f"RENDER_COMPLETE: {os.path.abspath(cfg['output'])}")
    print(f"FRAMES: {scene.frame_start}-{scene.frame_end}")


if __name__ == "__main__":
    main()
