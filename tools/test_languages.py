# SPDX-License-Identifier: GPL-3.0-or-later
"""Run in a fresh Blender process with Snowflakes installed in user_default."""

from pathlib import Path
import re

import addon_utils
import bpy


MODULE = "bl_ext.user_default.procedural_snowflakes"
addon = addon_utils.enable(MODULE, default_set=True)
assert addon
example = Path(__file__).resolve().parents[1] / "examples" / "pair" / "Snowflakes-E01-E02.blend"


def prefs():
    return bpy.context.preferences.addons[MODULE].preferences


def get_values(mod):
    inputs = mod.properties.inputs
    result = {}
    for item in mod.node_group.interface.items_tree:
        if item.item_type != "SOCKET" or item.in_out != "INPUT":
            continue
        v = inputs[item.identifier]["value"]
        result[item.identifier] = tuple(v) if item.socket_type == "NodeSocketColor" else v
    return result


def labels(graph):
    return [(item.name, item.description) for item in graph.interface.items_tree]


def snapshot(obj):
    bpy.context.view_layer.update()
    mesh = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    return [tuple(v.co) for v in mesh.vertices], [tuple(p.vertices) for p in mesh.polygons]


prefs().language = "AUTO"
view = bpy.context.preferences.view
initial = view.language, view.use_translate_interface
try:
    for code, interface, expected in (("ru_RU", True, "RU"), ("en_US", True, "EN"),
                                      ("de_DE", True, "EN"), ("ru_RU", False, "EN")):
        view.language = code
        view.use_translate_interface = interface
        assert addon.language() == expected
        assert bpy.ops.mesh.add_procedural_snowflake() == {"FINISHED"}
        test_obj = bpy.context.object
        panel = test_obj.modifiers[0].node_group.interface.items_tree[1]
        assert panel.name == ("Кристаллический рельеф" if expected == "RU" else "Crystal Relief")
        bpy.data.objects.remove(test_obj, do_unlink=True)
finally:
    view.language, view.use_translate_interface = initial

prefs().language = "EN"
assert bpy.ops.mesh.add_procedural_snowflake() == {"FINISHED"}
obj = bpy.context.object
mod = obj.modifiers[0]
graph = mod.node_group
items = graph.interface.items_tree
original = labels(graph)
assert not re.search("[а-яА-ЯёЁ]", str(original))
mode = items["Transition Profile"].identifier
mod.properties.inputs[mode]["value"] = 4
mod.properties.inputs[items["Detail"].identifier]["value"] = 125
mod.properties.inputs[items["Tip Length, %"].identifier]["value"] = 23.0
mod.properties.inputs[items["Pyramid"].identifier]["value"] = True
mod.properties.inputs[items["Tint"].identifier]["value"][:] = [0.2, 0.6, 0.9, 1.0]
obj.update_tag()
expected = get_values(mod)
geometry = snapshot(obj)
menu = next(n for n in graph.nodes if n.bl_idname == "GeometryNodeMenuSwitch")
prefs().language = "RU"
assert items["Профиль перехода"].identifier == mode
assert items["Высота гребня"].description.startswith("Дополнительная")
assert [i.name for i in menu.enum_items] == ["Прямоугольный", "Скруглённый", "Синусоидный"]
assert expected == get_values(mod)
assert geometry == snapshot(obj)
assert bpy.ops.mesh.add_procedural_snowflake() == {"FINISHED"}
assert bpy.context.object.modifiers[0].node_group == graph
prefs().language = "EN"
assert [i.name for i in menu.enum_items] == ["Rectangular", "Rounded", "Sinusoidal"]
assert labels(graph) == original
assert expected == get_values(mod)
assert geometry == snapshot(obj)

prefs().language = "RU"
bpy.ops.wm.open_mainfile(filepath=str(example), use_scripts=False)
obj = bpy.context.view_layer.objects.active
graph = obj.modifiers[0].node_group
assert graph.interface.items_tree.get("Кристаллический рельеф")
expected = get_values(obj.modifiers[0])
prefs().language = "EN"
assert labels(graph) == original
assert expected == get_values(obj.modifiers[0])
addon_utils.disable(MODULE, default_set=True)
assert addon.on_file_load not in bpy.app.handlers.load_post
assert not bpy.app.timers.is_registered(addon.after_register)
print("PASS: language selection, complete EN/RU round trip, geometry, settings, menu and reload")
