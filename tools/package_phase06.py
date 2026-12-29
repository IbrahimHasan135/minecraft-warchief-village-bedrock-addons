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
    # Kept as a reference for manual Jigsaw fallback calculations. The natural
    # generator is Feature Rules; this legacy structure set is not packaged.
    "spacing": 7, "separation": 3, "spread_type": "linear",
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


def definition(kind, name, format_version="1.21.130", **data):
    payload = {"format_version": format_version, "minecraft:" + kind: {
        "description": {"identifier": "warchief:" + name}, **data,
    }}
    return (json.dumps(payload, indent=2) + "\n").encode()


FEATURE_RATES = {
    # Pillager locations are the most common, villages follow, camps are rare.
    # Pillager rates inherit the previous village proof rates. Village is
    # lower, and mercenary is lower again, so hostile posts remain the most
    # visible natural settlements without making every chunk crowded.
    # Use prime denominators for village and mercenary tiers. They share no
    # simple factors with the pillager denominators (3, 4, 6), reducing a
    # repeating alignment pattern between independent Feature Rules.
    "hamlet": (1, 7),
    "village": (1, 11),
    "town": (1, 13),
    "watchpost": (1, 3),
    "outpost": (1, 4),
    "fortified_outpost": (1, 6),
    "road_camp": (1, 17),
    "mercenary_camp": (1, 19),
    "mercenary_stronghold": (1, 23),
}


def structure_template_feature(identifier, template):
    return definition("structure_template_feature", identifier, format_version="1.20.30",
        # Feature placement uses a plain template. Jigsaw anchors are kept in
        # the separate manual-fallback copy and must not be part of grounded
        # feature placement.
        structure_name="warchief:ih_warchief_feature/" + template,
        adjustment_radius=8,
        facing_direction="random",
        constraints={"grounded": {}},
    )


def weighted_feature(identifier, children):
    return definition("weighted_random_feature", identifier, format_version="1.13.0",
        features=[["warchief:" + child, weight] for child, weight in children],
    )


def feature_rule(name, rate):
    numerator, denominator = rate
    payload = json.loads(definition("feature_rules", name + "_rule", format_version="1.13.0",
        conditions={
            "placement_pass": "surface_pass",
            "minecraft:biome_filter": BIOME_FILTERS,
        },
        distribution={
            "iterations": 1,
            "scatter_chance": {"numerator": numerator, "denominator": denominator},
            "x": {"distribution": "uniform", "extent": [0, 15]},
            "y": "query.heightmap(variable.worldx, variable.worldz)",
            "z": {"distribution": "uniform", "extent": [0, 15]},
        },
    ))
    payload["minecraft:feature_rules"]["description"]["places_feature"] = "warchief:" + name + "_feature"
    return (json.dumps(payload, indent=2) + "\n").encode()


def generate():
    for build, names, weights in PROFILES:
        for size, (name, weight) in enumerate(zip(names, weights, strict=True)):
            elements = []
            for label, site in layouts(build, name, size):
                template = "warchief:ih_warchief/" + label
                yield f"structures/{template.replace(':', '/')}.mcstructure", site.binary()
                yield f"structures/warchief/ih_warchief_feature/{label}.mcstructure", site.binary(anchor=False)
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
            for label, _ in layouts(build, name, size):
                yield f"features/{label}_template.json", structure_template_feature(
                    label + "_template", label
                )
            children = [(label + "_template", 1) for label, _ in layouts(build, name, size)]
            yield f"features/{name}_feature.json", weighted_feature(name + "_feature", children)
            yield f"feature_rules/{name}_rule.json", feature_rule(name, FEATURE_RATES[name])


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
