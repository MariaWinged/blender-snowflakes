# SPDX-License-Identifier: GPL-3.0-or-later
"""Run in Blender after installing procedural_snowflakes in user_default."""

import json
from pathlib import Path

import addon_utils
import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree


EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
MODULE = "bl_ext.user_default.procedural_snowflakes"
assert addon_utils.enable(MODULE, default_set=True)
bpy.context.preferences.addons[MODULE].preferences.language = "EN"


def apply(obj, values):
    mod = obj.modifiers[0]
    for name, value in values.items():
        sock = mod.node_group.interface.items_tree[name]
        entry = mod.properties.inputs[sock.identifier]
        if sock.socket_type == "NodeSocketColor":
            entry["value"][:] = value
        elif sock.socket_type == "NodeSocketFloat":
            entry["value"] = float(value)
        else:
            entry["value"] = value
    obj.update_tag()


def create(path):
    assert bpy.ops.mesh.add_procedural_snowflake() == {"FINISHED"}
    obj = bpy.context.object
    obj.name = path.stem
    apply(obj, json.loads(path.read_text(encoding="utf-8"))["values"])
    return obj


def check(obj, aperture=False):
    bpy.context.view_layer.update()
    mesh = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    bm = bmesh.new()
    bm.from_mesh(mesh)
    assert bm.calc_volume(signed=True) > 0, obj.name
    assert all(e.is_manifold for e in bm.edges), obj.name
    bm.verts.ensure_lookup_table()
    reached = {bm.verts[0]}
    todo = list(reached)
    while todo:
        vert = todo.pop()
        for edge in vert.link_edges:
            other = edge.other_vert(vert)
            if other not in reached:
                todo.append(other)
                reached.add(other)
    assert len(reached) == len(bm.verts), (obj.name, len(reached), len(bm.verts))
    tree = BVHTree.FromBMesh(bm)
    if aperture:
        assert tree.ray_cast(Vector((0, 0, 1)), Vector((0, 0, -1)))[0] is None
    bm.free()
    return tree


def measure(tree, y, width, height):
    # The unrotated A01 has one of its six arms along positive Y.
    side = tree.ray_cast(Vector((0, y, 0)), Vector((1, 0, 0)))[0]
    top = tree.ray_cast(Vector((0, y, 1)), Vector((0, 0, -1)))[0]
    assert abs(2 * side.x - width) < 0.00015, (y, side, width)
    assert abs(2 * top.z - height) < 0.00015, (y, top, height)


arm = create(EXAMPLES / "presets" / "A01.json")
apply(arm, {
    "Pairs per Arm": 0, "Arm Width": 0.084, "Main Arms": 0.10, "Z Thickness": 1.0,
    "Middle Section, %": 40.0, "Width at Center": 2.0, "Width at Middle": 0.7,
    "Width at Edge": 1.2, "Height at Center": 1.8, "Height at Middle": 0.65,
    "Height at Edge": 1.1,
})
tree = check(arm)
measure(tree, 0.2, 0.084 * 1.35, 0.10 * 1.225)
measure(tree, 0.7, 0.084 * 0.95, 0.10 * 0.875)
apply(arm, {"Pyramid": True, "Tip Length, %": 30.0})
tree = check(arm)
measure(tree, 0.14, 0.084 * 1.35, 0.10 * 1.225)
measure(tree, 0.49, 0.084 * 0.95, 0.10 * 0.875)
measure(tree, 0.85, 0.084 * 0.60, 0.10 * 0.55)
measure(tree, 0.99, 0.084 * 1.2 / 30, 0.10 * 1.1 / 30)
apply(arm, {"Tip Length, %": 100.0})
measure(check(arm), 0.5, 0.084, 0.09)
bpy.data.objects.remove(arm, do_unlink=True)

for path in sorted((EXAMPLES / "presets").glob("*.json")):
    obj = create(path)
    apply(obj, {
        "Pyramid": True, "Width at Center": 1.6, "Width at Middle": 0.85,
        "Height at Center": 2.0, "Height at Middle": 0.6,
    })
    check(obj)
    apply(obj, {"Tip Length, %": 100.0})
    check(obj)
    assert obj.dimensions.z < 0.3, (obj.name, obj.dimensions.z)
    apply(obj, {"Pyramid": False})
    check(obj)
    bpy.data.objects.remove(obj, do_unlink=True)

