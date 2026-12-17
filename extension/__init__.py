# SPDX-License-Identifier: GPL-3.0-or-later
"""Add a procedural snowflake at the 3D cursor."""

from pathlib import Path

import bpy


LIBRARY = Path(__file__).with_name("nodes.blend")
GROUP_NAME = "Snowflakes • Generator"
LIBRARY_ID = "mariawinged.snowflakes.1.3"


def generator():
    """Append the local Geometry Nodes graph once per .blend document."""
    for group in bpy.data.node_groups:
        if (
            group.library is None
            and group.bl_idname == "GeometryNodeTree"
            and group.get("snowflakes_library") == LIBRARY_ID
        ):
            return group

    with bpy.data.libraries.load(str(LIBRARY), link=False) as (source, target):
        if GROUP_NAME not in source.node_groups:
            raise RuntimeError("В библиотеке отсутствует граф Snowflakes")
        target.node_groups = [GROUP_NAME]

    group = target.node_groups[0]
    if group is None:
        raise RuntimeError("Не удалось загрузить Geometry Nodes")
    group.use_fake_user = False
    return group


class MESH_OT_add_procedural_snowflake(bpy.types.Operator):
    """Добавить снежинку в позицию 3D-курсора и настроить её в модификаторе"""

    bl_idname = "mesh.add_procedural_snowflake"
    bl_label = "Снежинка (Snowflake)"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        return context.mode == "OBJECT" and context.collection is not None

    def execute(self, context):
        try:
            group = generator()
        except (OSError, RuntimeError) as error:
            self.report({"ERROR"}, str(error))
            return {"CANCELLED"}

        mesh = bpy.data.meshes.new("Снежинка")
        obj = bpy.data.objects.new("Снежинка", mesh)
        try:
            context.collection.objects.link(obj)
            obj.location = context.scene.cursor.location
            modifier = obj.modifiers.new("Снежинка", "NODES")
            modifier.node_group = group
            obj.update_tag()
        except RuntimeError as error:
            bpy.data.objects.remove(obj, do_unlink=True)
            if mesh.users == 0:
                bpy.data.meshes.remove(mesh)
            self.report({"ERROR"}, str(error))
            return {"CANCELLED"}

        for selected in context.selected_objects:
            selected.select_set(False)
        obj.select_set(True)
        context.view_layer.objects.active = obj
        return {"FINISHED"}


def legacy_modifier(obj):
    if not obj or not obj.is_editable:
        return None
    for modifier in obj.modifiers:
        if modifier.type != "NODES" or not modifier.node_group:
            continue
        graph = modifier.node_group
        if graph.get("snowflakes_library") in {
            "mariawinged.snowflakes.1",
            "mariawinged.snowflakes.1.1",
            "mariawinged.snowflakes.1.2",
        }:
            return modifier
    return None


class OBJECT_OT_upgrade_snowflake(bpy.types.Operator):
    """Перенести настройки выбранных снежинок версий 1.0–1.2 в группу с рельефом"""

    bl_idname = "object.upgrade_snowflake"
    bl_label = "Обновить снежинки (Snowflakes)"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        return context.mode == "OBJECT" and any(
            legacy_modifier(obj) for obj in context.selected_objects
        )

    def execute(self, context):
        graph = generator()
        count = 0
        for obj in context.selected_objects:
            modifier = legacy_modifier(obj)
            if not modifier:
                continue
            old = modifier.node_group
            saved = {}
            for socket in old.interface.items_tree:
                if socket.item_type != "SOCKET" or socket.in_out != "INPUT":
                    continue
                value = modifier.properties.inputs[socket.identifier]["value"]
                if socket.socket_type == "NodeSocketMaterial":
                    if not value or value == socket.default_value:
                        continue
                # Copy the colour before changing the underlying modifier data.
                saved[socket.identifier] = (
                    tuple(value) if socket.socket_type == "NodeSocketColor" else value
                )

            modifier.node_group = graph
            params = modifier.properties.inputs
            for key, value in saved.items():
                if isinstance(value, tuple):
                    params[key]["value"][:] = value
                else:
                    params[key]["value"] = value
            mat = graph.interface.items_tree["Материал"]
            if mat.identifier not in saved:
                params[mat.identifier]["value"] = mat.default_value
            obj.update_tag()
            count += 1
        self.report({"INFO"}, f"Обновлено снежинок — {count}")
        return {"FINISHED"}


def draw_add_menu(self, context):
    self.layout.operator(MESH_OT_add_procedural_snowflake.bl_idname, icon="MOD_NODES")


def register():
    bpy.utils.register_class(MESH_OT_add_procedural_snowflake)
    bpy.utils.register_class(OBJECT_OT_upgrade_snowflake)
    bpy.types.VIEW3D_MT_mesh_add.append(draw_add_menu)


def unregister():
    bpy.utils.unregister_class(OBJECT_OT_upgrade_snowflake)
    bpy.types.VIEW3D_MT_mesh_add.remove(draw_add_menu)
    bpy.utils.unregister_class(MESH_OT_add_procedural_snowflake)
