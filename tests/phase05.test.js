import assert from "node:assert/strict";
import { registerHooks } from "node:module";
import { beforeEach, test } from "node:test";
import { readFileSync } from "node:fs";
import { Player, system, world } from "./bedrock.js";
import { rules, threat } from "../behavior_pack/scripts/phase05/policy.js";

registerHooks({
  resolve(name, context, next) {
    if (name === "@minecraft/server") return { url: new URL("./bedrock.js", import.meta.url).href, shortCircuit: true };
    return next(name, context);
  }
});

let serial = 0;
async function reload() {
  const entry = await import(`../behavior_pack/scripts/phase05/attacks.js?reload=${++serial}`);
  entry.registerPhase05Attacks();
}

const origin = { x: 0, y: 64, z: 0 };
const stored = () => JSON.parse(world.data.get("warchief:p05_villages") ?? "[]");
const go = ticks => { world.now += ticks; system.tick(); };
const qc = (message, source = player) => {
  system.afterEvents.scriptEventReceive.fire({
    id: "warchief:phase5", message, sourceEntity: source, sourceType: "Entity"
  });
  return source.messages.at(-1);
};
const mob = (type, values = {}) => ({
  typeId: "minecraft:" + type, location: origin, isValid: true,
  hasComponent: () => false, getComponent: () => undefined, getProperty: () => false,
  getDynamicProperty: () => undefined, ...values
});

let player, dimension;
beforeEach(async t => {
  // Deterministic but varied directions and spawn positions.
  let seed = 42;
  t.mock.method(Math, "random", () => ((seed = seed * 16807 % 2147483647) / 2147483647));
  player = new Player();
  dimension = {
    id: "minecraft:overworld", heightRange: { min: -64, max: 320 }, bells: [origin], bed: true,
    population: Array.from({ length: 5 }, () => mob("villager_v2")),
    soldiers: [], monsters: [], spawned: [],
    getPlayers: () => world.players,
    getEntities(query) {
      assert.ok(query.maxDistance && query.location);
      if (query.families?.includes("villager")) return this.population;
      if (query.families?.includes("monster")) return this.monsters;
      if (query.type === "minecraft:iron_golem") return this.soldiers;
      return [];
    },
    containsBlock(volume, filter) {
      assert.deepEqual(filter.includeTypes, ["minecraft:bed"]);
      return this.bed;
    },
    getBlocks(volume, filter, skipUnloaded) {
      assert.deepEqual(filter.includeTypes, ["minecraft:bell"]);
      assert.ok(skipUnloaded);
      return { getBlockLocationIterator: () => this.bells.values() };
    },
    isChunkLoaded: () => true,
    getTopmostBlock: () => ({ typeId: "minecraft:grass_block", y: 63, above: () => ({ isAir: true }) }),
    getBlockFromRay: () => undefined,
    spawnEntity(type, location) {
      const entity = { id: String(this.spawned.length), typeId: type, location };
      this.spawned.push(entity);
      return entity;
    }
  };
  player.dimension = dimension;
  Object.assign(world, {
    now: 0, players: [player], data: new Map(), difficulty: "Normal",
    gameRules: { doMobSpawning: true, mobGriefing: true }
  });
  await reload();
});

