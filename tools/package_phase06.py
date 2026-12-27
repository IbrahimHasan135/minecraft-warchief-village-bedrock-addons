"""Assemble the two optional Phase 6 Behavior Packs, independently of Phase 5."""

from __future__ import annotations

from io import BytesIO
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from tools.package_mcaddon import PACKS, ROOT, read_manifest, should_include
from tools import pack_badges
from tools.settlements import village, outpost, camp

WORLDGEN = ROOT / "phase06/worldgen"
PATROL = ROOT / "phase06/patrol"
SCRIPT = ROOT / "build/phase06/main.js"
BIOMES = ("plains", "savanna", "desert", "taiga", "ice_plains")
# One shared grid for all categories. Each profile also has its own /locate ID.
PROFILES = (
    (village, ("hamlet", "village", "town"), (4, 5, 2)),
    (outpost, ("watchpost", "outpost", "fortified_outpost"), (5, 5, 2)),
    (camp, ("road_camp", "mercenary_camp", "mercenary_stronghold"), (4, 3, 1)),
)
PLACEMENT = {
    "type": "minecraft:random_spread", "salt": 73924753,
    "spacing": 12, "separation": 8, "spread_type": "linear",
}


def definition(kind, name, **data):
    payload = {"format_version": "1.21.130", "minecraft:" + kind: {
        "description": {"identifier": "warchief:" + name}, **data,
    }}
    return (json.dumps(payload, indent=2) + "\n").encode()


def generate():
    choices = []
    for build, names, weights in PROFILES:
        for size, (name, weight) in enumerate(zip(names, weights, strict=True)):
            template = "ih_warchief/" + name
            yield f"structures/{template}.mcstructure", build(size).binary()
            yield f"worldgen/template_pools/{name}.json", definition(
                "template_pool", name, elements=[{
                    "element": {"element_type": "minecraft:single_pool_element",
                                "location": template, "projection": "rigid"},
                    "weight": 1,
                }],
            )
            # Local y=0 is subsoil. Match the walking layer at y=1 to world_surface.
            yield f"worldgen/structures/{name}.json", definition(
                "jigsaw", name, start_pool="warchief:" + name, max_depth=1,
                step="surface_structures", terrain_adaptation="beard_thin",
                heightmap_projection="world_surface", liquid_settings="ignore_waterlogging",
                start_height={"type": "constant", "value": {"absolute": -1}},
                biome_filters=[{"any_of": [{"test": "has_biome_tag", "value": b} for b in BIOMES]}],
            )
            choices.append({"structure": "warchief:" + name, "weight": weight})
    yield "worldgen/structure_sets/settlements.json", definition(
        "structure_set", "settlements", placement=PLACEMENT, structures=choices,
    )


def files(source):
    yield "pack_icon.png", pack_badges.icon(pack_badges.WORLD if source == WORLDGEN else pack_badges.PATROL)
    for path in sorted(source.rglob("*.json")):
        data = path.read_bytes()
        json.loads(data)
        yield path.relative_to(source).as_posix(), data
    if source == WORLDGEN:
        yield "scripts/main.js", SCRIPT.read_bytes()
        yield from generate()


def package(source, output):
    with ZipFile(output, "w") as archive:
        for path, data in files(source):
            if path in archive.namelist():
                raise ValueError(f"Duplicate entry {path}")
            archive.writestr(ZipInfo(path), data, compress_type=ZIP_DEFLATED)
    with ZipFile(output) as archive:
        if damaged := archive.testzip():
            raise ValueError(f"Corrupt entry {damaged}")
        return len(archive.namelist())


def export(source: Path, label: str):
    version = "-".join(map(str, read_manifest(source)["header"]["version"]))
    output = ROOT / "dist" / f"Warchief_Village_{label}_{version}.mcpack"
    output.parent.mkdir(parents=True, exist_ok=True)
    count = package(source, output)
    print(f"Created {output.relative_to(ROOT)} with {count} files.")
    return output


def bundle(output, addons):
    """One import for a clean installation. Keep each pack individually selectable."""
    with ZipFile(output, "w") as archive:
        for folder, label in PACKS:
            root = ROOT / folder
            buf = BytesIO()
            with ZipFile(buf, "w") as core:
                for path in sorted(root.rglob("*")):
                    if path.is_file() and should_include(path):
                        key = path.relative_to(root).as_posix()
                        core.writestr(ZipInfo(key), path.read_bytes(), compress_type=ZIP_DEFLATED)
            archive.writestr(ZipInfo(label + ".mcpack"), buf.getvalue())
        for addon in addons:
            archive.writestr(ZipInfo(addon.name), addon.read_bytes())
    with ZipFile(output) as archive:
        if archive.testzip() or len(set(archive.namelist())) != 4:
            raise ValueError("Incomplete Phase 6 archive")


def atlas(output):
    """Render locally from the same block layouts. The HTML has no external dependencies."""
    sites = []
    for build, names, weights in PROFILES:
        for size, (name, weight) in enumerate(zip(names, weights, strict=True)):
            layout = build(size)
            palette, cells, people = {}, [], []
            for (x, y, z), (block, states) in layout.cells.items():
                if block == "minecraft:air":
                    continue
                if block == "warchief:foundation":
                    people.append([x, y, z, dict(states)["warchief:role"]])
                    block = "minecraft:cobblestone"
                material = block.removeprefix("minecraft:")
                cells.append([x, y, z, palette.setdefault(material, len(palette))])
            sites.append(dict(name=name, width=2 * layout.radius + 1, depth=2 * layout.depth + 1,
                              weight=weight, palette=list(palette), cells=cells, people=people))
    html = (ROOT / "tools/atlas.html").read_text(encoding="utf-8")
    output.write_text(html.replace("/*SITES*/[]", json.dumps(sites, separators=(",", ":"))), encoding="utf-8")


if __name__ == "__main__":
    addons = export(WORLDGEN, "Worldgen"), export(PATROL, "Patrols")
    output = addons[0].with_name(addons[0].stem.replace("_Worldgen_", "_Phase_06_") + ".mcaddon")
    bundle(output, addons)
    print(f"Created {output.relative_to(ROOT)} with 4 packs.")
    preview = output.with_suffix(".html")
    atlas(preview)
    print(f"Created {preview.relative_to(ROOT)} with 9 layouts.")
