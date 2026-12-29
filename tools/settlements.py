"""Original Phase 6 layouts. Y=0 is the walking surface, +Z points south."""

from __future__ import annotations

from tools.structure_nbt import BYTE, encode, tag, value

ANCHOR = "warchief:floor"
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
                self.put(x, 0, z, "grass_block")
                for y in range(1, 4):
                    self.put(x, y, z, "air")

    def put(self, x, y, z, name, **states):
        if abs(x) > self.radius or abs(z) > self.depth or y < 0:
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

    def binary(self, anchor=True) -> bytes:
        r = self.radius
        height = max(y for x, y, z in self.cells) + 1

        def translate(mapping):
            return {(x + r, y, z + self.depth): data for (x, y, z), data in mapping.items()}

        cells, entities = translate(self.cells), translate(self.entities)
        if anchor:
            # The named connector is flush with the walking floor, regardless of roof,
            # stockade or tower height. It has no children and resolves to ordinary stone.
            center = (r, 0, self.depth)
            if center in entities or cells[center][0] in ("warchief:foundation", "minecraft:air"):
                raise ValueError("The floor origin must be clear of markers and block entities")
            cells[center] = ("minecraft:jigsaw", (("facing_direction", 1), ("rotation", 0)))
            entities[center] = [
                value("id", "JigsawBlock"), value("name", ANCHOR),
                value("target", "minecraft:empty"), value("target_pool", "minecraft:empty"), value("joint", "rollable"),
                value("final_state", "minecraft:cobblestone"),
                value("selection_priority", 0), value("placement_priority", 0),
            ]
        return encode([2 * r + 1, height, 2 * self.depth + 1], cells, entities)


def cottage(site, x, z, sign, kind, style, family=False):
    """Small timber homes. The front always opens towards the nearest lane."""
    put, fill = site.put, site.fill
    hx, hz = (3, 3) if family else [(2, 2), (2, 3), (3, 2), (2, 2)][style % 4]
    roof = "spruce" if style % 3 == 1 else "oak"
    wall = "spruce_planks" if style % 4 == 2 else "oak_planks"
    fill(x - hx, 0, z - hz, x + hx, 0, z + hz, "cobblestone")
    fill(x - hx + 1, 0, z - hz + 1, x + hx - 1, 0, z + hz - 1, "oak_planks")
    for side in (-1, 1):
        for y in (1, 2, 3):
            material = "cobblestone" if y == 1 and style % 3 != 2 else wall
            fill(x + side * hx, y, z - hz, x + side * hx, y, z + hz, material)
            fill(x - hx, y, z + side * hz, x + hx, y, z + side * hz, material)
        put(x + side * hx, 2, z, "glass_pane")
        for end in (-1, 1):
            fill(x + side * hx, 1, z + end * hz, x + side * hx, 3, z + end * hz, "oak_log", pillar_axis="y")
            if hx == 3:
                put(x + side * 2, 2, z + end * hz, "glass_pane")
    put(x, 2, z - sign * hz, "glass_pane")

    # Alternate the gables and keep eaves one block beyond the walls.
    across = hx > hz or (hx == hz and style % 2 == 1)
    slope, length = (hz, hx) if across else (hx, hz)
    for d in range(-slope - 1, slope + 2):
        top = 4 + slope - abs(d)
        for run in range(-length - 1, length + 2):
            xx, zz = (x + run, z + d) if across else (x + d, z + run)
            if abs(run) == length and top > 4:
                fill(xx, 4, zz, xx, top - 1, zz, wall)
            if d == 0:
                put(xx, top, zz, roof + "_planks")
            else:
                put(xx, top, zz, roof + "_stairs", upside_down_bit=False,
                    weirdo_direction=(2 if across else 0) + int(d > 0))
    if across:
        fill(x - hx, 4, z, x + hx, 4, z, "oak_log", pillar_axis="x")
    else:
        fill(x, 4, z - hz, x, 4, z + hz, "oak_log", pillar_axis="z")
    put(x, 3, z, "lantern", hanging=True)
    door = z + sign * hz
    site.doors.append((x, door))
    for upper in (False, True):
        put(x, 1 + int(upper), door, "wooden_door", open_bit=False, door_hinge_bit=False,
            upper_block_bit=upper, **{FACING: "south" if sign > 0 else "north"})
    for side in (-1, 1):
        site.bed(x + side * (hx - 1), z - sign * (hz - 2), -sign, (11, 14, 4)[style % 3])
    if family:
        site.bed(x - 2, z + sign * 2, -sign, 14)
    states = {}
    if kind in ("lectern", "smoker", "blast_furnace", "stonecutter_block"):
        states[FACING] = "south" if sign > 0 else "north"
    if kind == "lectern":
        states["powered_bit"] = False
    if kind == "composter":
        states["composter_fill_level"] = 0
    if kind == "grindstone":
        states.update(attachment="standing", direction=0 if sign > 0 else 2)
    put(x + hx - 1, 1, z + sign * (hz - 1), kind, **states)
    site.marker(x, z, {"composter": "farmer", "lectern": "librarian"}.get(kind, "resident"))


