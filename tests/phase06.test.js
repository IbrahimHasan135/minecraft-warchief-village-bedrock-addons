import assert from "node:assert/strict";
import { registerHooks } from "node:module";
import { beforeEach, test } from "node:test";
import { readFileSync } from "node:fs";
import { Player, system, world } from "./bedrock.js";

registerHooks({
  resolve(name, context, next) {
    if (name === "@minecraft/server") return { url: new URL("./bedrock.js", import.meta.url).href, shortCircuit: true };
    return next(name, context);
  }
});
await import("../behavior_pack/scripts/phase06/main.js");

let component, block, dimension, player, spawned, role;
system.beforeEvents.startup.fire({
  blockComponentRegistry: {
    registerCustomComponent(name, impl) {
      assert.equal(name, "warchief:populate");
      component = impl;
    }
  }
});

const tick = () => component.onTick({ block });
const status = () => system.afterEvents.scriptEventReceive.fire({
  sourceEntity: player, sourceType: "Entity", id: "warchief:phase6", message: "status"
});
const entityEvents = type => JSON.parse(
  readFileSync(new URL("../behavior_pack/entities/" + type + ".json", import.meta.url))
)["minecraft:entity"].events;

beforeEach(() => {
  role = "mercenary";
  world.gameRules = { doMobSpawning: true };
  world.difficulty = "Normal";
  spawned = [];
  player = new Player();
  dimension = player.dimension = {
    id: "minecraft:overworld", heightRange: { min: -64, max: 320 },
    getEntities: () => spawned,
    getBlocks: ({ from, to }, filter, allowUnloaded) => {
      assert.ok(allowUnloaded);
      assert.deepEqual(filter.includeTypes, ["warchief:foundation"]);
      assert.ok((to.x - from.x + 1) * (to.y - from.y + 1) * (to.z - from.z + 1) <= 32768);
      const inside = ["x", "y", "z"].every(k => from[k] <= block[k] && block[k] <= to[k]);
      return { getBlockLocationIterator: () => inside && block.typeId === "warchief:foundation" ? [block] : [] };
    },
    spawnEntity(typeId, at, options) {
      assert.equal(block.typeId, "minecraft:cobblestone");
      const tags = [];
      const e = {
        typeId, at, options, addTag: tag => tags.push(tag), getTags: () => tags,
        hasComponent: id => id === "minecraft:is_illager_captain" && options.spawnEvent.endsWith("illager_captain")
      };
      spawned.push(e);
      return e;
    }
  };
  block = {
    dimension, x: -6, y: 63, z: 1, isValid: true, typeId: "warchief:foundation",
    permutation: { getAllStates: () => ({ "warchief:role": role }) },
    setType(id) { this.typeId = id; },
    above: () => ({ isAir: true })
  };
});

for (const [key, type, event] of [
  ["resident", "villager_v2", "become_unskilled"], ["farmer", "villager_v2", "become_farmer"],
  ["librarian", "villager_v2", "become_librarian"], ["soldier", "iron_golem", "from_village"],
  ["guard", "pillager", "entity_spawned"],
  ["captain", "pillager", "spawn_as_illager_captain"], ["mercenary", "wolf", "spawn_wild_adult"]
]) {
  test("06 one persistent " + key + " per generated marker, even on a second tick", () => {
    role = key;
    if (type !== "pillager") assert.ok(entityEvents(type)["minecraft:" + event]);
    tick();
    tick();
    assert.equal(spawned.length, 1);
    assert.equal(spawned[0].typeId, "minecraft:" + type);
    assert.deepEqual(spawned[0].options, { initialPersistence: true, spawnEvent: "minecraft:" + event });
    assert.deepEqual(spawned[0].at, { x: -5.5, y: 64, z: 1.5 });
    assert.deepEqual(spawned[0].getTags(), ["warchief:p06_" + role]);
  });
}

test("06 villager alias gets one explicit profession event", () => {
  const create = dimension.spawnEntity;
  const calls = [];
  dimension.spawnEntity = (id, at, options) => {
    calls.push(id);
    if (id.endsWith("_v2")) throw Error("not summonable");
    return create("minecraft:villager_v2", at, options);
  };
  role = "farmer";
  tick();
  assert.deepEqual(calls, ["minecraft:villager_v2", "minecraft:villager"]);
  assert.equal(spawned[0].options.spawnEvent, "minecraft:become_farmer");
  assert.deepEqual(spawned[0].getTags(), ["warchief:p06_farmer"]);
});

