"""Original Phase 6 layouts. Y=0 is the walking surface, +Z points south."""

from __future__ import annotations

from tools.structure_nbt import BYTE, encode, tag, value

LOOT = "loot_tables/chests/ih_warchief/stores.json"
FACING = "minecraft:cardinal_direction"


class Site:
    def __init__(self, radius: int, depth: int | None = None):
        self.radius = radius
        self.depth = depth or radius
        self.cells = {}
        self.entities = {}
        self.doors = []
        # Taper the corners. Leave space above the open yard for world generation.
        for x in range(-radius, radius + 1):
            for z in range(-self.depth, self.depth + 1):
                if abs(x) + abs(z) > radius + self.depth - 3:
                    continue
                self.put(x, -1, z, "dirt")
                self.put(x, 0, z, "grass_block")
                for y in range(1, 4):
                    self.put(x, y, z, "air")

    def put(self, x, y, z, name, **states):
        if abs(x) > self.radius or abs(z) > self.depth or y < -1:
            raise ValueError((x, y, z, name))
        if ":" not in name:
            name = "minecraft:" + name
        if self.get(x, y, z) == "warchief:foundation" or (x, y, z) in self.entities:
            raise ValueError(f"Overwritten marker or block entity at {(x, y, z)}")
        self.cells[x, y, z] = (name, tuple(sorted(states.items())))

    def get(self, x, y, z):
        return self.cells.get((x, y, z), (None,))[0]

    def fill(self, x1, y1, z1, x2, y2, z2, name, **states):
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                for y in range(y1, y2 + 1):
                    self.put(x, y, z, name, **states)

    def marker(self, x, z, role, y=0):
        self.put(x, y, z, "warchief:foundation", **{"warchief:role": role})

    def lamp(self, x, z):
        self.put(x, 1, z, "stone_bricks")
        self.fill(x, 2, z, x, 3, z, "spruce_fence")
        self.put(x, 4, z, "lantern", hanging=False)

    def flag(self, x, y, z, color, trim, direction=1):
        self.fill(x, y, z, x, y + 3, z, "spruce_fence")
        for i in (1, 2):
            self.fill(x + i * direction, y + 2, z, x + i * direction, y + 3, z, color)
        self.put(x + direction, y + 2, z, trim)
        self.put(x + 3 * direction, y + 3, z, trim)

    def chest(self, x, y, z):
        self.put(x, y, z, "chest", **{FACING: "south"})
        self.entities[x, y, z] = [value("id", "Chest"), value("LootTable", LOOT)]

    def bed(self, x, z, dz, color):
        for head in (False, True):
            pos = x, 1, z + dz * int(head)
            self.put(*pos, "bed", direction=0 if dz == 1 else 2,
                     head_piece_bit=head, occupied_bit=False)
            self.entities[pos] = [value("id", "Bed"), tag(BYTE, "color", bytes([color]))]

    def binary(self) -> bytes:
        r = self.radius
        height = max(y for x, y, z in self.cells) + 2

        def translate(mapping):
            return {(x + r, y + 1, z + self.depth): data for (x, y, z), data in mapping.items()}

        return encode([2 * r + 1, height, 2 * self.depth + 1], translate(self.cells), translate(self.entities))