def allotment(site, x, z, crop):
    # Log border and a covered irrigation channel, with a second crop in the far row.
    site.fill(x - 3, 0, z - 3, x + 3, 0, z + 3, "oak_log", pillar_axis="y")
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            if dx == 0:
                site.put(x, 0, z + dz, "water", liquid_depth=0)
                if dz == 0:
                    site.put(x, 1, z, "oak_slab", **{"minecraft:vertical_half": "bottom"})
            else:
                site.put(x + dx, 0, z + dz, "farmland", moisturized_amount=7)
                site.put(x + dx, 1, z + dz, "carrots" if dx == 2 else crop, growth=7 - abs(dx + dz) % 3)


def well(site, z):
    site.fill(-1, 0, z - 1, 1, 0, z + 1, "cobblestone")
    site.fill(-1, 1, z - 1, 1, 1, z + 1, "cobblestone_slab", **{"minecraft:vertical_half": "bottom"})
    site.put(0, 0, z, "water", liquid_depth=0)
    site.put(0, 1, z, "air")
    for dx in (-1, 1):
        for dz in (-1, 1):
            site.fill(dx, 1, z + dz, dx, 3, z + dz, "oak_fence")
    site.fill(-2, 4, z - 2, 2, 4, z + 2, "oak_slab", **{"minecraft:vertical_half": "bottom"})
    site.put(0, 4, z, "oak_planks")
    site.put(0, 3, z, "lantern", hanging=True)


def oak(site, x, z):
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            edge = abs(dx) + abs(dz)
            for y in (3, 4, 5, 6):
                if edge <= (3, 3, 2, 1)[y - 3]:
                    if site.get(x + dx, y, z + dz) not in (None, "minecraft:air"):
                        raise ValueError("Tree overlaps another village building")
                    site.put(x + dx, y, z + dz, "oak_leaves", persistent_bit=True, update_bit=False)
    site.fill(x, 1, z, x, 4, z, "oak_log", pillar_axis="y")


