import { BlockVolume, EntityComponentTypes, type Dimension, type Entity, type Player, type Vector3 } from "@minecraft/server";
import { distanceXZ, rules, type Census, type Wave } from "./policy.js";

const raidMobs = new Set([
  "minecraft:pillager", "minecraft:vindicator", "minecraft:ravager",
  "minecraft:evocation_illager", "minecraft:witch", "minecraft:vex"
]);

function volume(dimension: Dimension, center: Vector3): BlockVolume {
  const { x, y, z } = center;
  const r = rules.bellRadius;
  const { min, max } = dimension.heightRange;
  return new BlockVolume(
    { x: Math.floor(x) - r, y: Math.max(min, Math.floor(y) - rules.verticalRange), z: Math.floor(z) - r },
    { x: Math.floor(x) + r, y: Math.min(max - 1, Math.floor(y) + rules.verticalRange), z: Math.floor(z) + r }
  );
}

export function nearestBell(player: Player): Vector3 | undefined {
  const { dimension, location } = player;
  const bells = dimension.getBlocks(volume(dimension, location), { includeTypes: ["minecraft:bell"] }, true);
  let nearest: Vector3 | undefined;
  for (const position of bells.getBlockLocationIterator()) {
    const d = distanceXZ(location, position);
    if (d <= rules.bellRadius && (!nearest || d < distanceXZ(location, nearest))) nearest = { ...position };
  }
  return nearest;
}

export function inspectVillage(dimension: Dimension, bell: Vector3) {
  const population = { location: bell, maxDistance: rules.populationRadius };
  const villagers = dimension.getEntities({ ...population, families: ["villager"] })
    .filter(e => e.typeId === "minecraft:villager_v2" || e.typeId === "minecraft:villager");
  const adults = villagers.filter(e => !e.hasComponent(EntityComponentTypes.IsBaby));
  const soldiers = dimension.getEntities({ ...population, type: "minecraft:iron_golem" })
    .filter(e => typeof e.getDynamicProperty("warchief:p02_owner_id") === "string" ||
      e.getComponent(EntityComponentTypes.Tameable)?.tamedToPlayerId);
  const census: Census = {
    villagers: villagers.length,
    adults: adults.length,
    soldiers: soldiers.length,
    experts: adults.filter(e => e.typeId === "minecraft:villager_v2" && e.getProperty("warchief:high_tier") === true).length
  };
  const hasBed = dimension.containsBlock(volume(dimension, bell), { includeTypes: ["minecraft:bed"] }, true);
  return { census, hasBed, villagers, adults };
}

export function raidWarning(dimension: Dimension, bell: Vector3): boolean {
  const area = { location: bell, maxDistance: rules.raidRadius };
  // Stable 2.9 has no Raid state query. A patrol can also cause a conservative delay.
  return dimension.getPlayers(area).some(p => p.getEffect("minecraft:raid_omen") || p.getEffect("minecraft:bad_omen")) ||
    dimension.getEntities({ ...area, families: ["monster"] }).some(e => raidMobs.has(e.typeId));
}

const ground = new Set([
  "minecraft:grass_block", "minecraft:dirt", "minecraft:coarse_dirt", "minecraft:podzol",
  "minecraft:stone", "minecraft:gravel", "minecraft:sand", "minecraft:red_sand", "minecraft:snow"
]);

function visible(dimension: Dimension, feet: Vector3, target: Vector3, range: number): boolean {
  const direction = { x: target.x - feet.x, y: target.y - feet.y, z: target.z - feet.z };
  const distance = Math.hypot(direction.x, direction.y, direction.z);
  if (distance > range || distance === 0) return false;
  return !dimension.getBlockFromRay(
    { ...feet, y: feet.y + 1.5 },
    { x: direction.x / distance, y: direction.y / distance, z: direction.z / distance },
    { maxDistance: distance }
  );
}

export function spawnPositions(
  dimension: Dimension, bell: Vector3, villagers: Entity[], adults: Entity[], wave: Wave
): Vector3[] {
  const positions: Vector3[] = [];
  const count = wave.pillagers + wave.vindicators;
  const players = dimension.getPlayers({ location: bell, maxDistance: rules.sharedRadius }).map(p => p.location);
  const residents = villagers.map(e => e.location);
  const targets = adults.map(e => e.location);
  for (let attempt = 0; attempt < rules.spawnAttempts && positions.length < count; attempt++) {
    // Vindicators have the shorter acquisition range. Reserve their positions first.
    const target = targets[Math.floor(Math.random() * targets.length)];
    const angle = Math.random() * Math.PI * 2;
    const range = positions.length < wave.vindicators ? rules.vindicatorRange : rules.pillagerRange;
    const radius = rules.minRing + (range - rules.minRing) * Math.random();
    const x = Math.floor(target.x + Math.cos(angle) * radius);
    const z = Math.floor(target.z + Math.sin(angle) * radius);
    const at = { x: x + 0.5, y: bell.y, z: z + 0.5 };
    const ring = distanceXZ(at, bell);
    if (ring < rules.minRing || ring > rules.maxRing ||
        positions.some(p => distanceXZ(p, at) < 2) ||
        players.some(p => distanceXZ(p, at) < rules.playerBuffer) ||
        residents.some(p => distanceXZ(p, at) < rules.villagerBuffer)) continue;
    try {
      if (!dimension.isChunkLoaded(at)) continue;
      const floor = dimension.getTopmostBlock({ x, z });
      if (!floor || !ground.has(floor.typeId) || !floor.above()?.isAir || !floor.above(2)?.isAir) continue;
      at.y = floor.y + 1;
      if (Math.abs(at.y - target.y) > rules.maxSlope || !visible(dimension, at, target, range)) continue;
      if (dimension.getEntities({ location: at, maxDistance: 1.5, closest: 1 }).length) continue;
      positions.push(at);
    } catch {
      // The chunk may have unloaded, or the column may reach the build limit.
      continue;
    }
  }
  return positions;
}