def cottage(site, x, z, sign, kind, style):
    """Door faces the street to the north (-1) or south (+1)."""
    put, fill = site.put, site.fill
    roof, wall, beam = [
        ("spruce", "oak_planks", "oak_log"),
        ("dark_oak", "white_terracotta", "spruce_log"),
        ("brick", "birch_planks", "stripped_oak_log"),
    ][style % 3]
    fill(x - 3, -1, z - 3, x + 3, 0, z + 3, "cobblestone")
    fill(x - 2, 0, z - 2, x + 2, 0, z + 2, "oak_planks")
    fill(x - 2, 1, z - 2, x + 2, 6, z + 2, "air")
    for side in (-3, 3):
        fill(x + side, 1, z - 3, x + side, 3, z + 3, wall)
        fill(x - 3, 1, z + side, x + 3, 3, z + side, wall)
        for end in (-3, 3):
            fill(x + side, 1, z + end, x + side, 4, z + end, beam, pillar_axis="y")
        fill(x + side, 2, z - 1, x + side, 2, z + 1, "glass_pane")
        for dx in (-2, 2):
            put(x + dx, 2, z + side, "glass_pane")
        for dy in range(3):
            fill(x - 2 + dy, 4 + dy, z + side, x + 2 - dy, 4 + dy, z + side, wall)
        put(x, 5, z + side, "glass_pane")
    # Pitched roofs, overhanging eaves and a capped ridge.
    for dx in range(-4, 5):
        y = 7 - abs(dx)
        if not dx:
            fill(x, y, z - 4, x, y, z + 4, roof + "_planks" if roof != "brick" else "brick_block")
        else:
            fill(x + dx, y, z - 4, x + dx, y, z + 4, roof + "_stairs",
                 upside_down_bit=False, weirdo_direction=0 if dx < 0 else 1)
    # The exposed rafters carry a hanging lamp.
    fill(x, 4, z - 3, x, 4, z + 3, beam, pillar_axis="z")
    put(x, 3, z, "lantern", hanging=True)
    door = z + sign * 3
    site.doors.append((x, door))
    for upper in (False, True):
        put(x, 1 + int(upper), door, "wooden_door", open_bit=False, door_hinge_bit=False,
            upper_block_bit=upper, **{FACING: "south" if sign > 0 else "north"})
    for dx in (-2, 2):
        site.bed(x + dx, z - sign, -sign, (11, 14, 4)[style % 3])
    if kind == "lectern":
        # Keep the side of both pillows clear for sleep and wake-up pathfinding.
        fill(x, 1, z - 2 * sign, x, 3, z - 2 * sign, "bookshelf")
        fill(x - 1, 1, z - 3 * sign, x + 1, 2, z - 3 * sign, "bookshelf")
    elif kind in ("blast_furnace", "smoker"):
        fill(x + 2, 1, z - 3 * sign, x + 2, 7, z - 3 * sign, "brick_block")
        put(x + 2, 8, z - 3 * sign, "stone_brick_slab", **{"minecraft:vertical_half": "bottom"})
    states = {}
    if kind in ("lectern", "smoker", "blast_furnace", "stonecutter_block"):
        states[FACING] = "south" if sign > 0 else "north"
    if kind == "lectern":
        states["powered_bit"] = False
    if kind == "composter":
        states["composter_fill_level"] = 0
    if kind == "grindstone":
        states.update(attachment="standing", direction=0 if sign > 0 else 2)
    put(x + 2, 1, z + 2 * sign, kind, **states)
    put(x - 2, 1, z + 2 * sign, "crafting_table")
    site.marker(x, z, {"composter": "farmer", "lectern": "librarian"}.get(kind, "resident"))


def allotment(site, x, z):
    site.fill(x - 3, 0, z - 3, x + 3, 0, z + 3, "oak_log", pillar_axis="y")
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            if dx == dz == 0:
                site.put(x, 0, z, "water", liquid_depth=0)
                site.put(x, 1, z, "oak_slab", **{"minecraft:vertical_half": "bottom"})
            else:
                site.put(x + dx, 0, z + dz, "farmland", moisturized_amount=7)
                site.put(x + dx, 1, z + dz, "carrots", growth=7 - abs(dx + dz) % 3)
    for dx, dz in [(-3, 3), (3, -3)]:
        site.lamp(x + dx, z + dz)


