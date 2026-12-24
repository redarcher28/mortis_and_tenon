"""用 Blender 渲染榫卯结构的双层场景。

第一层是半透明零件实体和榫头、槽口标记，用来看外形。
第二层是零件中心之间的连接线，用来看装配关系。
本脚本由 Blender 自带 Python 运行，不依赖 mortis 环境。
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector

# 榫头截面宽度，需与 models/structures.py 的默认值保持一致。
JOINT_WIDTH = 1.0
# 榫头截面高度，需与 models/structures.py 的默认值保持一致。
JOINT_HEIGHT = 1.0
# 榫头伸出长度，需与 models/structures.py 的默认值保持一致。
JOINT_DEPTH = 1.0
FACE_NORMALS = {
    "+X": Vector((1.0, 0.0, 0.0)),
    "-X": Vector((-1.0, 0.0, 0.0)),
    "+Y": Vector((0.0, 1.0, 0.0)),
    "-Y": Vector((0.0, -1.0, 0.0)),
    "+Z": Vector((0.0, 0.0, 1.0)),
    "-Z": Vector((0.0, 0.0, -1.0)),
}


def render_blender_scene(structure: dict, graph_edges: list[dict], output_dir: str) -> None:
    """根据结构 JSON 和连接边生成半透明零件、榫卯标记、中心连线，并导出 blend 与 PNG。"""
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    object_id = structure["object_id"]

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 960
    scene.render.filepath = str(output_path / f"{object_id}_scene.png")
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False

    world = bpy.data.worlds.new("SunmaoWorld")
    scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.92, 0.93, 0.95, 1.0)
    world.node_tree.nodes["Background"].inputs[1].default_value = 1.0

    body_material = bpy.data.materials.new("BodyMaterial")
    body_material.surface_render_method = "BLENDED"
    body_material.use_transparency_overlap = True
    body_nodes = body_material.node_tree.nodes
    body_nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.76, 0.60, 0.42, 1.0)
    body_nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.28
    body_nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.45

    tenon_material = bpy.data.materials.new("TenonMaterial")
    tenon_nodes = tenon_material.node_tree.nodes
    tenon_nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.55, 0.27, 0.07, 1.0)
    tenon_nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.4

    mortise_material = bpy.data.materials.new("MortiseMaterial")
    mortise_material.surface_render_method = "BLENDED"
    mortise_nodes = mortise_material.node_tree.nodes
    mortise_nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.18, 0.20, 0.24, 1.0)
    mortise_nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.85

    line_material = bpy.data.materials.new("ConnectionMaterial")
    line_nodes = line_material.node_tree.nodes
    line_nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.10, 0.35, 0.75, 1.0)
    line_nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.3

    block_centers = {}
    all_centers = []
    for block in structure["blocks"]:
        length_text, width_text, height_text = block["type_id"].removeprefix("block_").split("x")
        length = float(length_text)
        width = float(width_text)
        height = float(height_text)
        center = Vector(
            (
                block["origin_x"] + length / 2,
                block["origin_y"] + width / 2,
                block["origin_z"] + height / 2,
            )
        )
        block_centers[block["instance_id"]] = center
        all_centers.append(center)

        bpy.ops.mesh.primitive_cube_add(size=1.0, location=center)
        body_object = bpy.context.active_object
        body_object.name = block["instance_id"]
        body_object.scale = (length, width, height)
        body_object.data.materials.append(body_material)

        for port in block["ports"]:
            if port["face"] in ("+Z", "-Z"):
                local_origin = Vector((port["face_offset_u"], port["face_offset_v"], 0.0))
                joint_size = Vector((JOINT_WIDTH, JOINT_HEIGHT, JOINT_DEPTH))
            elif port["face"] in ("+X", "-X"):
                local_origin = Vector((0.0, port["face_offset_u"], port["face_offset_v"]))
                joint_size = Vector((JOINT_DEPTH, JOINT_WIDTH, JOINT_HEIGHT))
            else:
                local_origin = Vector((port["face_offset_u"], 0.0, port["face_offset_v"]))
                joint_size = Vector((JOINT_WIDTH, JOINT_DEPTH, JOINT_HEIGHT))

            face_normal = FACE_NORMALS[port["face"]]
            block_origin = Vector((block["origin_x"], block["origin_y"], block["origin_z"]))
            if port["face"].startswith("+"):
                axis = {"+X": 0, "+Y": 1, "+Z": 2}[port["face"]]
                local_origin[axis] = (length, width, height)[axis]
            joint_origin = block_origin + local_origin
            if port["kind"] == "tenon":
                if port["face"].startswith("-"):
                    joint_origin = joint_origin + face_normal * JOINT_DEPTH
                joint_material = tenon_material
            else:
                if port["face"].startswith("+"):
                    joint_origin = joint_origin - face_normal * JOINT_DEPTH
                joint_material = mortise_material
            joint_center = joint_origin + joint_size / 2
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=joint_center)
            joint_object = bpy.context.active_object
            joint_object.name = f"{block['instance_id']}_{port['port_id']}"
            joint_object.scale = (joint_size.x, joint_size.y, joint_size.z)
            joint_object.data.materials.append(joint_material)

    for edge in graph_edges:
        start_center = block_centers[edge["block_a_id"]]
        end_center = block_centers[edge["block_b_id"]]
        curve_data = bpy.data.curves.new(edge["connection_id"], type="CURVE")
        curve_data.dimensions = "3D"
        curve_data.bevel_depth = 0.04
        curve_data.bevel_resolution = 3
        spline = curve_data.splines.new("POLY")
        spline.points.add(1)
        spline.points[0].co = (start_center.x, start_center.y, start_center.z, 1.0)
        spline.points[1].co = (end_center.x, end_center.y, end_center.z, 1.0)
        curve_object = bpy.data.objects.new(edge["connection_id"], curve_data)
        curve_object.data.materials.append(line_material)
        scene.collection.objects.link(curve_object)

    scene_center = sum(all_centers, Vector((0.0, 0.0, 0.0))) / len(all_centers)
    camera_data = bpy.data.cameras.new("SunmaoCamera")
    camera_object = bpy.data.objects.new("SunmaoCamera", camera_data)
    scene.collection.objects.link(camera_object)
    scene.camera = camera_object
    camera_object.location = scene_center + Vector((18.0, -22.0, 16.0))
    camera_direction = scene_center - camera_object.location
    camera_object.rotation_euler = camera_direction.to_track_quat("-Z", "Y").to_euler()

    light_data = bpy.data.lights.new("SunmaoLight", type="SUN")
    light_data.energy = 3.0
    light_object = bpy.data.objects.new("SunmaoLight", light_data)
    light_object.location = scene_center + Vector((8.0, -6.0, 20.0))
    scene.collection.objects.link(light_object)

    bpy.ops.wm.save_as_mainfile(filepath=str(output_path / f"{object_id}_scene.blend"))
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    argument_separator = sys.argv.index("--")
    blender_args = sys.argv[argument_separator + 1 :]
    json_path = blender_args[0]
    output_dir = blender_args[1]
    structure = json.loads(Path(json_path).read_text(encoding="utf-8"))
    graph_edges = [
        {
            "connection_id": connection["connection_id"],
            "block_a_id": connection["block_a_id"],
            "block_b_id": connection["block_b_id"],
        }
        for connection in structure["connections"]
    ]
    render_blender_scene(structure, graph_edges, output_dir)