test("vanilla population, schedules and all direct profession branches are reachable", () => {
  const v = JSON.parse(readFileSync("behavior_pack/entities/villager_v2.json"))["minecraft:entity"];
  const { events, components, component_groups: groups } = v;
  for (const component of ["dweller", "inventory", "behavior.share_items", "behavior.pickup_items", "offspring"]) {
    assert.ok(components["minecraft:" + component]);
  }
  assert.ok(groups.make_and_receive_love["minecraft:behavior.make_love"]);
  assert.ok(groups.make_and_receive_love["minecraft:behavior.receive_love"]);
  assert.ok(groups.work_schedule_farmer["minecraft:behavior.harvest_farm_block"]);
  assert.ok(groups.work_schedule_farmer["minecraft:shareables"].items.some(i => i.item === "minecraft:carrot"));
  assert.ok(events["minecraft:schedule_work_farmer"].add.component_groups.includes("work_schedule_farmer"));
  assert.ok(events["minecraft:entity_born"].sequence.some(s => s.add?.component_groups.includes("baby")));
  assert.equal(groups.baby["minecraft:ageable"].grow_up.event, "minecraft:ageable_grow_up");
  const [child, adult] = events["minecraft:entity_spawned"].sequence[1].randomize;
  assert.deepEqual([child.weight, adult.weight], [5, 95]);
  assert.ok(child.add.component_groups.includes("baby"));
  assert.equal(adult.randomize.length, 14);
  const paths = [adult, ...["farmer", "armorer", "librarian"].map(name => events["minecraft:spawn_" + name])];
  for (const path of paths) {
    for (const choice of path.randomize) {
      const event = choice.trigger ? events[choice.trigger] : choice;
      const add = (event.sequence?.[1] ?? event).add.component_groups;
      assert.ok(add.includes("adult") && add.includes("make_and_receive_love"));
      if (add.includes("farmer")) assert.ok(add.includes("farmer_schedule"));
      const profession = add.find(group => groups[group]?.["minecraft:variant"]);
      const catalogs = Object.keys(groups).filter(k => k.startsWith("warchief:" + profession + "_"));
      if (catalogs.length) {
        assert.deepEqual(event.sequence[2].randomize.map(c => c.add.component_groups[0]), catalogs);
      }
    }
  }
});

test("safe period, one roll for two players and one attack across neighbouring bells", () => {
  world.players.push(Object.assign(new Player(), { dimension }));
  go(0);
  assert.equal(stored().length, 1);
  go(rules.firstPeace - 1);
  assert.equal(dimension.spawned.length, 0);
  go(1);
  assert.equal(dimension.spawned.length, 2);
  assert.ok(dimension.spawned.every(e => e.typeId === "minecraft:pillager"));
  for (const {location: p} of dimension.spawned) assert.ok(Math.hypot(p.x, p.z) >= rules.minRing);
  dimension.bells = [{ ...origin, x: 12 }];
  go(rules.scanInterval);
  assert.match(qc("attack"), /active/);
  assert.equal(dimension.spawned.length, 2);
});

test("failure of a natural probability roll schedules one retry, not one per player", t => {
  world.players.push(Object.assign(new Player(), { dimension }));
  go(0);
  t.mock.method(Math, "random", () => 0.95);
  go(rules.firstPeace);
  assert.equal(stored()[0].state, "retry");
  assert.equal(stored()[0].until, world.now + rules.checkInterval);
  assert.equal(dimension.spawned.length, 0);
});

test("census separates adults, owned soldiers, unowned units and Expert/Master", () => {
  dimension.population.push(mob("villager", { hasComponent: () => true }));
  dimension.population[0].getProperty = key => key === "warchief:high_tier";
  dimension.soldiers = [mob("iron_golem"), mob("iron_golem", { getDynamicProperty: () => "owner" }),
    mob("iron_golem", { getComponent: () => ({ tamedToPlayerId: "owner2" }) })];
  assert.match(qc("status"), /Villager=6 \(dewasa=5\).*Soldier=2.*Expert\/Master=1\nThreat=13/);
  assert.deepEqual(stored(), []);
  qc("attack");
  assert.equal(dimension.spawned.length, 4);
  assert.equal(dimension.spawned.filter(m => m.typeId === "minecraft:vindicator").length, 1);
});

test("large village can receive seven attackers and increased chance", () => {
  dimension.population = Array(24).fill(mob("villager_v2"));
  assert.ok(threat({ villagers: 24, soldiers: 0, experts: 0 }).chance >
    threat({ villagers: 5, soldiers: 0, experts: 0 }).chance);
  assert.match(qc("attack"), /7\/7/);
  assert.equal(dimension.spawned.filter(m => m.typeId === "minecraft:pillager").length, 5);
});

test("peaceful, disabled mob spawning, no bed, babies, no bell, Nether and small villages block spawning", () => {
  world.difficulty = "Peaceful";
  qc("attack");
  world.difficulty = "Hard";
  world.gameRules.doMobSpawning = false;
  qc("attack");
  world.gameRules.doMobSpawning = true;
  dimension.bed = false;
  qc("attack");
  dimension.bed = true;
  dimension.bells = [];
  qc("attack");
  dimension.bells = [origin];
  dimension.id = "minecraft:nether";
  qc("attack");
  dimension.id = "minecraft:overworld";
  dimension.population.forEach(e => e.hasComponent = () => true);
  qc("attack");
  dimension.population = [mob("villager_v2"), mob("villager_v2")];
  qc("attack");
  assert.equal(dimension.spawned.length, 0);
  assert.deepEqual(stored(), []);
});

