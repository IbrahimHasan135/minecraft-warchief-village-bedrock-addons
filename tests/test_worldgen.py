"""Offline checks for the generated Phase 06 packs and their playable layouts."""

from collections import Counter
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from tools import package_mcaddon as core, package_phase06 as packs
from tools.settlements import LOOT, village, camp, outpost


def unpack(source):
    buf = BytesIO()
    packs.package(source, buf)
    with ZipFile(buf) as archive:
        return {path: archive.read(path) for path in archive.namelist()}


class PackTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.generated = unpack(packs.WORLDGEN)
        cls.patrol = unpack(packs.PATROL)

    def test_isolation_uuids_and_script_entry(self):
        bp, rp = [core.read_manifest(core.ROOT / path) for path, _ in core.PACKS]
        gen, patrol = [json.loads(pack["manifest.json"]) for pack in (self.generated, self.patrol)]
        ids = [part["uuid"] for manifest in (bp, rp, gen, patrol)
               for part in (manifest["header"], *manifest["modules"])]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(gen["dependencies"], [
            {key: bp["header"][key] for key in ("uuid", "version")},
            {"module_name": "@minecraft/server", "version": "2.9.0"},
        ])
        self.assertNotIn("dependencies", patrol)
        for manifest in (gen, patrol):
            self.assertEqual(manifest["header"]["min_engine_version"], [1, 26, 40])
            for module in manifest["modules"]:
                self.assertEqual(module["version"], manifest["header"]["version"])
        script, = [mod for mod in gen["modules"] if mod["type"] == "script"]
        self.assertIn(b"warchief:populate", self.generated[script["entry"]])
        self.assertFalse(any(path.startswith(("entities/", "trading/", "spawn_rules/")) for path in self.generated))

    def test_shared_grid_resolves_all_nine_profiles(self):
        def definition(path, kind):
            doc = json.loads(self.generated["worldgen/" + path + ".json"])
            return doc["minecraft:" + kind]

        grid = definition("structure_sets/settlements", "structure_set")
        self.assertEqual(grid["placement"]["type"], "minecraft:random_spread")
        self.assertGreater(grid["placement"]["spacing"], grid["placement"]["separation"])
        self.assertEqual(grid["placement"]["spacing"], 12)
        self.assertEqual(len(grid["structures"]), 9)
        self.assertEqual([s["weight"] for s in grid["structures"]], [4, 5, 2, 5, 5, 2, 4, 3, 1])
        paths = set()
        for choice in grid["structures"]:
            key = choice["structure"]
            self.assertTrue(key.startswith("warchief:"))
            name = key.split(":")[1]
            desc = definition("structures/" + name, "jigsaw")
            self.assertEqual(key, desc["description"]["identifier"])
            self.assertEqual(desc["heightmap_projection"], "world_surface")
            self.assertEqual(desc["step"], "surface_structures")
            self.assertEqual(desc["terrain_adaptation"], "beard_thin")
            self.assertEqual(desc["start_height"]["value"]["absolute"], -1)
            self.assertEqual({f["value"] for f in desc["biome_filters"][0]["any_of"]},
                             {"plains", "savanna", "taiga", "ice_plains", "desert"})
            pool = definition("template_pools/" + name, "template_pool")
            self.assertEqual(desc["start_pool"], pool["description"]["identifier"])
            element, = pool["elements"]
            self.assertEqual(element["element"]["element_type"], "minecraft:single_pool_element")
            path = "structures/" + element["element"]["location"] + ".mcstructure"
            self.assertTrue(self.generated[path].startswith(b"\x0a\x00\x00"))
            paths.add(path)
        self.assertEqual(len(paths), 9)
        self.assertEqual(paths, {k for k in self.generated if k.endswith(".mcstructure")})

    def test_combined_import_keeps_each_pack_independent(self):
        with TemporaryDirectory() as temp:
            inputs = [Path(temp) / (name + ".mcpack") for name in ("Worldgen", "Patrols")]
            for source, path in zip((packs.WORLDGEN, packs.PATROL), inputs):
                packs.package(source, path)
            buffer = BytesIO()
            packs.bundle(buffer, inputs)
            with ZipFile(buffer) as archive:
                for path in inputs:
                    self.assertEqual(archive.read(path.name), path.read_bytes())
                for folder, label in core.PACKS:
                    root = core.ROOT / folder
                    with ZipFile(BytesIO(archive.read(label + ".mcpack"))) as inner:
                        self.assertIsNone(inner.testzip())
                        self.assertEqual({key: inner.read(key) for key in inner.namelist()}, {
                            path.relative_to(root).as_posix(): path.read_bytes()
                            for path in root.rglob("*") if path.is_file() and core.should_include(path)
                        })

    def test_atlas_shows_the_same_layouts(self):
        with TemporaryDirectory() as temp:
            output = Path(temp) / "preview.html"
            packs.atlas(output)
            html = output.read_text(encoding="utf-8")
            profiles, _ = json.JSONDecoder().raw_decode(html.split("const sites=", 1)[1])
            self.assertEqual([site["name"] for site in profiles], [
                name for _, names, _ in packs.PROFILES for name in names])
            self.assertEqual([len(site["people"]) for site in profiles], [3, 7, 13, 3, 6, 10, 2, 4, 9])
            self.assertNotIn("https://", html)

    def test_tick_and_loot_references(self):
        block = json.loads(self.generated["blocks/ih_warchief/foundation.json"])["minecraft:block"]
        self.assertEqual(block["description"]["identifier"], "warchief:foundation")
        self.assertEqual(set(block["description"]["states"]["warchief:role"]),
                         {"empty", "resident", "farmer", "librarian", "captain", "guard", "mercenary"})
        self.assertIn("warchief:populate", block["components"])
        self.assertTrue(block["components"]["minecraft:tick"]["looping"])
        self.assertEqual(json.loads(self.generated[block["components"]["minecraft:loot"]])["pools"], [])
        self.assertNotIn(b"emerald", self.generated[LOOT])
        self.assertNotIn(b"emerald", self.generated["scripts/main.js"])

    def test_patrol_is_one_native_rule_per_difficulty(self):
        path = "spawn_rules/pillager_patrol.json"
        self.assertEqual({k for k in self.patrol if k.endswith(".json")}, {"manifest.json", path})
        rule = json.loads(self.patrol[path])["minecraft:spawn_rules"]
        self.assertEqual(rule["description"], {"identifier": "minecraft:pillager_patrol", "population_control": "pillager"})
        self.assertEqual(len(rule["conditions"]), 3)
        for condition, (difficulty, lo, hi) in zip(rule["conditions"], [("easy", 2, 5), ("normal", 2, 8), ("hard", 3, 10)]):
            self.assertEqual(condition["minecraft:difficulty_filter"], {"min": difficulty, "max": difficulty})
            self.assertEqual(condition["minecraft:world_age_filter"], {"min": 6000})
            self.assertEqual(condition["minecraft:delay_filter"], {
                "identifier": "minecraft:pillager_patrol_" + difficulty, "min": 300, "max": 420, "spawn_chance": 20,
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
    def test_clear_access_to_markers_and_both_gates(self):
        for build, counts in [(village, [3, 7, 13]), (outpost, [3, 6, 10]), (camp, [2, 4, 9])]:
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
                    expected = {village: {"farmer": 1, "librarian": 1, "resident": count - 2},
                                outpost: {"captain": 1, "guard": count - 1}, camp: {"mercenary": count}}
                    self.assertEqual(roles, expected[build])

    def test_village_beds_doors_farms_and_workstations(self):
        for size, houses in enumerate([3, 5, 9]):
            site = village(size)
            self.assertEqual(len(site.doors), houses)
            reachable = paths(site, (site.radius, 0), 0)
            tally = Counter(block for block, _ in site.cells.values())
            self.assertEqual(tally["minecraft:bell"], 1)
            self.assertEqual(tally["minecraft:carrots"], 24)
            self.assertEqual(tally["minecraft:water"], 1)
            self.assertEqual(tally["minecraft:bed"], 4 * houses)
            self.assertEqual(tally["minecraft:wooden_door"], 2 * houses)
            jobs = {"composter", "lectern", "smithing_table", "blast_furnace", "fletching_table",
                    "grindstone", "stonecutter_block", "smoker", "cartography_table"}
            self.assertEqual(sum(tally["minecraft:" + job] for job in jobs), houses)
            for (x, y, z), (block, states) in site.cells.items():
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