def village(size):
    # Two staggered streets meet at the bell. One plot is always a working farm.
    columns = ([-5, 5], [-10, 0, 10], [-20, -10, 0, 10, 20])[size]
    r = columns[-1] + 6
    site = Site(r, 12)
    jobs = ["composter", "lectern", "smithing_table", "blast_furnace", "fletching_table",
            "grindstone", "stonecutter_block", "smoker", "cartography_table"]
    for x in range(-r, r + 1):
        for z in range(-1, 2):
            site.put(x, 0, z, "gravel" if (x + 3 * z) % 7 == 0 else "grass_path")
    for x in columns:
        site.fill(x - 1, 0, -3, x + 1, 0, 3, "grass_path")
    i = 0
    for side in (-1, 1):
        for x in columns:
            z = side * 6
            if side == 1 and x == columns[0]:
                allotment(site, x, z)
                continue
            cottage(site, x, z, -side, jobs[i], i + size)
            # Herb beds under the windows and a waiting area outside the door.
            for dx in (-2, 2):
                site.put(x + dx, 1, 2 * side, "poppy" if i % 2 else "dandelion")
            i += 1
    site.fill(-2, 0, -1, 2, 0, 1, "stone_bricks")
    site.put(0, 1, 0, "bell", attachment="standing", direction=0, toggle_bit=False)
    site.entities[0, 1, 0] = [value("id", "Bell")]
    for end in (-1, 1):
        site.lamp(end * (r - 1), -2)
        if size:
            site.marker(end * (r - 3), 0, "resident")
        if size == 2:
            site.marker(end * 6, 0, "resident")
            site.fill(end * (r - 1), 1, 2, end * (r - 1), 4, 2, "stone_bricks")
            site.fill(end * (r - 1), 4, -2, end * (r - 1), 4, 2, "spruce_log", pillar_axis="z")
            site.flag(end * (r - 1), 5, 0, "blue_wool", "white_wool", -end)
    return site


def tower(site, x, z, deck):
    # A stone footing, dark timber frame, pale infill and a projecting gallery.
    put, fill = site.put, site.fill
    fill(x - 3, -1, z - 3, x + 3, 0, z + 3, "cobblestone")
    fill(x - 2, 1, z - 2, x + 2, deck + 4, z + 2, "air")
    fill(x - 4, deck + 1, z - 4, x + 4, deck + 3, z + 4, "air")
    for side in (-3, 3):
        for y1, y2, material in [(1, 2, "cobblestone"), (3, deck - 1, "birch_planks")]:
            fill(x - 3, y1, z + side, x + 3, y2, z + side, material)
            fill(x + side, y1, z - 3, x + side, y2, z + 3, material)
        for end in (-3, 3):
            fill(x + side, 1, z + end, x + side, deck + 3, z + end, "dark_oak_log", pillar_axis="y")
        for y in range(3, deck, 3):
            fill(x + side, y, z - 2, x + side, y, z + 2, "dark_oak_planks")
            fill(x - 2, y, z + side, x + 2, y, z + side, "dark_oak_planks")
        fill(x + side, deck - 2, z, x + side, deck - 1, z, "iron_bars")
        fill(x, deck - 2, z + side, x, deck - 1, z + side, "iron_bars")
    fill(x - 1, 1, z + 3, x + 1, 3, z + 3, "air")
    # Solid backing for the climbable face, independent of window positions.
    fill(x - 1, 1, z - 3, x - 1, deck, z - 3, "dark_oak_log", pillar_axis="y")
    fill(x - 4, deck, z - 4, x + 4, deck, z + 4, "dark_oak_planks")
    fill(x - 1, 1, z - 2, x - 1, deck, z - 2, "ladder", facing_direction=3)
    for side in (-4, 4):
        fill(x - 4, deck + 1, z + side, x + 4, deck + 1, z + side, "dark_oak_fence")
        fill(x + side, deck + 1, z - 4, x + side, deck + 1, z + 4, "dark_oak_fence")
    for y in range(3):
        span = 4 - y
        fill(x - span, deck + 4 + y, z - span, x + span, deck + 4 + y, z + span,
             "cobbled_deepslate" if y != 1 else "dark_oak_planks")
    for dx in (-3, 3):
        put(x + dx, deck + 2, z + 4, "soul_lantern", hanging=False)
        for y in range(1, 4):
            put(x + dx, deck - y, z + 4, "red_wool" if y == 2 else "black_wool")
    put(x, deck + 3, z, "lantern", hanging=True)
    site.chest(x + 2, deck + 1, z - 2)
    site.flag(x, deck + 7, z, "black_wool", "red_wool")
    site.marker(x, z + 2, "captain", deck)
    site.marker(x + 1, z + 1, "guard")


