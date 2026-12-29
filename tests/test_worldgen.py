"""Offline checks for the generated Phase 06 packs and their playable layouts."""

from collections import Counter
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from tools import package_mcaddon as core, package_phase06 as packs
from tools.settlements import LOOT, village, camp, outpost


def unpack(data):
    with ZipFile(BytesIO(data)) as archive:
        assert archive.testzip() is None
        assert len(set(archive.namelist())) == len(archive.namelist())
        return {path: archive.read(path) for path in archive.namelist()}


class PackTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        buffer = BytesIO()
        core.bundle(buffer)
        cls.files = unpack(buffer.getvalue())
        cls.generated, cls.assets = [unpack(cls.files[label + ".mcpack"]) for _, label in core.PACKS]

    def test_combined_import_uuids_and_script_entry(self):
        self.assertEqual(set(self.files), {label + ".mcpack" for _, label in core.PACKS})
        bp, rp = [json.loads(pack["manifest.json"]) for pack in (self.generated, self.assets)]
        ids = [part["uuid"] for manifest in (bp, rp) for part in (manifest["header"], *manifest["modules"])]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(bp["dependencies"], [
            {key: rp["header"][key] for key in ("uuid", "version")},
            {"module_name": "@minecraft/server", "version": "2.9.0"},
        ])
        self.assertEqual(rp["dependencies"], [{key: bp["header"][key] for key in ("uuid", "version")}])
        self.assertEqual(rp["header"]["pack_scope"], "world")
        for manifest in (bp, rp):
            self.assertEqual(manifest["header"]["min_engine_version"], [1, 26, 40])
            self.assertEqual(manifest["header"]["version"], [int(n) for n in core.VERSION.split(".")])
            for module in manifest["modules"]:
                self.assertEqual(module["version"], manifest["header"]["version"])
        script, = [mod for mod in bp["modules"] if mod["type"] == "script"]
        for module in ("phase05/attacks", "phase06/main"):
            self.assertIn(f"./{module}.js".encode(), self.generated[script["entry"]])
            self.assertIn("scripts/" + module + ".js", self.generated)
        self.assertIn(b"warchief:populate", self.generated["scripts/phase06/main.js"])
        for (folder, label), pack in zip(core.PACKS, (self.generated, self.assets), strict=True):
            self.assertEqual(core.pack_bytes(folder), self.files[label + ".mcpack"])
            root = core.ROOT / folder
            for path in root.rglob("*"):
                if path.is_file() and core.should_include(path):
                    self.assertEqual(path.read_bytes(), pack[path.relative_to(root).as_posix()])

    def test_jigsaw_templates_remain_available_for_manual_fallback(self):
        def definition(path, kind):
            doc = json.loads(self.generated["worldgen/" + path + ".json"])
            return doc["minecraft:" + kind]

        names = [name for build, names, _ in packs.PROFILES for name in names]
        paths = set()
        for name in names:
            key = "warchief:" + name
            desc = definition("structures/" + name, "jigsaw")
            self.assertEqual(key, desc["description"]["identifier"])
            self.assertEqual(desc["heightmap_projection"], "world_surface")
            self.assertEqual(desc["step"], "surface_structures")
            self.assertEqual(desc["terrain_adaptation"], "beard_thin")
            self.assertEqual(desc["start_height"]["value"]["absolute"], 0)
            self.assertEqual(desc["start_jigsaw_name"], "warchief:floor")
            self.assertEqual([(f["test"], f["operator"], f["value"]) for f in desc["biome_filters"]],
                             [("has_biome_tag", "==", "overworld"), ("has_biome_tag", "!=", "ocean"),
                              ("has_biome_tag", "!=", "river")])
            pool = definition("template_pools/" + name, "template_pool")
            self.assertEqual(desc["start_pool"], pool["description"]["identifier"])
            self.assertEqual(len(pool["elements"]), 2 if name in ("hamlet", "village", "town") else 1)
            for element in pool["elements"]:
                self.assertEqual(element["element"]["element_type"], "minecraft:single_pool_element")
                path = "structures/" + element["element"]["location"].replace(":", "/") + ".mcstructure"
                structure = self.generated[path]
                self.assertTrue(structure.startswith(b"\x0a\x00\x00"))
                self.assertEqual(structure.count(b"JigsawBlock"), 1)
                self.assertEqual(structure.count(desc["start_jigsaw_name"].encode()), 1)
                paths.add(path)
        self.assertEqual(len(paths), 12)
        self.assertEqual(len([k for k in self.generated if k.endswith(".mcstructure")]), 24)
        self.assertEqual(len([k for k in self.generated if k.startswith("structures/warchief/ih_warchief_feature/")]), 12)
        self.assertFalse(any(path.startswith("worldgen/structure_sets/") for path in self.generated))

    def test_feature_rules_have_independent_rates_and_templates(self):
        names = [name for build, names, _ in packs.PROFILES for name in names]
        expected = {
            "hamlet": (1, 7), "village": (1, 11), "town": (1, 13),
            "watchpost": (1, 3), "outpost": (1, 4),
            "fortified_outpost": (1, 6), "road_camp": (1, 17),
            "mercenary_camp": (1, 19), "mercenary_stronghold": (1, 23),
        }
        for name in names:
            rule = json.loads(self.generated[f"feature_rules/{name}_rule.json"])["minecraft:feature_rules"]
            feature = json.loads(self.generated[f"features/{name}_feature.json"])["minecraft:weighted_random_feature"]
            self.assertEqual(rule["description"], {
                "identifier": f"warchief:{name}_rule",
                "places_feature": f"warchief:{name}_feature",
            })
            self.assertEqual(rule["distribution"]["scatter_chance"], {
                "numerator": expected[name][0], "denominator": expected[name][1],
            })
            self.assertEqual(feature["description"]["identifier"], f"warchief:{name}_feature")
            for child, weight in feature["features"]:
                self.assertEqual(weight, 1)
                template = json.loads(self.generated[
                    f"features/{child.removeprefix('warchief:')}.json"
                ])["minecraft:structure_template_feature"]
                self.assertTrue(template["structure_name"].startswith("warchief:"))
                self.assertEqual(template["adjustment_radius"], 8)
                self.assertEqual(template["facing_direction"], "random")
                self.assertEqual(template["constraints"], {"grounded": {}})
                path = "structures/" + template["structure_name"].replace(":", "/") + ".mcstructure"
                self.assertIn(path, self.generated)
                self.assertNotIn(b"JigsawBlock", self.generated[path])

    def test_atlas_shows_the_same_layouts(self):
        with TemporaryDirectory() as temp:
            output = Path(temp) / "preview.html"
            packs.atlas(output)
            html = output.read_text(encoding="utf-8")
            profiles, _ = json.JSONDecoder().raw_decode(html.split("const sites=", 1)[1])
            self.assertEqual([site["name"] for site in profiles], [
                name for build, names, _ in packs.PROFILES for name in names for _ in range(2 if build == village else 1)])
            self.assertEqual([len(site["people"]) for site in profiles], [4, 4, 8, 8, 14, 14, 3, 6, 10, 2, 4, 9])
            self.assertNotIn("https://", html)

    def test_tick_and_loot_references(self):
        block = json.loads(self.generated["blocks/ih_warchief/foundation.json"])["minecraft:block"]
        self.assertEqual(block["description"]["identifier"], "warchief:foundation")
        self.assertEqual(set(block["description"]["states"]["warchief:role"]),
                         {"empty", "resident", "farmer", "librarian", "soldier", "captain", "guard", "mercenary"})
        self.assertIn("warchief:populate", block["components"])
        self.assertTrue(block["components"]["minecraft:tick"]["looping"])
        self.assertEqual(json.loads(self.generated[block["components"]["minecraft:loot"]])["pools"], [])
        self.assertNotIn(b"emerald", self.generated[LOOT])
        self.assertNotIn(b"emerald", self.generated["scripts/phase06/main.js"])

    def test_patrol_is_one_native_rule_per_difficulty(self):
        path = "spawn_rules/pillager_patrol.json"
        self.assertEqual({k for k in self.generated if k.startswith("spawn_rules/")}, {path})
        rule = json.loads(self.generated[path])["minecraft:spawn_rules"]
        self.assertEqual(rule["description"], {"identifier": "minecraft:pillager_patrol", "population_control": "pillager"})
        self.assertEqual(len(rule["conditions"]), 3)
        for condition, (difficulty, lo, hi) in zip(rule["conditions"], [("easy", 2, 3), ("normal", 2, 4), ("hard", 3, 5)]):
            self.assertEqual(condition["minecraft:difficulty_filter"], {"min": difficulty, "max": difficulty})
            self.assertEqual(condition["minecraft:world_age_filter"], {"min": 6000})
            self.assertEqual(condition["minecraft:delay_filter"], {
                "identifier": "minecraft:pillager_patrol_" + difficulty, "min": 240, "max": 360, "spawn_chance": 25,
            })
            self.assertEqual(condition["minecraft:mob_event_filter"]["event"], "minecraft:pillager_patrols_event")
            self.assertEqual(condition["minecraft:distance_filter"], {"min": 24, "max": 48})
            self.assertEqual(condition["minecraft:brightness_filter"]["max"], 7)
            self.assertIn("minecraft:player_in_village_filter", condition)
            self.assertEqual(condition["minecraft:herd"], {
                "min_size": lo, "max_size": hi, "initial_event": "minecraft:promote_to_patrol_captain",
                "event": "minecraft:spawn_as_patrol_follower", "initial_event_count": 1, "event_skip_count": 1,
            })


