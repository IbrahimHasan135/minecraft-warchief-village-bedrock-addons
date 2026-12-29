import { BlockVolume, EntityComponentTypes } from "@minecraft/server";
import { distanceXZ, rules } from "./policy.js";
const raidMobs = new Set([
    "minecraft:pillager", "minecraft:vindicator", "minecraft:ravager",
    "minecraft:evocation_illager", "minecraft:witch", "minecraft:vex"
]);
// Limit each native block query to <32K blocks, starting with the nearest tile.
// An unloaded edge must not invalidate the rest of a village on low simulation distance.
function* searchVolumes(dimension, center) {
    const x = Math.floor(center.x), y = Math.floor(center.y), z = Math.floor(center.z);
    const { min, max } = dimension.heightRange;
    const r = rules.bellRadius;
    const tiles = [];
    const half = 14, width = half * 2 + 1, edge = Math.floor((r + half) / width) * width;
    for (let i = -edge; i <= edge; i += width) {
        for (let j = -edge; j <= edge; j += width) {
            const distance = Math.hypot(Math.max(0, Math.abs(i) - half - 1), Math.max(0, Math.abs(j) - half - 1));
            if (distance > r)
                continue;
            const volume = new BlockVolume({ x: x + Math.max(-r, i - half), y: Math.max(min, y - rules.verticalRange), z: z + Math.max(-r, j - half) }, { x: x + Math.min(r, i + half), y: Math.min(max - 1, y + rules.verticalRange), z: z + Math.min(r, j + half) });
            tiles.push({ distance, volume });
        }
    }
    yield* tiles.sort((a, b) => a.distance - b.distance);
}
export function nearestBell(player) {
    const { dimension, location } = player;
    let nearest;
    let limit = rules.bellRadius;
    for (const { distance, volume } of searchVolumes(dimension, location)) {
        if (distance > limit)
            break;
        const bells = dimension.getBlocks(volume, { includeTypes: ["minecraft:bell"] }, true);
        for (const position of bells.getBlockLocationIterator()) {
            const d = distanceXZ(location, position);
            if (d <= limit) {
                nearest = { x: position.x, y: position.y, z: position.z };
                limit = d;
            }
        }
    }
    return nearest;
}
function nearBed(dimension, bell) {
    for (const { volume } of searchVolumes(dimension, bell)) {
        if (dimension.containsBlock(volume, { includeTypes: ["minecraft:bed"] }, true))
            return true;
    }
    return false;
}
function owned(entity) {
    return typeof entity.getDynamicProperty("warchief:p02_owner_id") === "string" ||
        !!entity.getComponent(EntityComponentTypes.Tameable)?.tamedToPlayerId;
}
export function inspectVillage(dimension, bell) {
    const population = { location: bell, maxDistance: rules.populationRadius };
    const villagers = dimension.getEntities({ ...population, families: ["villager"] })
        .filter(e => e.typeId === "minecraft:villager_v2" || e.typeId === "minecraft:villager");
    const adults = villagers.filter(e => !e.hasComponent(EntityComponentTypes.IsBaby));
    const soldiers = dimension.getEntities({ ...population, type: "minecraft:iron_golem" });
    const recruited = soldiers.filter(owned).length;
    const census = {
        villagers: villagers.length,
        adults: adults.length,
        soldiers: recruited,
        experts: adults.filter(e => e.typeId === "minecraft:villager_v2" && e.getProperty("warchief:high_tier") === true).length
    };
    return { census, hasBed: nearBed(dimension, bell), villagers, adults, free: soldiers.length - recruited };
}
export function raidWarning(dimension, bell) {
    const area = { location: bell, maxDistance: rules.raidRadius };
    // Stable 2.9 has no Raid state query. A patrol can also cause a conservative delay.
    return dimension.getPlayers(area).some(p => p.getEffect("minecraft:raid_omen") || p.getEffect("minecraft:bad_omen")) ||
        dimension.getEntities({ ...area, families: ["monster"] }).some(e => {
            if (!raidMobs.has(e.typeId))
                return false;
            if (e.typeId !== "minecraft:pillager" || distanceXZ(e.location, bell) <= 32)
                return true;
            // A permanent garrison at a neighbouring post must not suppress village attacks indefinitely.
            const tags = e.getTags();
            return !tags.includes("warchief:p06_guard") && !tags.includes("warchief:p06_captain");
        });
}
const ground = new Set([
    "minecraft:grass_block", "minecraft:dirt", "minecraft:coarse_dirt", "minecraft:podzol",
    "minecraft:stone", "minecraft:gravel", "minecraft:sand", "minecraft:red_sand", "minecraft:snow",
    // Phase 06 villages use these as permanent roads, plazas and floors.
    // Vanilla golems can stand on full structural blocks; rejecting them made
    // every reinforcement candidate fail in otherwise valid generated villages.
    "minecraft:grass_path", "minecraft:cobblestone", "minecraft:stone_bricks",
    "minecraft:oak_planks", "minecraft:spruce_planks", "minecraft:dark_oak_planks"
]);
function surface(dimension, x, z, nearY) {
    if (!dimension.isChunkLoaded({ x, y: nearY, z }))
        return;
    const floor = dimension.getTopmostBlock({ x, z });
    if (!floor || !ground.has(floor.typeId) || Math.abs(floor.y + 1 - nearY) > rules.maxSlope ||
        !floor.above()?.isAir || !floor.above(2)?.isAir)
        return;
    return { x: x + 0.5, y: floor.y + 1, z: z + 0.5 };
}
export function reinforce(dimension, bell) {
    // A single village event supplies the same defender components as a native golem.
    // Never subscribe to generic entity spawns. Writ, egg and ritual stay independent.
    for (let i = 0; i < 24; i++) {
        const angle = (i + Math.random()) * Math.PI / 12;
        const radius = 4 + Math.random() * 12;
        let at;
        try {
            at = surface(dimension, Math.floor(bell.x + radius * Math.cos(angle)), Math.floor(bell.z + radius * Math.sin(angle)), bell.y);
            if (!at || dimension.getEntities({ location: at, maxDistance: 2, closest: 1 }).length)
                continue;
        }
        catch {
            continue;
        }
        const soldier = dimension.spawnEntity("minecraft:iron_golem", at, {
            spawnEvent: "minecraft:from_village", initialPersistence: true
        });
        soldier.addTag("warchief:p05_guard");
        return;
    }
}
function visible(dimension, feet, target, range) {
    const direction = { x: target.x - feet.x, y: target.y - feet.y, z: target.z - feet.z };
    const distance = Math.hypot(direction.x, direction.y, direction.z);
    if (distance > range || distance === 0)
        return false;
    return !dimension.getBlockFromRay({ ...feet, y: feet.y + 1.5 }, { x: direction.x / distance, y: direction.y / distance, z: direction.z / distance }, { maxDistance: distance });
}
export function spawnPositions(dimension, bell, villagers, adults, wave) {
    const positions = [];
    const count = wave.total;
    const players = dimension.getPlayers({ location: bell, maxDistance: rules.maxRing + rules.playerBuffer + 3 }).map(p => p.location);
    const residents = villagers.map(e => e.location);
    const targets = adults.map(e => e.location);
    const checked = new Set();
    const attempts = Math.min(rules.spawnAttempts, count * 16);
    for (let attempt = 0; attempt < attempts && positions.length < count; attempt++) {
        // Vindicators have the shorter acquisition range. Reserve their positions first.
        const target = targets[Math.floor(Math.random() * targets.length)];
        const angle = Math.random() * Math.PI * 2;
        const range = positions.length < wave.vindicators ? rules.vindicatorRange : rules.pillagerRange;
        const radius = rules.minRing + (range - rules.minRing) * Math.random();
        const x = Math.floor(target.x + Math.cos(angle) * radius);
        const z = Math.floor(target.z + Math.sin(angle) * radius);
        const key = `${x},${z},${target.y}`;
        if (checked.has(key))
            continue;
        const at = { x: x + 0.5, y: bell.y, z: z + 0.5 };
        const ring = distanceXZ(at, bell);
        if (ring < rules.minRing || ring > rules.maxRing ||
            positions.some(p => distanceXZ(p, at) < 2) ||
            players.some(p => distanceXZ(p, at) < rules.playerBuffer) ||
            residents.some(p => distanceXZ(p, at) < rules.villagerBuffer))
            continue;
        try {
            const point = surface(dimension, x, z, target.y);
            if (!point)
                continue;
            at.y = point.y;
            if (!visible(dimension, at, target, range))
                continue;
            checked.add(key);
            if (dimension.getEntities({ location: at, maxDistance: 1.5, closest: 1 }).length)
                continue;
            positions.push(at);
        }
        catch {
            // The chunk may have unloaded, or the column may reach the build limit.
            continue;
        }
    }
    return positions;
}
//# sourceMappingURL=village.js.map