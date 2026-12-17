# SPDX-License-Identifier: GPL-3.0-or-later
"""Add a procedural snowflake at the 3D cursor."""

from pathlib import Path

import bpy
import bpy.utils.previews

from .i18n import translate_graph
from .presets import PRESETS, apply_preset


LIBRARY = Path(__file__).with_name("nodes.blend")
GROUP_NAME = "Snowflakes • Generator"
LIBRARY_ID = "mariawinged.snowflakes.1.4"


_OWNER = object()


def language(context=None):
    """Use Blender's interface language unless the user overrides it."""
    context = context or bpy.context
    prefs = context.preferences
    addon = prefs.addons.get(__package__)
    selected = addon.preferences.language if addon and addon.preferences else "AUTO"
    if selected != "AUTO":
        return selected
    locale = prefs.view.language
    if locale == "DEFAULT":
        locale = bpy.app.translations.locale
    return "RU" if prefs.view.use_translate_interface and locale.startswith("ru") else "EN"


def ui(english, russian, context=None):
    return russian if language(context) == "RU" else english


def refresh_language():
    lang = language()
    for graph in bpy.data.node_groups:
        if (graph.library is None and graph.is_editable
                and graph.get("snowflakes_library") == LIBRARY_ID):
            translate_graph(graph, lang)
    for window in bpy.context.window_manager.windows:
        for area in window.screen.areas:
            if area.type in {"PROPERTIES", "NODE_EDITOR", "PREFERENCES", "VIEW_3D"}:
                area.tag_redraw()


def change_language(self, context):
    refresh_language()


class SnowflakesPreferences(bpy.types.AddonPreferences):
    bl_idname = __package__

    language: bpy.props.EnumProperty(
        name="Language / Язык",
        items=(
            ("AUTO", "Auto", "Follow Blender's interface language. Other languages use English"),
            ("EN", "English", "Use English for Snowflakes"),
            ("RU", "Русский", "Показывать интерфейс Snowflakes на русском языке"),
        ),
        default="AUTO",
        update=change_language,
    )

    def draw(self, context):
        layout = self.layout
        layout.prop(self, "language", text=ui("Language", "Язык", context), translate=False)
        layout.label(text=ui(
            "Auto follows Blender and uses English for other languages.",
            "Авто следует языку Blender. Для остальных языков используется английский.",
            context,
        ), translate=False)


@bpy.app.handlers.persistent
def on_file_load(_unused=None):
    # Blender clears RNA subscriptions when a document is loaded.
    bpy.msgbus.clear_by_owner(_OWNER)
    for prop in ("language", "use_translate_interface"):
        bpy.msgbus.subscribe_rna(
            key=(bpy.types.PreferencesView, prop),
            owner=_OWNER,
            args=(),
            notify=refresh_language,
        )
    refresh_language()


def after_register():
    # Registration runs with restricted access to document data.
    on_file_load()
    return None


def generator():
    """Append the local Geometry Nodes graph once per .blend document."""
    for group in bpy.data.node_groups:
        if (
            group.library is None
            and group.bl_idname == "GeometryNodeTree"
            and group.get("snowflakes_library") == LIBRARY_ID
        ):
            translate_graph(group, language())
            return group

    with bpy.data.libraries.load(str(LIBRARY), link=False) as (source, target):
        if GROUP_NAME not in source.node_groups:
            raise RuntimeError(ui("Missing Snowflakes node group", "В библиотеке отсутствует граф Snowflakes"))
        target.node_groups = [GROUP_NAME]

    group = target.node_groups[0]
    if group is None:
        raise RuntimeError(ui("Could not load Geometry Nodes", "Не удалось загрузить Geometry Nodes"))
    group.use_fake_user = False
    translate_graph(group, language())
    return group


# Keep a reference to both enum lists for the lifetime of the RNA properties.
_preview_icons = None
_preset_items = {}