def neighbors(x, z):
    return {(x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)}


def paths(site, start, level):
    """Conservative two-block clearance, with doors open. Ignores AI and outside terrain."""
    free = {"minecraft:air", "minecraft:wooden_door", "minecraft:ladder"}
    seen, stack = set(), [start]
    while stack:
        x, z = stack.pop()
        if (x, z) in seen or site.get(x, level, z) in (None, "minecraft:air", "minecraft:water"):
            continue
        if not all(site.get(x, level + h, z) in free for h in (1, 2)):
            continue
        seen.add((x, z))
        stack.extend(neighbors(x, z) - seen)
    return seen


class LayoutTest(unittest.TestCase):
    def test_floor_anchor_is_centered_at_zero_in_every_encoded_layout(self):
        for build, names, _ in packs.PROFILES:
            for size, name in enumerate(names):
                for label, site in packs.layouts(build, name, size):
                    with self.subTest(template=label), patch("tools.settlements.encode") as encode:
                        site.binary()
                        dims, cells, entities = encode.call_args.args
                        center = (site.radius, 0, site.depth)
                        self.assertLessEqual(max(dims[0], dims[2]), 16 * packs.PLACEMENT["separation"])
                        self.assertEqual([p for p, (b, _) in cells.items() if b == "minecraft:jigsaw"], [center])
                        self.assertIn(b"warchief:floor", b"".join(entities[center]))
                        self.assertIn(b"minecraft:cobblestone", b"".join(entities[center]))
                        for (x, y, z), (block, _) in site.cells.items():
                            if (x, y, z) != (0, 0, 0):
                                self.assertEqual(cells[x + site.radius, y, z + site.depth][0], block)
                            self.assertGreaterEqual(y, 0)
                            if block == "warchief:foundation":
                                self.assertEqual(site.get(x, y + 1, z), "minecraft:air")
                                self.assertEqual(site.get(x, y + 2, z), "minecraft:air")

    def test_clear_access_to_markers_and_both_gates(self):
        for build, counts in [(village, [4, 8, 14]), (outpost, [3, 6, 10]), (camp, [2, 4, 9])]:
            for size, count in enumerate(counts):
                with self.subTest(profile=build.__name__, size=size):
                    site = build(size)
                    x, z = (site.radius, 0) if build == village else (0, site.depth)
                    reachable = paths(site, (x, z), 0)
                    self.assertIn((-x, -z), reachable)
                    self.assertTrue(set(site.doors) <= reachable)
                    roles = Counter()
                    for (x, y, z), (block, states) in site.cells.items():
                        if block != "warchief:foundation":
                            continue
                        role = dict(states)["warchief:role"]
                        roles[role] += 1
                        self.assertEqual(site.get(x, y + 1, z), "minecraft:air")
                        self.assertEqual(site.get(x, y + 2, z), "minecraft:air")
                        if role != "captain":
                            self.assertEqual(y, 0)
                            self.assertIn((x, z), reachable, (role, x, z))
                    expected = {village: {"farmer": 1, "librarian": 1, "resident": count - 3, "soldier": 1},
                                outpost: {"captain": 1, "guard": count - 1}, camp: {"mercenary": count}}
                    self.assertEqual(roles, expected[build])

    def test_village_beds_doors_farms_and_workstations(self):
        for size, houses in enumerate([3, 5, 9]):
            self.assertNotEqual(village(size).cells, village(size, 1).cells)
            for variant in (0, 1):
                with self.subTest(size=size, variant=variant):
                    self.check_village(village(size, variant), houses, size)

    def check_village(self, site, houses, size):
        self.assertEqual(len(site.doors), houses)
        reachable = paths(site, (site.radius, 0), 0)
        tally = Counter(block for block, _ in site.cells.values())
        self.assertEqual(tally["minecraft:bell"], 1)
        self.assertTrue(set(site.doors) <= reachable)
        self.assertEqual(tally["minecraft:carrots"], 5 * (size + 1))
        self.assertEqual(tally["minecraft:farmland"], 20 * (size + 1))
        self.assertEqual(tally["minecraft:water"], 1 + 5 * (size + 1))
        self.assertEqual(tally["minecraft:bed"], 2 * [6, 10, 20][size])
        self.assertIn((0, 0), reachable)
        self.assertEqual(site.get(0, 0, 4), "minecraft:water")
        self.assertEqual(site.get(0, 4, 4), "minecraft:oak_planks")
        self.assertEqual(tally["warchief:foundation"], (4, 8, 14)[size])
        self.assertEqual(tally["minecraft:brick_block"], 0)
        self.assertEqual(tally["minecraft:wooden_door"], 2 * houses)
        jobs = {"composter", "lectern", "smithing_table", "blast_furnace", "fletching_table",
                "grindstone", "stonecutter_block", "smoker", "cartography_table"}
        self.assertEqual(sum(tally["minecraft:" + job] for job in jobs), houses)
        for (x, y, z), (block, states) in site.cells.items():
            if block == "warchief:foundation":
                self.assertIn((x, z), reachable)
            if block.removeprefix("minecraft:") in jobs:
                self.assertTrue(neighbors(x, z) & reachable)
            if block == "minecraft:bed":
                self.assertIn((x, y, z), site.entities)
                self.assertTrue(neighbors(x, z) & reachable)
                if not dict(states)["head_piece_bit"]:
                    dz = {0: 1, 2: -1}[dict(states)["direction"]]
                    pair, bits = site.cells[x, y, z + dz]
                    self.assertEqual(pair, block)
                    self.assertTrue(dict(bits)["head_piece_bit"])

    def test_tower_climb_captain_and_supply_chests(self):
        for size in range(3):
            site = outpost(size)
            courtyard = paths(site, (0, site.depth), 0)
            ladder = sorted((y, x, z) for (x, y, z), (block, _) in site.cells.items() if block == "minecraft:ladder")
            deck, lx, lz = ladder[-1]
            self.assertIn((lx, lz), courtyard)
            self.assertEqual(ladder, [(y, lx, lz) for y in range(1, deck + 1)])
            for x in (-3, 3):
                for z in (lz - 1, lz + 5):
                    for y in range(deck + 1, deck + 4):
                        self.assertEqual(site.get(x, y, z), "minecraft:dark_oak_log")
            for y, x, z in ladder:
                self.assertIn(site.get(x, y, z - 1), {"minecraft:dark_oak_log", "minecraft:dark_oak_planks"})
            gallery = paths(site, (lx, lz), deck)
            self.assertEqual(len(site.entities), 1 + int(size == 2))
            for (x, y, z), (block, states) in site.cells.items():
                if dict(states).get("warchief:role") == "captain":
                    self.assertEqual(y, deck)
                    self.assertIn((x, z), gallery)
                if block == "minecraft:chest":
                    self.assertIn(LOOT.encode(), b"".join(site.entities[x, y, z]))
                    self.assertEqual(site.get(x, y + 1, z), "minecraft:air")
                    self.assertTrue(neighbors(x, z) & (courtyard if y == 1 else gallery))

    def test_camps_have_no_free_loot_or_village_pois(self):
        for size, tents in enumerate([1, 2, 5]):
            site = camp(size)
            names = Counter(name for name, _ in site.cells.values())
            self.assertFalse(site.entities)
            self.assertEqual(names["minecraft:campfire"], 1)
            for (x, _, z), (name, _) in site.cells.items():
                if name == "minecraft:campfire":
                    for dx, dz in neighbors(x, z):
                        self.assertEqual(site.get(dx, 1, dz), "minecraft:iron_bars")
            self.assertEqual(names["minecraft:crafting_table"], tents)
            for name in ("chest", "bed", "bell", "emerald_block"):
                self.assertEqual(names["minecraft:" + name], 0)