test("06 biome skin initialization must not reroll a villager's age or job", () => {
  const event = entityEvents("villager_v2")["minecraft:spawn_from_village"];
  assert.deepEqual(event.sequence[0].filters, { test: "has_component", operator: "!=", value: "minecraft:variant" });
  for (const [valid, job, skin, expected] of [
    [true, true, false, ["minecraft:spawn_from_village"]], [false, true, false, []],
    [true, false, false, []], [true, true, true, []]
  ]) {
    role = "librarian";
    block.typeId = "warchief:foundation";
    tick();
    const villager = spawned.pop();
    const events = [];
    villager.isValid = valid;
    villager.hasComponent = key => key === "minecraft:variant" ? job : skin;
    villager.triggerEvent = name => events.push(name);
    system.next();
    assert.deepEqual(events, expected);
  }
});

test("06 occupied floor is deferred, blocked headroom never suffocates a new mob", () => {
  spawned.push(player);
  tick();
  assert.equal(block.typeId, "warchief:foundation");
  spawned.pop();
  tick();
  assert.equal(spawned.length, 1);
  spawned.pop();
  block.typeId = "warchief:foundation";
  block.above = n => ({ isAir: n !== 2 });
  tick();
  assert.equal(block.typeId, "minecraft:cobblestone");
  assert.equal(spawned.length, 0);
});

test("06 manual placement, unknown roles, other dimensions and disabled mob spawning are safe", () => {
  const event = { cancel: false };
  component.beforeOnPlayerPlace(event);
  assert.equal(event.cancel, true);
  for (const [name, where, enabled] of [
    ["empty", "overworld", true], ["resident", "nether", true], ["captain", "the_end", true],
    ["mercenary", "overworld", false], ["guard", "overworld", false]
  ]) {
    block.typeId = "warchief:foundation";
    role = name;
    dimension.id = "minecraft:" + where;
    world.gameRules.doMobSpawning = enabled;
    tick();
    assert.equal(block.typeId, "minecraft:cobblestone");
    assert.equal(spawned.length, 0);
  }
});

test("06 Peaceful clears hostile markers and still populates camps", () => {
  world.difficulty = "Peaceful";
  for (role of ["guard", "captain", "mercenary"]) {
    block.typeId = "warchief:foundation";
    tick();
    assert.equal(block.typeId, "minecraft:cobblestone");
  }
  assert.deepEqual(spawned.map(e => e.typeId), ["minecraft:wolf"]);
});

test("06 a failure after spawn is logged once and cannot duplicate the mob", t => {
  const log = t.mock.method(console, "warn", () => {});
  const create = dimension.spawnEntity;
  dimension.spawnEntity = (...args) => {
    const e = create(...args);
    e.addTag = () => { throw Error("tag failed"); };
    return e;
  };
  tick();
  tick();
  assert.equal(log.mock.callCount(), 1);
  assert.equal(spawned.length, 1);
  assert.equal(block.typeId, "minecraft:cobblestone");
});

test("06 operator status separates garrison captains from observed patrol promotions", () => {
  const promos = world.afterEvents.dataDrivenEntityTrigger;
  assert.deepEqual(promos.options, {
    entityTypes: ["minecraft:pillager"], eventTypes: ["minecraft:promote_to_patrol_captain"]
  });
  role = "captain";
  tick();
  player.playerPermissionLevel = 1;
  status();
  assert.equal(player.messages.length, 0);
  player.playerPermissionLevel = 2;
  status();
  assert.match(player.messages[0], /tersisa=0.*\n.*"captain":1.*\n.*Captain=1.*\n.*reload=0/);
  promos.fire({ entity: { isValid: true, dimension } });
  status();
  assert.match(player.messages[1], /reload=1/);
  assert.equal(spawned.length, 1);
});

test("06 counts each marker once on tile boundaries and remembers one observed point per category", () => {
  block.x = 0;
  block.z = 0;
  status();
  assert.match(player.messages.at(-1), /tersisa=1/);
  for (const [x, name] of [[-32, "guard"], [32, "resident"], [1, "mercenary"], [0, "captain"]]) {
    spawned.length = 0;
    block.x = x;
    role = name;
    block.typeId = "warchief:foundation";
    tick();
  }
  status();
  const log = player.messages.at(-1);
  assert.match(log, /termasuk \/place/);
  assert.match(log, /Desa 32 64 0/);
  assert.match(log, /Camp 1 64 0/);
  assert.match(log, /Pos 0 64 0/);
  assert.doesNotMatch(log, /Pos -32/);
});
