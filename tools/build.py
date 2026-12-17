# SPDX-License-Identifier: GPL-3.0-or-later
"""Build a Blender extension without shipping the separate examples."""

import argparse
from pathlib import Path
import subprocess
import tomllib
import zipfile


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "extension"
FILES = {"__init__.py", "i18n.py", "presets.py", "nodes.blend", "blender_manifest.toml", "LICENSE"}


FILES.update(f"icons/{name}.png" for name in (
    "star", "lace", "fir", "coral", "chrysanthemum", "compass", "feather", "frost", "crown",
))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--blender", default="blender", help="Path to Blender 5.3+")
    parser.add_argument("--out", type=Path, default=ROOT)
    options = parser.parse_args()
    options.out.mkdir(parents=True, exist_ok=True)
    with (SOURCE / "blender_manifest.toml").open("rb") as stream:
        manifest = tomllib.load(stream)
    filename = f"{manifest['id']}-{manifest['version']}.zip"
    target = options.out.resolve() / filename
    cli = [options.blender, "-b", "--factory-startup", "--command", "extension"]
    subprocess.run(cli + ["build", "--source-dir", str(SOURCE),
                          "--output-filepath", str(target)], check=True)
    with zipfile.ZipFile(target) as package:
        if set(package.namelist()) != FILES or package.testzip():
            raise ValueError("Unexpected package contents")
    subprocess.run(cli + ["validate", str(target)], check=True)
    print(target)


if __name__ == "__main__":
    main()