def stockade(site, r, timber):
    # Two gates keep a through route. Alternating log heights break the silhouette.
    for side in (-r, r):
        for i in range(-r, r + 1):
            for x, z in [(side, i), (i, side)]:
                if abs(x) < 2:
                    continue
                site.fill(x, 1, z, x, 2 + int(i % 3 == 0 or abs(x) == 2), z,
                          timber, pillar_axis="y")
        for x in (-2, 2):
            site.put(x, 4, side, "lantern", hanging=False)


def archery_range(site, x, z):
    for dx in (-2, 0, 2):
        site.put(x + dx, 1, z, "spruce_fence")
        site.put(x + dx, 2, z, "target")
    site.fill(x - 3, 0, z + 1, x + 3, 0, z + 3, "coarse_dirt")


def tent(site, x, z, cloth, stripe):
    # Open canvas gables on a timber ridge. Entrance faces south.
    for dx in range(-3, 4):
        for dz in range(-3, 4):
            site.put(x + dx, 4 - abs(dx), z + dz, stripe if abs(dz) == 2 else cloth)
    for end in (-3, 3):
        site.fill(x, 1, z + end, x, 3, z + end, "spruce_fence")
    site.fill(x, 4, z - 3, x, 4, z + 3, "spruce_log", pillar_axis="z")
    site.put(x, 3, z, "lantern", hanging=True)
    site.put(x + 1, 1, z - 2, "crafting_table")
    site.fill(x - 1, 1, z - 2, x - 1, 1, z - 1, "gray_carpet")


def outpost(size):
    r = [7, 12, 16][size]
    site = Site(r)
    site.fill(-1, 0, -r, 1, 0, r, "gravel")
    tower(site, 0, -1 if size == 0 else -4, [5, 8, 11][size])
    site.marker(-2, 4, "guard")
    if size:
        stockade(site, r - 2, "dark_oak_log")
        archery_range(site, 6, 2)
        tent(site, -6, 5, "gray_wool", "black_wool")
        for pos in [(2, 6), (6, -3), (-6, -3)]:
            site.marker(*pos, "guard")
    if size == 2:
        tent(site, 9, 9, "red_wool", "black_wool")
        tent(site, -9, -8, "gray_wool", "red_wool")
        site.fill(6, 1, -11, 11, 3, -11, "stone_bricks")
        site.fill(11, 1, -10, 11, 3, -6, "iron_bars")
        site.chest(9, 1, -10)
        site.lamp(7, -10)
        for pos in [(9, -8), (9, 9), (-9, -8), (-6, 7)]:
            site.marker(*pos, "guard")
    return site


def camp(size):
    r = [7, 11, 15][size]
    site = Site(r)
    site.fill(-1, 0, -r, 1, 0, r, "gravel")
    site.fill(-r, 0, -1, r, 0, 1, "coarse_dirt")
    plots = [[(0, -2)], [(-5, -4), (5, -4)], [(-8, -7), (0, -7), (8, -7), (-8, 6), (8, 6)]][size]
    for i, (x, z) in enumerate(plots):
        tent(site, x, z, "white_wool" if i % 2 else "brown_wool", "cyan_wool")
        site.marker(x, z, "mercenary")
    # Keep wandering recruits out of the fire with a low iron grate.
    fire = 4 if not size else 2
    site.fill(-1, 0, fire - 1, 1, 0, fire + 1, "stone_bricks")
    site.fill(-1, 1, fire - 1, 1, 1, fire + 1, "iron_bars")
    site.put(0, 1, fire, "campfire", extinguished=False, **{FACING: "south"})
    for side in (-2, 2):
        site.fill(side, 1, fire - 1, side, 1, fire + 1, "spruce_stairs",
                  upside_down_bit=False, weirdo_direction=0 if side > 0 else 1)
    site.flag(-r + 2, 1, 0, "cyan_wool", "white_wool")
    site.marker(4, 1, "mercenary")
    if size:
        site.lamp(-4, 5)
        site.lamp(4, 5)
        site.marker(-4, 2, "mercenary")
        site.fill(5, 1, 6, 7, 1, 6, "spruce_planks")
        site.put(6, 2, 6, "lantern", hanging=False)
    if size == 2:
        stockade(site, r - 2, "spruce_log")
        site.marker(0, -2, "mercenary")
        site.marker(0, 9, "mercenary")
        archery_range(site, 8, -2)
    return site
