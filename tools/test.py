# SPDX-License-Identifier: GPL-3.0-or-later
"""Run inside Blender with the release extension installed in user_default."""

import json
from pathlib import Path

import addon_utils
import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree


ROOT = Path(__file__).resolve().parents[1]
MODULE = "bl_ext.user_default.procedural_snowflakes"
assert addon_utils.enable(MODULE, default_set=True) is not None
bpy.context.preferences.addons[MODULE].preferences.language = "EN"
scene = bpy.context.scene
scene.cursor.location = (1, 2, 3)


def add():
    assert bpy.ops.mesh.add_procedural_snowflake() == {"FINISHED"}
    ob = bpy.context.object
    bpy.context.view_layer.update()
    assert tuple(ob.location) == (1, 2, 3)
    assert ob.dimensions.y > 1.99
    return ob


def evaluate(obj):
    bpy.context.view_layer.update()
    return obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data


def signature(mesh):
    return len(mesh.vertices), len(mesh.polygons), round(sum(f.area for f in mesh.polygons), 5)


def verify_hole(obj):
    mesh = bmesh.new()
    mesh.from_mesh(evaluate(obj))
    tree = BVHTree.FromBMesh(mesh)
    assert tree.ray_cast(Vector((0, 0, 1)), Vector((0, 0, -1)))[0] is None
    assert tree.ray_cast(Vector((0.09, 0, 1)), Vector((0, 0, -1)))[0] is not None
    mesh.free()


first = add()
other = add()
mod = first.modifiers[0]
graph = mod.node_group
assert graph == other.modifiers[0].node_group
assert graph.library is None
assert all(obj.library is None for obj in bpy.data.objects)
assert all(mesh.library is None for mesh in bpy.data.meshes)
assert all(mat.library is None for mat in bpy.data.materials)
assert len([o for o in scene.objects if o.type == "MESH"]) == 3  # factory cube + two
original = signature(evaluate(other))
samples = sorted((ROOT / "examples" / "presets").glob("*.json"))
assert len(samples) == 24
expected = {}
for path in samples:
    preset = json.loads(path.read_text(encoding="utf-8"))
    for name, value in preset["values"].items():
        key = graph.interface.items_tree[name].identifier
        mod.properties.inputs[key]["value"] = value
    first.update_tag()
    mesh = evaluate(first)
    assert len(mesh.polygons) > 0 and first.dimensions.z > 0
    expected[path.stem] = signature(mesh)
    key = graph.interface.items_tree["Diameter, %"].identifier
    mod.properties.inputs[key]["value"] = 8.0
    first.update_tag()
    verify_hole(first)
    assert any(mat and mat.name.startswith("Ice") for mat in evaluate(first).materials)
    # The menu IDs live in the Geometry Nodes source. Each smooth profile
    # should preserve the aperture and have a watertight surface.
    mode = graph.interface.items_tree["Transition Profile"].identifier
    detail = graph.interface.items_tree["Detail"].identifier
    mod.properties.inputs[detail]["value"] = 180
    for profile in (3, 4):
        mod.properties.inputs[mode]["value"] = profile
        first.update_tag()
        verify_hole(first)
        bm = bmesh.new()
        bm.from_mesh(evaluate(first))
        assert bm.calc_volume(signed=True) > 0
        assert all(e.is_manifold for e in bm.edges), (path.stem, profile)
        bm.free()
    mod.properties.inputs[mode]["value"] = 2
    print(path.stem, "tested", flush=True)

assert signature(evaluate(other)) == original
addon_utils.disable(MODULE, default_set=True)
assert signature(evaluate(other)) == original
assert not hasattr(bpy.types, "MESH_OT_add_procedural_snowflake")
bpy.ops.wm.open_mainfile(filepath=str(ROOT / "examples" / "Snowflakes-24.blend"), use_scripts=False)
assert len(bpy.context.scene.objects) == 24
for obj in bpy.context.scene.objects:
    key = obj.name.split()[0]
    actual = signature(evaluate(obj))
    assert actual == expected[key], (key, actual, expected[key])
print("PASS: 24 presets, three profiles and holes, example scene, independent modifiers and unregister")