def village(size, variant=0):
    # Uneven setbacks, a meandering street, and separate footpaths to the plots.
    # Coordinates are lot centres. Garden lanes enter from the main road or a side road.
    r, depth = [(15, 14), (19, 17), (23, 22)][size]
    site = Site(r, depth)
    jobs = ["composter", "lectern", "smithing_table", "blast_furnace", "fletching_table",
            "grindstone", "stonecutter_block", "smoker", "cartography_table"]
    houses, fields = [
        [
            ([(-8, -7), (6, -9), (9, 7)], [(-8, 7)]),
            ([(-8, 9), (8, -7), (-6, -8)], [(7, 8)]),
        ], [
            ([(-13, -8), (0, -11), (12, -7), (13, 10), (-13, 8)], [(-5, 10), (5, 12)]),
            ([(12, 7), (-12, 11), (-11, -7), (2, -11), (13, -10)], [(-4, 9), (5, 11)]),
        ], [
            ([(-16, -7), (-3, -14), (13, -8), (-17, 7), (-6, 11), (6, 10),
              (17, 7), (-17, 17), (17, 17)], [(-12, -17), (9, -17), (0, 18)]),
            ([(16, -7), (3, -14), (-13, -8), (17, 7), (6, 10), (-6, 11),
              (-17, 7), (17, 17), (-17, 17)], [(14, -17), (-8, -17), (0, 18)]),
        ],
    ][size][variant]

    def lane(x, z):
        site.put(x, 0, z, "gravel" if (x + 3 * z + variant) % 11 == 0 else "grass_path")

    for x in range(-r, r + 1):
        bend = (1 if x < 0 else -1) if 4 < abs(x) < r - 2 else 0
        for dz in (-1, 0, 1):
            lane(x, dz + bend * (1 if not variant else -1))
    for x, z in houses + fields:
        # Route the rear lots around the sides of the front cottages.
        rear = size == 2 and abs(z) >= 17 and x != 0
        junction = (12 if x > 0 else -12) if rear and z > 0 else x
        if rear and z < 0:
            junction = 8 if x > 0 else -8
        if rear and z > 0:
            # Finish the path at the doorstep even on shallow houses.
            lane(x, z - 3)
        if x == 0 and z > 0:
            junction = -2
            lane(-1, z - 4)
            lane(0, z - 4)
        side = 1 if z > 0 else -1
        stop = z - side * 4 if rear or (x == 0 and z > 0) else z
        for step in range(0, stop + side, side):
            lane(junction, step)
            if not rear and x != 0 and (abs(step) + x) % 4:
                lane(junction + 1, step)
        if rear:
            for step in range(min(x, junction), max(x, junction) + 1):
                lane(step, stop)
    site.fill(-2, 0, -1, 2, 0, 1, "cobblestone")
    site.put(0, 1, -1, "bell", attachment="standing", direction=0, toggle_bit=False)
    site.entities[0, 1, -1] = [value("id", "Bell")]
    # A permanent village soldier is part of the settlement itself, not a
    # later probabilistic Phase 05 reinforcement.
    site.marker(4, 0, "soldier")
    well(site, 4)
    for i, (x, z) in enumerate(fields):
        allotment(site, x, z, ("wheat", "potatoes", "wheat")[i])
        # A small stack beside the field, off the central lane.
        if i and size == 1:
            continue
        dx = 1 if x > 0 else -1
        for xx, y in [(x + 4 * dx, 1), (x + 5 * dx, 1), (x + 4 * dx, 2)]:
            if site.get(xx, 0, z - 2) == "minecraft:grass_block":
                site.put(xx, y, z - 2, "hay_block", deprecated=0, pillar_axis="y")
    for i, (x, z) in enumerate(houses):
        sign = -1 if z > 0 else 1
        cottage(site, x, z, sign, jobs[i], i + 2 * variant, family=size == 2 and i in (1, 4))
        front = site.doors[-1][1] + sign
        for dx in (-2, 2):
            if site.get(x + dx, 0, front) == "minecraft:grass_block":
                site.put(x + dx, 1, front, "poppy" if i % 2 else "dandelion")
    for end in (-1, 1):
        site.lamp(end * (r - 1), -2)
        if size:
            site.marker(end * (r - 3), 0, "resident")
        if size == 2:
            site.marker(end * 6, 0, "resident")
    trees = [
        [(0, -9)],
        [(-6, -13), (-17, -13)] if variant else [(-6, -13), (7, -13)],
        [(-20, -15), (20, -15), (-9, 18), (9, 18)],
    ][size]
    for x, z in trees:
        oak(site, x, z)
    return site


def tower(site, x, z, deck):
    # A stone footing, dark timber frame, pale infill and a projecting gallery.
    put, fill = site.put, site.fill
    fill(x - 3, 0, z - 3, x + 3, 0, z + 3, "cobblestone")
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
