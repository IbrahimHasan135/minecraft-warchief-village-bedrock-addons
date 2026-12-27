#!/usr/bin/env python3
"""Build the opt-in Phase 6 pack with a Bedrock v1 little-endian structure."""

from __future__ import annotations

from zipfile import ZIP_DEFLATED, ZipFile

from tools.structure_nbt import encode
from tools.package_mcaddon import ROOT, read_manifest


SOURCE = ROOT / "worldgen_preview"
STRUCTURE = "structures/ih_warchief/scout_camp.mcstructure"
VERSION = "-".join(map(str, read_manifest(SOURCE)["header"]["version"]))
OUTPUT = ROOT / "dist" / f"Warchief_Village_Scout_Camp_{VERSION}.mcpack"

# Horizontal slices from the ground up. Each row runs west to east.
# A dot is a structure void (-1), so the template never clears a block.
MATERIALS = {
    "C": "cobblestone", "P": "spruce_planks", "D": "dark_oak_planks",
    "T": "crafting_table", "R": "red_wool", "W": "white_wool"
}
LAYERS = [
    ["CCPCC", "CPPPC", "CPPPC", "CPPPC", "CCCCC"],
    ["D...D", "C...C", "....C", "T...C", "DCCCD"],
    ["D...D", ".....", ".....", ".....", "D.D.D"],
    ["D...D", "D...D", "D...D", "D...D", "D.D.D"],
    [".RDR.", ".WDW.", ".RDR.", ".WDW.", ".RDR."],
    ["..D..", "..D..", "..D..", "..D..", "..D.."],
    [".....", ".....", ".....", ".....", "..D.."],
    [".....", ".....", ".....", ".....", "..DW."],
    [".....", ".....", ".....", ".....", "..DRR"],
]


def structure() -> bytes:
    width, height, depth = len(LAYERS[0][0]), len(LAYERS), len(LAYERS[0])
    if any(len(layer) != depth or any(len(row) != width for row in layer) for layer in LAYERS):
        raise ValueError("Each scout camp layer must have the same footprint")

    cells = {
        (x, y, z): ("minecraft:" + MATERIALS[symbol], ())
        for y, layer in enumerate(LAYERS) for z, row in enumerate(layer)
        for x, symbol in enumerate(row) if symbol != "."
    }
    return encode([width, height, depth], cells, {})


def package(output) -> None:
    template = structure()
    with ZipFile(output, "w", ZIP_DEFLATED) as archive:
        for path in sorted(SOURCE.rglob("*.json")):
            archive.write(path, path.relative_to(SOURCE).as_posix())
        archive.writestr(STRUCTURE, template)


if __name__ == "__main__":
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    package(OUTPUT)
    print(f"Created {OUTPUT.relative_to(ROOT)} for test worlds.")
