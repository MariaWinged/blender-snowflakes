# Snowflakes for Blender

**English** · [Russian](README.ru.md)

Create editable snowflakes with Geometry Nodes. Shape each arm, taper the branches, add raised ridges and cut a hole through the center. Each snowflake has its own settings, including a procedural ice material. The add-on runs offline without extra Python packages.

[Download the add-on](https://github.com/MariaWinged/blender-snowflakes/releases/download/v1.5.0/procedural_snowflakes-1.5.0.zip) · [Browse 33 examples](examples/) · [All releases](https://github.com/MariaWinged/blender-snowflakes/releases)

![Polar Night, a six-armed ice crystal with fine growth lines, rendered in Cycles](examples/previews/D01.png)

## Install and create your first snowflake

**Requires Blender 5.3 or later.** Snowflakes 1.5.0 was tested in Blender 5.3.1 on Windows.

1. Download [procedural_snowflakes-1.5.0.zip](https://github.com/MariaWinged/blender-snowflakes/releases/download/v1.5.0/procedural_snowflakes-1.5.0.zip). Keep the ZIP intact.
2. Open **Edit → Preferences → Add-ons** in Blender. In the top-right menu, choose **Install from Disk…** and select the ZIP.
3. Make sure **Snowflakes** is enabled. To follow this guide in English, expand the add-on preferences and set **Language** to **English**.
4. In **Object Mode**, press **Shift+A → Mesh → Snowflake**. You can also press **F3** and search for `Snowflake`. The new object appears at the 3D cursor.
5. Select the snowflake and open **Modifiers** (the wrench icon) in the Properties editor.

## Choose a preset

In Object Mode, open **Shift+A → Mesh → Snowflake Presets** to add a design at the 3D cursor. All nine presets are built in. Each includes its own shape, thickness profile and ice settings. The standard **Snowflake** command still starts with the original defaults.

![Star, Lace, Fir, Coral, Chrysanthemum, Compass, Feather, Frost and Crown rendered in Cycles](examples/previews/presets.png)

- **Try another design.** Immediately after adding a snowflake, press **F9** and click the thumbnail to see larger previews.
- **Change an existing snowflake.** Select it and choose **Object → Change Snowflake Preset**. Only the active snowflake changes. This replaces the shape and ice settings, including any manual edits. The object keeps its name, radius, transforms and assigned material. Press **Ctrl+Z** to undo.
- **Make it your own.** Edit the modifier after choosing a preset. Try lowering the arm count on **Chrysanthemum**, widening the center hole on **Compass** or changing the frost on **Coral**. Use **Cycles → Rendered** to see the ice.

Objects from version 1.4 work directly. For older objects, use **Object → Upgrade Snowflakes** first.

## Choose the interface language

Open **Edit → Preferences → Add-ons**, expand **Snowflakes** and choose **Language**.

- **Auto** follows Blender’s interface language. It uses Russian for a Russian interface and English for other languages.
- **English** and **Russian** override this setting for Snowflakes alone.

The language setting updates the add-on menus, modifier panels, control labels, tooltips and transition options. You can change it without changing the geometry or material settings. The examples ship with English labels and work without the add-on. Existing object and material names stay as saved. The JSON keys use English in both modes.

## Try the examples

[Download the 33 examples](https://github.com/MariaWinged/blender-snowflakes/releases/download/v1.5.0/snowflakes-examples-1.5.0.zip) and extract this separate ZIP. Open any of the four Blender files and select an object to edit it. The node graphs are embedded, so the examples work even without the add-on.

| Blender file | What to explore |
| --- | --- |
| [Snowflakes-E01-E02.blend](examples/pair/Snowflakes-E01-E02.blend) | Two snowflakes in a shared composition and individual close-ups. Press **F12** to render. |
| [Snowflakes-Relief.blend](examples/Snowflakes-Relief.blend) | Three ways to combine raised ridges, etched lines and procedural ice |
| [Snowflakes-Profiles.blend](examples/Snowflakes-Profiles.blend) | Four examples of tapered arms, pyramidal tips and varying thickness |
| [Snowflakes-24.blend](examples/Snowflakes-24.blend) | Nine decorative designs and fifteen designs with rounded branches |

The [example gallery](examples/README.md) links to the JSON settings for each design. The installer includes the nine built-in presets and their thumbnails. The 33 example files and scenes stay in the separate download.

![Twenty-four decorative and rounded snowflakes](examples/gallery.png)

## Shape the snowflake

| Modifier section | What it controls |
| --- | --- |
| **Arm Shape** | Turn **Rounded Arms** on for rounded branches or off for decorative patterns. |
| **Scale and Arms** | Set the radius, arm count (3–24), arm width, overall Z thickness and rotation. |
| **Side Branches** | Adjust the number of branch pairs, their first and last positions, length, angle and taper. |
| **Pattern Shapes** and **Bridges** | Choose leaves, loops or crystals for decorative designs. Adjust the number and curvature of the connecting rings. |
| **Center Hole** | Set the hole diameter as a percentage of the full diameter and the rim width as a percentage of the radius. |

For an **8 mm hole** in a snowflake with a **50 mm radius**, set **Diameter, %** to **8**. A value of zero leaves the original pattern intact. If the design already has a gap in the middle, increase **Core** under **Crystals and Trim**. Tips may extend beyond the nominal radius.

Long branches can overlap when there are many arms. Shorten the branches or move the first pair away from the center. Before 3D printing, check that all parts are connected and the mesh is watertight.

## Taper the arms and sharpen the tips

Open **Tip and Linear Profile**. Pyramidal tips are off by default and all size multipliers start at 1.

- **Pyramid** replaces the decorative tip with a four-sided pyramid. Width and thickness taper to zero at the apex. **Tip Length, %** sets the tip length from 2% to 100% of the arm. At 100%, the whole arm is a pyramid and only the center dimensions apply.
- **Middle Section, %** positions the middle cross-section along the part of the arm before the pyramid. With a 30% tip and a setting of 40%, the middle section lies 28% of the way along the full arm. With the pyramid off, the setting applies to the whole shaft.
- Width scales the base arm width set by **Arm Width**. Height scales the Z thickness set by **Main Arms**. Width and height change linearly and independently between three cross-sections. The height profile also affects the core, which has its own thickness setting.
- **Branch Tip Width** scales the ends of the side branches in series A. A value of 0.5 halves their width at the tip. In series B, changing the arm profile reshapes the shaft while keeping the rounded side branches.

To reproduce [C04 · Facets](examples/profiles/C04.json), enable the pyramid, set the tip length to **27%** and the middle section to **52%**. These multipliers give the snowflake a thick center, a narrow waist and a wider section just before the point.

| Multiplier | Center | Middle | Outer edge |
| --- | ---: | ---: | ---: |
| Width | 2.35 | 0.59 | 1.57 |
| Height | 2.80 | 0.53 | 1.22 |

Where parts meet, adjacent geometry can affect the visible profile. To inspect the arm alone, remove rings and side branches, set **Core** and **Shaft Offset** to zero, and select the rectangular transition.

## Set thickness and transitions

Under **Part Thickness**, adjust the main arms, side branches, bridges, core, tips, inserts, central flower and hole rim. Thickness values are fractions of the radius. **Z Thickness** scales the entire model along Z. A control affects only parts present in the current design.

| Transition | Shape |
| --- | --- |
| **Rectangular** | Vertical steps between parts |
| **Rounded** | A circular arc between adjacent heights |
| **Sinusoidal** | A smooth half-wave with horizontal tangents at both ends |

**Transition Length** sets the width of the transition. In smooth modes, **Detail** controls mesh density. Try 140–180 while editing and 300–400 for fine details. If thin branches or small holes disappear during remeshing, increase the detail level or switch to the rectangular profile.

## Add crystal relief

The controls under **Crystal Relief** change the mesh, so raised details survive a geometry export. They start at zero on older designs.

- **Ridge Height** raises a ridge along both faces of each arm. At 0.5, the shaft is 1.5 times as thick along its centerline. The outermost surface determines the visible height at intersections.
- **Plate Length** sets how far each faceted plate extends from the center. Zero disables the plates. Adjust their width and thickness independently.
- **Diamond Arm Length** adds a slender arm with a diamond-shaped tip between each pair of main arms. Set its length as a fraction of the radius. **Inserts and Flower** controls its thickness.

For a six-armed design, try a ridge height of 0.4, plate length of 0.44, plate width of 0.24, plate thickness of 0.11 and diamond arm length of 0.74.

## Set up ice and surface detail

Use **Cycles** in **Rendered** view. Place an object behind the snowflake or add an HDRI to the World so the facets have something to reflect and refract.

**Ice Material** controls tint, transmission, roughness, index of refraction, frost, surface texture and grain size. Start with an IOR of 1.31. Increase roughness and frost for a matte finish. The ice and pattern controls require the built-in **Ice • Snowflakes** material.

**Crystal Pattern** creates fine surface details in the shader. The pattern uses local coordinates before rotation and scaling, follows the arm count and needs no UV map or external textures. Try [D01 · Polar Night](examples/relief/D01.json) to see the shader and mesh relief together.

- Use **Longitudinal Lines** to trace the ridges, **Angular Lines** to outline the plates and diamonds, and **Tip Facets** to add angular markings near the tips.
- **Growth Bands** and **Band Frequency** set the intensity and frequency of the growth bands across the outer branches. Try 0.3 and 16. Procedural noise breaks up the spacing.
- **Pattern Depth** controls bump strength. **Line Whiteness** adds frost to the lines. **Line Glow** lights up the veins and center. Set whiteness and glow to zero to see the pattern in reflections alone.
- In the Shader Editor, open **Ice • Growth Lines** to edit the procedural masks. **Ice Bump** controls the grain across the entire surface.

Fine shader details are invisible in Solid view and do not appear in STL exports.

## Upgrade existing snowflakes

For objects made with versions 1.0–1.3, select them in Object Mode and use **Object → Upgrade Snowflakes**. The command keeps shape settings, ice settings and custom materials. It replaces the original default material with ice. You can undo the upgrade. Manual edits to the old node graph do not carry over.

## Source, build and tests

- [extension/__init__.py](extension/__init__.py) registers the operators and appends a local copy of the node graph to the Blender file.
- [extension/presets.py](extension/presets.py) defines the nine designs, their English and Russian names and the inputs each preset updates.
- [extension/i18n.py](extension/i18n.py) contains the English and Russian labels and tooltips.
- [extension/nodes.blend](extension/nodes.blend) contains the Geometry Nodes source and profile meshes. To edit the graph, choose **File → Append → nodes.blend → NodeTree → Snowflakes • Generator**, assign the group to a modifier and open the Geometry Nodes editor.
- [extension/blender_manifest.toml](extension/blender_manifest.toml) defines the extension version and Blender compatibility.

Run `python tools/build.py` from the repository root with Python 3.11 or later. If Blender is outside your PATH, pass its executable path with `--blender`. The script checks the add-on files and the nine preset thumbnails against the package manifest in the build script.

To build and validate directly with Blender, run these commands from the repository root.

```sh
blender -b --factory-startup --command extension build --source-dir extension --output-dir .
blender -b --factory-startup --command extension validate procedural_snowflakes-1.5.0.zip
```

After installing the extension in Blender’s local `user_default` repository, run each test in a separate process.

```sh
blender -b --factory-startup --python-exit-code 1 -P tools/test.py
blender -b --factory-startup --python-exit-code 1 -P tools/test_profiles.py
blender -b --factory-startup --python-exit-code 1 -P tools/test_languages.py
blender -b --factory-startup --python-exit-code 1 -P tools/test_presets.py
```

[tools/test.py](tools/test.py) checks object creation, the 24 base designs, center holes and the example scene. [tools/test_profiles.py](tools/test_profiles.py) checks the linear profiles, tips, relief, mesh connectivity and the nine additional examples. It also verifies that toggling the shader pattern leaves the mesh unchanged. [tools/test_languages.py](tools/test_languages.py) checks language changes, saved settings and scene loading. [tools/test_presets.py](tools/test_presets.py) checks the localized names, mesh connectivity, every preset transition and compatibility with an existing scene.

## License

[GNU General Public License v3.0 or later](LICENSE).
