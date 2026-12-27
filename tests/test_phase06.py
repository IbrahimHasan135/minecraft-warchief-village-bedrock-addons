"""Validate the packaged worldgen preview without changing dist or opening a world."""

import json
import unittest
from io import BytesIO
from zipfile import ZipFile

from tools import package_mcaddon as core
from tools import package_scout_camp as camp


class ScoutCampTest(unittest.TestCase):
    def setUp(self):
        buffer = BytesIO()
        camp.package(buffer)
        with ZipFile(buffer) as archive:
            self.assertIsNone(archive.testzip())
            self.files = {name: archive.read(name) for name in archive.namelist()}

    def test_preview_is_opt_in_and_has_unique_ids(self):
        self.assertEqual(set(self.files), {
            "manifest.json", "feature_rules/scout_camp_rule.json",
            "features/scout_camp_feature.json", camp.STRUCTURE,
        })
        manifest = json.loads(self.files["manifest.json"])
        header, (module,) = manifest["header"], manifest["modules"]
        self.assertEqual(module["type"], "data")
        self.assertEqual(header["version"], module["version"])
        self.assertEqual(header["min_engine_version"], [1, 26, 40])
        self.assertNotIn("dependencies", manifest)
        uuids = [header["uuid"], module["uuid"]]
        for folder, _ in core.PACKS:
            root = core.ROOT / folder
            self.assertNotIn(root, camp.SOURCE.parents)
            self.assertFalse(any(root.rglob("*scout_camp*")))
            other = core.read_manifest(root)
            uuids.extend(part["uuid"] for part in [other["header"], *other["modules"]])
        self.assertEqual(len(uuids), len(set(uuids)))

    def test_single_plains_attempt_resolves_to_packaged_structure(self):
        rule = json.loads(self.files["feature_rules/scout_camp_rule.json"])["minecraft:feature_rules"]
        feature = json.loads(self.files["features/scout_camp_feature.json"])["minecraft:structure_template_feature"]
        self.assertEqual(rule["description"]["places_feature"], feature["description"]["identifier"])
        self.assertEqual(feature["description"]["identifier"], "warchief:scout_camp_feature")
        self.assertEqual(rule["conditions"]["placement_pass"], "surface_pass")
        self.assertEqual(rule["conditions"]["minecraft:biome_filter"], [
            {"test": "has_biome_tag", "operator": "==", "value": "plains"}
        ])
        self.assertEqual(rule["distribution"], {
            "iterations": 1, "scatter_chance": {"numerator": 1, "denominator": 128},
            "coordinate_eval_order": "zxy", "x": 8, "z": 8,
            "y": "query.heightmap(variable.worldx, variable.worldz)"
        })
        path = "structures/" + feature["structure_name"].replace(":", "/") + ".mcstructure"
        self.assertTrue(self.files[path].startswith(b"\x0a\x00\x00"))
        self.assertTrue(feature["rotate_around_center"])
        self.assertEqual(feature["ground_level"], 0)
        self.assertEqual(feature["adjustment_radius"], 0)
        self.assertEqual(feature["constraints"], {
            "grounded": {}, "unburied": {}, "leveled": {"max_steepness": 0},
            "block_intersection": {
                "block_allowlist": ["minecraft:air"],
                "only_check_intersection_for_motion_blocking_blocks": False,
            },
        })

    def test_small_solid_base_and_passive_materials_only(self):
        self.assertEqual(len(camp.LAYERS), 9)
        self.assertTrue(all(len(layer) == 5 for layer in camp.LAYERS))
        self.assertTrue(all(len(row) == 5 for layer in camp.LAYERS for row in layer))
        self.assertNotIn(".", "".join(camp.LAYERS[0]))
        self.assertEqual(set(camp.MATERIALS.values()), {
            "spruce_planks", "dark_oak_planks", "cobblestone", "crafting_table", "red_wool", "white_wool"
        })
        self.assertNotIn(b"minecraft:air", self.files[camp.STRUCTURE])