test("only player operators can run QC, no automatic attacks for Creative or Spectator", () => {
  player.playerPermissionLevel = 1;
  qc("attack");
  player.mode = "Creative";
  go(0);
  player.mode = "Spectator";
  go(rules.firstPeace);
  assert.deepEqual(stored(), []);
});

test("surviving IDs and cooldown persist across reload, ignoring unrelated deaths", async () => {
  qc("attack");
  const die = id => world.afterEvents.entityDie.fire({ deadEntity: { id } });
  die("not-part-of-wave");
  die("0");
  await reload();
  assert.match(qc("status"), /active.*ID tersisa=1/);
  die("1");
  const cooldown = stored()[0].until - world.now;
  assert.ok(cooldown >= rules.minCooldown && cooldown <= rules.maxCooldown);
  await reload();
  assert.match(qc("attack"), /cooldown/);
  world.now += cooldown;
  assert.match(qc("attack"), /Spawn 2/);
});

test("timeout leaves survivors alone, including unloaded mobs", () => {
  qc("attack");
  go(rules.timeout);
  assert.equal(stored()[0].state, "cooldown");
  assert.equal(dimension.spawned.length, 2);
});

test("Raid Omen, Bad Omen, vanilla raid mobs and the gap after a raid spawn defer attacks", () => {
  for (const effect of ["minecraft:raid_omen", "minecraft:bad_omen"]) {
    player.effects.add(effect);
    assert.match(qc("attack"), /Omen/);
    player.effects.clear();
    world.now += rules.raidDelay;
  }
  dimension.monsters.push(mob("pillager"));
  assert.match(qc("attack"), /Omen/);
  dimension.monsters = [];
  world.now += rules.raidDelay;
  const signal = world.afterEvents.dataDrivenEntityTrigger;
  assert.ok(signal.options.eventTypes.includes("minecraft:spawn_for_raid"));
  signal.fire({ entity: mob("ravager", { dimension }) });
  assert.match(qc("attack"), /raid/);
  assert.equal(dimension.spawned.length, 0);
  world.now += rules.raidDelay;
  assert.match(qc("attack"), /Spawn 2/);
});

test("rejects unloaded, liquid, blocked, occupied or hidden spawn points", () => {
  dimension.isChunkLoaded = () => false;
  assert.match(qc("attack"), /0\/2/);
  dimension.isChunkLoaded = () => true;
  const getFloor = dimension.getTopmostBlock;
  dimension.getTopmostBlock = () => ({ ...getFloor(), typeId: "minecraft:water" });
  qc("attack");
  dimension.getTopmostBlock = () => ({ ...getFloor(), above: n => ({ isAir: n !== 2 }) });
  qc("attack");
  dimension.getTopmostBlock = getFloor;
  dimension.getBlockFromRay = () => ({});
  qc("attack");
  dimension.getBlockFromRay = () => undefined;
  const query = dimension.getEntities.bind(dimension);
  dimension.getEntities = options => options.closest ? [mob("cow")] : query(options);
  qc("attack");
  assert.equal(dimension.spawned.length, 0);
  assert.equal(stored()[0].state, "retry");
});

test("failed and partial spawns never retry over a live wave", t => {
  t.mock.method(console, "warn", () => {});
  const spawn = dimension.spawnEntity.bind(dimension);
  dimension.spawnEntity = () => { throw new Error("unloaded"); };
  assert.match(qc("attack"), /Spawn gagal/);
  assert.equal(stored()[0].state, "retry");
  dimension.spawnEntity = (...args) => {
    if (dimension.spawned.length) throw new Error("interrupted");
    return spawn(...args);
  };
  assert.match(qc("attack"), /1\/2/);
  assert.deepEqual(stored()[0].attackers, ["0"]);
  assert.match(qc("attack"), /active/);
});

test("invalid saved data starts a new grace period", async t => {
  t.mock.method(console, "warn", () => {});
  world.data.set("warchief:p05_villages", "{invalid");
  await reload();
  go(0);
  assert.equal(stored()[0].state, "peace");
  assert.equal(dimension.spawned.length, 0);
});
