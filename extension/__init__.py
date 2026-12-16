# SPDX-License-Identifier: GPL-3.0-or-later
"""Add a procedural snowflake at the 3D cursor."""

from pathlib import Path

import bpy


LIBRARY = Path(__file__).with_name("nodes.blend")
GROUP_NAME = "Snowflakes • Generator"
LIBRARY_ID = "mariawinged.snowflakes.1"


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


def draw_add_menu(self, context):
    self.layout.operator(MESH_OT_add_procedural_snowflake.bl_idname, icon="MOD_NODES")


def register():
    bpy.utils.register_class(MESH_OT_add_procedural_snowflake)
    bpy.types.VIEW3D_MT_mesh_add.append(draw_add_menu)


def unregister():
    bpy.types.VIEW3D_MT_mesh_add.remove(draw_add_menu)
    bpy.utils.unregister_class(MESH_OT_add_procedural_snowflake)
