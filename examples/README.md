# Snowflake examples

**English** · [Russian](README.ru.md) · [Add-on guide](https://github.com/MariaWinged/blender-snowflakes#readme)

[Download all 33 examples](https://github.com/MariaWinged/blender-snowflakes/releases/download/v1.5.0/snowflakes-examples-1.5.0.zip) and extract the archive. Open any of the four `.blend` files in Blender 5.3 or later. Each includes its own editable Geometry Nodes graph and works without the add-on.

Select a snowflake and open **Modifiers** to change the design. Press **Shift+D** to experiment on a copy. To bring a snowflake into another file, choose **File → Append**, open the example file, choose **Object** and select the snowflake. Blender copies the node graph with the object.

The JSON files record the modifier settings. Their keys match the English labels, regardless of the interface language you choose. Fields omitted from a preset keep their default values. The add-on does not load these files during installation or startup.

## Two snowflakes in one composition

Open [Snowflakes-E01-E02.blend](pair/Snowflakes-E01-E02.blend). Use the scene selector at the top right to switch between the wide shot and the two close-ups. The same objects appear in both views, so edits carry over. Press **F12** to render in Cycles. The materials and background are procedural.

- [E01 · Ice Flower](pair/E01.json) has six broad plates with forked tips and slender, diamond-tipped arms in between.
- [E02 · Star Lace](pair/E02.json) combines four rings, openwork inserts and branching arms.

The Blender file stores the position, scale and tilt of each object.

## Crystal relief

[Snowflakes-Relief.blend](Snowflakes-Relief.blend) contains three objects that share a node graph and have independent settings. To compare the materials, select Cycles, add an environment and switch to Rendered view.

| Settings | Details to look for |
| --- | --- |
| [D01 · Polar Night](relief/D01.json) | Glowing blue veins and bands across the branches |
| [D02 · Facets Up Close](relief/D02.json) | Tall ridges and a deeper surface pattern with the glow turned off |
| [D03 · Winter Forest](relief/D03.json) | Clear ice with fine growth lines for natural lighting |

![Polar Night on a dark blue background](previews/D01.png)

## Pyramidal tips and variable width

Open [Snowflakes-Profiles.blend](Snowflakes-Profiles.blend). Select any of the four snowflakes and adjust **Tip and Linear Profile** in the modifier.

| Settings | Details to look for |
| --- | --- |
| [C01 · Northern Lights](profiles/C01.json) | Short tips, tapered side branches and connecting bridges |
| [C02 · Ice Needles](profiles/C02.json) | A pyramid extending the full length of each arm |
| [C03 · Crystal Arrows](profiles/C03.json) | Sharp tips, rounded branches, sinusoidal transitions and a center hole |
| [C04 · Facets](profiles/C04.json) | A wide, thick center that narrows and then flares out before each tip |

## Decorative and rounded arms

[Snowflakes-24.blend](Snowflakes-24.blend) contains 24 objects with a shared Geometry Nodes graph. Series A has decorative patterns and series B has rounded arms. A05 includes a center hole with a diameter of 8% of the nominal snowflake diameter.

Click a thumbnail to open its [JSON settings](presets/).

|  |  |  |  |
| :--: | :--: | :--: | :--: |
| [![Frost](previews/A01.png)](presets/A01.json)<br>A01 · Frost | [![Flower](previews/A02.png)](presets/A02.json)<br>A02 · Flower | [![Crown](previews/A03.png)](presets/A03.json)<br>A03 · Crown | [![Lace](previews/A04.png)](presets/A04.json)<br>A04 · Lace |
| [![Diamonds](previews/A05.png)](presets/A05.json)<br>A05 · Diamonds | [![North Star](previews/A06.png)](presets/A06.json)<br>A06 · North Star | [![Feather](previews/A07.png)](presets/A07.json)<br>A07 · Feather | [![Pine Needles](previews/A08.png)](presets/A08.json)<br>A08 · Pine Needles |
| [![Leaves](previews/A09.png)](presets/A09.json)<br>A09 · Leaves | [![First Snow](previews/B01.png)](presets/B01.json)<br>B01 · First Snow | [![Little Star](previews/B02.png)](presets/B02.json)<br>B02 · Little Star | [![Arrow](previews/B03.png)](presets/B03.json)<br>B03 · Arrow |
| [![Snowdrift](previews/B04.png)](presets/B04.json)<br>B04 · Snowdrift | [![Sun](previews/B05.png)](presets/B05.json)<br>B05 · Sun | [![Ice Needles](previews/B06.png)](presets/B06.json)<br>B06 · Ice Needles | [![Polar](previews/B07.png)](presets/B07.json)<br>B07 · Polar |
| [![Paws](previews/B08.png)](presets/B08.json)<br>B08 · Paws | [![Sprouts](previews/B09.png)](presets/B09.json)<br>B09 · Sprouts | [![Snowstorm](previews/B10.png)](presets/B10.json)<br>B10 · Snowstorm | [![Trefoil](previews/B11.png)](presets/B11.json)<br>B11 · Trefoil |
| [![Sunbeams](previews/B12.png)](presets/B12.json)<br>B12 · Sunbeams | [![Blizzard](previews/B13.png)](presets/B13.json)<br>B13 · Blizzard | [![Crystal](previews/B14.png)](presets/B14.json)<br>B14 · Crystal | [![Fir Tree](previews/B15.png)](presets/B15.json)<br>B15 · Fir Tree |
