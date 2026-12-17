# SPDX-License-Identifier: GPL-3.0-or-later
"""Run in Blender with the built extension installed in user_default."""

from math import isclose
from pathlib import Path

import addon_utils
import bmesh
import bpy


MODULE = "bl_ext.user_default.procedural_snowflakes"
addon = addon_utils.enable(MODULE, default_set=True)
assert addon
prefs = bpy.context.preferences.addons[MODULE].preferences
presets = addon.PRESETS
create = bpy.ops.mesh.add_procedural_snowflake
change = bpy.ops.object.change_snowflake_preset


def values(obj):
    mod = addon.snowflake_modifier(obj)
    result = {}
    for key in addon.presets.INPUTS:
        value = mod.properties.inputs[key]["value"]
        result[key] = tuple(value) if key == "Socket_66" else value
    return result


def check_mesh(obj):
    bpy.context.view_layer.update()
    mesh = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    bm = bmesh.new()
    try:
        bm.from_mesh(mesh)
        assert bm.faces and all(e.is_manifold for e in bm.edges), obj.name
        assert bm.calc_volume() > 0
        # A closed mesh may still contain disconnected pieces.
        todo = [next(iter(bm.verts))]
        while todo:
            v = todo.pop()
            if not v.tag:
                v.tag = True
                todo.extend(e.other_vert(v) for e in v.link_edges)
        assert all(v.tag for v in bm.verts), obj.name
        return len(bm.verts), len(bm.faces), round(bm.calc_volume(), 6)
    finally:
        bm.free()


# A removed Blender icon causes the entire Add menu callback to fail.
icons = bpy.types.UILayout.bl_rna.functions["operator"].parameters["icon"].enum_items
assert "PRESET" in icons and "GEOMETRY_NODES" in icons
assert 1 < len(presets) <= 10
assert not change.poll()
prefs.language = "EN"
assert create() == {"FINISHED"}
original = bpy.context.object
initial = values(original)
mod = addon.snowflake_modifier(original)
graph = mod.node_group
assert addon.presets.INPUTS == {
    s.identifier: s.name for s in graph.interface.items_tree
    if s.item_type == "SOCKET" and s.in_out == "INPUT" and s.name not in {"Radius", "Material"}
}
for key, (_, _, overrides) in presets.items():
    assert overrides.keys() <= set(addon.presets.INPUTS.values())
    path = Path(addon.__file__).parent / "icons" / (key.lower() + ".png")
    assert path.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")

expected = {}
signatures = {}
for index, lang in enumerate(("EN", "RU")):
    prefs.language = lang
    items = addon.preset_items(None, bpy.context)
    names = [entry[1] for entry in items[1:]]
    assert names == [p[index] for p in presets.values()]
    assert len(set(names)) == len(presets) and all(n.isalpha() for n in names)
    for key, preset in presets.items():
        assert create(preset=key) == {"FINISHED"}
        obj = bpy.context.object
        assert preset[index] in obj.name
        assert obj.modifiers[0].node_group == graph
        settings = values(obj)
        for identifier, name in addon.presets.INPUTS.items():
            wanted = preset[2].get(name, initial[identifier])
            actual = settings[identifier]
            if isinstance(wanted, tuple):
                assert all(isclose(a, b, abs_tol=1e-6) for a, b in zip(actual, wanted))
            else:
                assert isclose(actual, wanted, abs_tol=1e-6), (key, name, actual, wanted)
        signature = check_mesh(obj)
        assert expected.setdefault(key, settings) == settings
        assert signatures.setdefault(key, signature) == signature
        assert values(original) == initial
        bpy.data.objects.remove(obj, do_unlink=True)
assert len(set(signatures.values())) == len(presets)

# Check all ordered pairs, including the default, on a single existing object.
bpy.context.view_layer.objects.active = original
original.select_set(True)
original.name = "Keep my name"
original.location = (1, 2, 3)
original.scale = (2, 3, 4)
material = bpy.data.materials.new("Custom")
inputs = mod.properties.inputs
inputs["Socket_27"]["value"] = material
inputs["Socket_2"]["value"] = 2.5
expected["DEFAULT"] = initial
for old in expected:
    for key, settings in expected.items():
        assert change(preset=old) == {"FINISHED"}
        assert change(preset=key) == {"FINISHED"}
        assert values(original) == settings, (old, key)
        assert inputs["Socket_27"]["value"] == material
        assert inputs["Socket_2"]["value"] == 2.5
        assert original.name == "Keep my name"
        assert tuple(original.location) == (1, 2, 3) and tuple(original.scale) == (2, 3, 4)
prefs.language = "EN"
assert create() == {"FINISHED"}
assert values(bpy.context.object) == initial

# A graph embedded in an existing v1.4 example must work without upgrading.
example = Path(__file__).resolve().parents[1] / "examples" / "pair" / "Snowflakes-E01-E02.blend"
bpy.ops.wm.open_mainfile(filepath=str(example), use_scripts=False)
assert change.poll()
assert change(preset="COMPASS") == {"FINISHED"}
assert values(bpy.context.object) == expected["COMPASS"]
addon_utils.disable(MODULE, default_set=True)
assert not addon._preset_items and addon._preview_icons is None
print("PASS: localized presets, unique connected solids, cross-preset resets and existing files")