def load_previews():
    global _preview_icons
    if not bpy.app.background:
        _preview_icons = bpy.utils.previews.new()
        folder = Path(__file__).with_name("icons")
        for key in PRESETS:
            _preview_icons.load(key, str(folder / (key.lower() + ".png")), "IMAGE")

    for lang, default in (("EN", "Default"), ("RU", "По умолчанию")):
        items = [("DEFAULT", default, "", "GEOMETRY_NODES", 0)]
        for number, (key, (english, russian, _)) in enumerate(PRESETS.items(), 1):
            title = russian if lang == "RU" else english
            icon = _preview_icons[key].icon_id if _preview_icons else 0
            items.append((key, title, title, icon, number))
        _preset_items[lang] = items


def unload_previews():
    global _preview_icons
    _preset_items.clear()
    if _preview_icons is not None:
        bpy.utils.previews.remove(_preview_icons)
        _preview_icons = None


def preset_items(self, context):
    return _preset_items[language(context)]


def preset_property():
    return bpy.props.EnumProperty(name="Preset", items=preset_items, options={"SKIP_SAVE"})


def draw_preset(self, context):
    layout = self.layout
    layout.prop(self, "preset", text=ui("Preset", "Пресет", context), translate=False)
    if _preview_icons:
        row = layout.row()
        row.alignment = "CENTER"
        row.template_icon_view(self, "preset", show_labels=True, scale=4.5, scale_popup=6.0)


def snowflake_modifier(obj):
    if obj and obj.is_editable:
        for modifier in obj.modifiers:
            if (modifier.type == "NODES" and modifier.node_group
                    and modifier.node_group.get("snowflakes_library") == LIBRARY_ID):
                return modifier
    return None


class OBJECT_OT_change_snowflake_preset(bpy.types.Operator):
    bl_idname = "object.change_snowflake_preset"
    bl_label = "Change Snowflake Preset"
    bl_options = {"REGISTER", "UNDO"}

    preset: preset_property()
    draw = draw_preset

    @classmethod
    def description(cls, context, properties):
        return ui("Replace shape and ice settings on the active snowflake, keeping its radius and material",
                  "Изменить форму и лёд активной снежинки, сохранив радиус и назначенный материал",
                  context)

    @classmethod
    def poll(cls, context):
        return context.mode == "OBJECT" and snowflake_modifier(context.active_object) is not None

    def invoke(self, context, event):
        if not self.properties.is_property_set("preset"):
            return context.window_manager.invoke_props_dialog(
                self, title=ui("Change Snowflake Preset", "Сменить пресет снежинки", context))
        return self.execute(context)

    def execute(self, context):
        apply_preset(snowflake_modifier(context.active_object), self.preset)
        return {"FINISHED"}


def draw_presets(layout, context, operator):
    for key, title, _, icon, _ in _preset_items[language(context)][1:]:
        layout.operator(operator, text=title, translate=False, icon_value=icon).preset = key


class VIEW3D_MT_add_snowflake_preset(bpy.types.Menu):
    bl_label = "Snowflake Presets"

    def draw(self, context):
        draw_presets(self.layout, context, MESH_OT_add_procedural_snowflake.bl_idname)


class VIEW3D_MT_change_snowflake_preset(bpy.types.Menu):
    bl_label = "Change Snowflake Preset"

    def draw(self, context):
        draw_presets(self.layout, context, OBJECT_OT_change_snowflake_preset.bl_idname)