paths = sorted((EXAMPLES / "profiles").glob("*.json"))
assert len(paths) == 4
for path in paths:
    obj = create(path)
    check(obj, aperture=path.stem == "C03")
    bpy.data.objects.remove(obj, do_unlink=True)

bpy.ops.wm.open_mainfile(filepath=str(EXAMPLES / "Snowflakes-Profiles.blend"), use_scripts=False)
assert len(bpy.context.scene.objects) == 4
for obj in bpy.context.scene.objects:
    check(obj, aperture=obj.name.startswith("C03"))
print("PASS: linear sections, pyramid, 24 patterns, four profiles and standalone file")


def geometry_snapshot(obj):
    bpy.context.view_layer.update()
    mesh = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    return [tuple(v.co) for v in mesh.vertices], [tuple(p.vertices) for p in mesh.polygons]


samples = sorted((EXAMPLES / "relief").glob("*.json"))
assert len(samples) == 3
for path in samples:
    obj = create(path)
    check(obj)
    vertices, polygons = geometry_snapshot(obj)
    mesh = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    assert "sf_crystal_pos" in mesh.attributes
    assert "sf_crystal_depth" in mesh.attributes
    assert any(n.type == "GROUP" and n.node_tree.name.startswith("Ice • Growth Lines")
               for n in mesh.materials[0].node_tree.nodes)
    apply(obj, {"Longitudinal Lines": 0.0, "Angular Lines": 0.0, "Tip Facets": 0.0,
                "Growth Bands": 0.0, "Line Glow": 0.0, "Pattern Depth": 0.0})
    assert geometry_snapshot(obj) == (vertices, polygons)
    apply(obj, {"Ridge Height": 0.0, "Plate Length": 0.0, "Diamond Arm Length": 0.0})
    assert geometry_snapshot(obj) != (vertices, polygons)
    bpy.data.objects.remove(obj, do_unlink=True)

for path in sorted((EXAMPLES / "presets").glob("*.json")):
    obj = create(path)
    apply(obj, {"Ridge Height": 0.7})
    check(obj)
    apply(obj, {"Pyramid": True, "Plate Length": 0.42, "Diamond Arm Length": 0.74, "Diameter, %": 8.0})
    check(obj, aperture=True)
    bpy.data.objects.remove(obj, do_unlink=True)

obj = create(samples[0])
for mode in (2, 3, 4):
    apply(obj, {"Transition Profile": mode, "Diameter, %": 8.0})
    check(obj, aperture=True)
bpy.ops.wm.open_mainfile(filepath=str(EXAMPLES / "Snowflakes-Relief.blend"), use_scripts=False)
assert len(bpy.context.scene.objects) == 3
for obj in bpy.context.scene.objects:
    check(obj)
print("PASS: relief, independent of fine shader pattern, aperture, both series and three examples")


pair = EXAMPLES / "pair"
bpy.ops.wm.open_mainfile(filepath=str(pair / "Snowflakes-E01-E02.blend"), use_scripts=False)
overview, *portraits = sorted(bpy.data.scenes, key=lambda scene: scene.name)
assert len(portraits) == 2 and overview == bpy.context.scene
for portrait in portraits:
    obj = portrait.view_layers[0].objects.active
    assert obj == overview.objects[portrait.name]
    check(obj)
    preset = json.loads((pair / (obj.name[:3] + ".json")).read_text(encoding="utf-8"))
    mod = obj.modifiers[0]
    for name, value in preset["values"].items():
        socket = mod.node_group.interface.items_tree[name]
        actual = mod.properties.inputs[socket.identifier]["value"]
        if isinstance(value, list):
            assert len(value) == len(actual)
            assert all(abs(a - v) < 1e-5 for a, v in zip(actual, value)), name
        else:
            assert abs(actual - value) < 1e-5, name
print("PASS: E01 and E02 share the same objects between scenes and match both presets")
