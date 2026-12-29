"""Generate permanent settlements in the main Behavior Pack. No script placement."""

from __future__ import annotations

import json

from tools.package_mcaddon import ROOT
from tools.settlements import ANCHOR, village, outpost, camp

# One placement per cell across categories, with a separate /locate ID for each size.
PROFILES = (
    (village, ("hamlet", "village", "town"), (4, 5, 3)),
    (outpost, ("watchpost", "outpost", "fortified_outpost"), (5, 5, 3)),
    (camp, ("road_camp", "mercenary_camp", "mercenary_stronghold"), (4, 4, 3)),
)
PLACEMENT = {
    "type": "minecraft:random_spread", "salt": 73924753,
    "spacing": 5, "separation": 3, "spread_type": "linear",
}
BIOME_FILTERS = [
    {"test": "has_biome_tag", "operator": "==", "value": "overworld"},
    {"test": "has_biome_tag", "operator": "!=", "value": "ocean"},
    {"test": "has_biome_tag", "operator": "!=", "value": "river"},
]


def layouts(build, name, size):
    yield name, build(size)
    if build is village:
        yield name + "_green", village(size, variant=1)


def definition(kind, name, **data):
    payload = {"format_version": "1.21.130", "minecraft:" + kind: {
        "description": {"identifier": "warchief:" + name}, **data,
    }}
    return (json.dumps(payload, indent=2) + "\n").encode()


def generate():
    choices = []
    for build, names, weights in PROFILES:
        for size, (name, weight) in enumerate(zip(names, weights, strict=True)):
            elements = []
            for label, site in layouts(build, name, size):
                template = "ih_warchief/" + label
                yield f"structures/{template}.mcstructure", site.binary()
                elements.append({
                    "element": {"element_type": "minecraft:single_pool_element",
                                "location": template, "projection": "rigid"},
                    "weight": 1,
                })
            yield f"worldgen/template_pools/{name}.json", definition("template_pool", name, elements=elements)
            yield f"worldgen/structures/{name}.json", definition(
                "jigsaw", name, start_pool="warchief:" + name, start_jigsaw_name=ANCHOR, max_depth=1,
                step="surface_structures", terrain_adaptation="beard_thin",
                heightmap_projection="world_surface", liquid_settings="ignore_waterlogging",
                start_height={"type": "constant", "value": {"absolute": 0}},
                biome_filters=BIOME_FILTERS,
            )
            choices.append({"structure": "warchief:" + name, "weight": weight})
    yield "worldgen/structure_sets/settlements.json", definition(
        "structure_set", "settlements", placement=PLACEMENT, structures=choices,
    )


def atlas(output):
    """Render locally from the same block layouts. The HTML has no external dependencies."""
    sites = []
    for group, (build, names, weights) in enumerate(PROFILES):
        for size, (name, weight) in enumerate(zip(names, weights, strict=True)):
            for label, layout in layouts(build, name, size):
                palette, cells, people = {}, [], []
                for (x, y, z), (block, states) in layout.cells.items():
                    if block == "minecraft:air":
                        continue
                    if block == "warchief:foundation":
                        people.append([x, y, z, dict(states)["warchief:role"]])
                        block = "minecraft:cobblestone"
                    material = block.removeprefix("minecraft:")
                    cells.append([x, y, z, palette.setdefault(material, len(palette))])
                sites.append(dict(name=name, label=label, size=size, group=group,
                                  width=2 * layout.radius + 1, depth=2 * layout.depth + 1,
                                  weight=weight, palette=list(palette), cells=cells, people=people))
    html = (ROOT / "tools/atlas.html").read_text(encoding="utf-8")
    output.write_text(html.replace("/*SITES*/[]", json.dumps(sites, separators=(",", ":"))), encoding="utf-8")


if __name__ == "__main__":
    from tools.package_mcaddon import main
    main()