class MESH_OT_add_procedural_snowflake(bpy.types.Operator):
    """Add an editable snowflake at the 3D cursor"""

    bl_idname = "mesh.add_procedural_snowflake"
    bl_label = "Snowflake"
    bl_options = {"REGISTER", "UNDO"}

    preset: preset_property()
    draw = draw_preset

    @classmethod
    def description(cls, context, properties):
        return ui("Add an editable snowflake at the 3D cursor",
                  "Добавить снежинку в позицию 3D-курсора и настроить её в модификаторе", context)

    @classmethod
    def poll(cls, context):
        return context.mode == "OBJECT" and context.collection is not None

    def execute(self, context):
        try:
            group = generator()
        except (OSError, RuntimeError) as error:
            self.report({"ERROR"}, str(error))
            return {"CANCELLED"}

        name = ui("Snowflake", "Снежинка", context)
        if self.preset != "DEFAULT":
            english, russian, _ = PRESETS[self.preset]
            name += " • " + ui(english, russian, context)
        mesh = bpy.data.meshes.new(name)
        obj = bpy.data.objects.new(name, mesh)
        try:
            context.collection.objects.link(obj)
            obj.location = context.scene.cursor.location
            modifier = obj.modifiers.new(name, "NODES")
            modifier.node_group = group
            if self.preset != "DEFAULT":
                apply_preset(modifier, self.preset)
            obj.update_tag()
        except (RuntimeError, ValueError, TypeError, KeyError) as error:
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
            "mariawinged.snowflakes.1.3",
        }:
            return modifier
    return None


class OBJECT_OT_upgrade_snowflake(bpy.types.Operator):
    """Upgrade selected snowflakes from versions 1.0–1.3"""

    bl_idname = "object.upgrade_snowflake"
    bl_label = "Upgrade Snowflakes"

    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def description(cls, context, properties):
        return ui("Upgrade selected snowflakes from versions 1.0–1.3",
                  "Перенести настройки выбранных снежинок версий 1.0–1.3", context)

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
            # Socket identifiers stay stable across translations and upgrades.
            mat = next(item for item in graph.interface.items_tree
                       if getattr(item, "identifier", "") == "Socket_27")
            if mat.identifier not in saved:
                params[mat.identifier]["value"] = mat.default_value
            obj.update_tag()
            count += 1
        self.report({"INFO"}, ui(f"Upgraded {count} snowflakes", f"Обновлено снежинок — {count}"))
        return {"FINISHED"}


def draw_add_menu(self, context):
    self.layout.operator(
        MESH_OT_add_procedural_snowflake.bl_idname, icon="GEOMETRY_NODES",
        text=ui("Snowflake", "Снежинка", context), translate=False,
    ).preset = "DEFAULT"
    self.layout.menu(
        "VIEW3D_MT_add_snowflake_preset",
        text=ui("Snowflake Presets", "Пресеты снежинок", context), translate=False,
        icon="PRESET",
    )


def draw_object_menu(self, context):
    if OBJECT_OT_change_snowflake_preset.poll(context):
        self.layout.menu(
            "VIEW3D_MT_change_snowflake_preset",
            text=ui("Change Snowflake Preset", "Сменить пресет снежинки", context),
            translate=False, icon="PRESET",
        )
    if OBJECT_OT_upgrade_snowflake.poll(context):
        self.layout.operator(
            OBJECT_OT_upgrade_snowflake.bl_idname,
            text=ui("Upgrade Snowflakes", "Обновить снежинки", context), translate=False,
        )


CLASSES = (
    SnowflakesPreferences,
    MESH_OT_add_procedural_snowflake,
    OBJECT_OT_upgrade_snowflake,
    OBJECT_OT_change_snowflake_preset,
    VIEW3D_MT_add_snowflake_preset,
    VIEW3D_MT_change_snowflake_preset,
)


def register():
    load_previews()
    for cls in CLASSES:
        bpy.utils.register_class(cls)
    bpy.types.VIEW3D_MT_mesh_add.append(draw_add_menu)
    bpy.types.VIEW3D_MT_object.append(draw_object_menu)
    bpy.app.handlers.load_post.append(on_file_load)
    bpy.app.timers.register(after_register, first_interval=0.0)


def unregister():
    if bpy.app.timers.is_registered(after_register):
        bpy.app.timers.unregister(after_register)
    bpy.msgbus.clear_by_owner(_OWNER)
    bpy.app.handlers.load_post.remove(on_file_load)
    bpy.types.VIEW3D_MT_object.remove(draw_object_menu)
    bpy.types.VIEW3D_MT_mesh_add.remove(draw_add_menu)
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)
    unload_previews()
