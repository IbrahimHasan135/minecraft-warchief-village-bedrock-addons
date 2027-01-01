import assert from "node:assert/strict";
import { registerHooks } from "node:module";
import { test } from "node:test";
import { Player, ItemStack, system, world } from "./bedrock.js";

registerHooks({
  resolve(name, context, next) {
    if (name === "@minecraft/server") return next(new URL("./bedrock.js", import.meta.url).href, context);
    if (name.startsWith(".") && !name.endsWith(".js")) return next(name + ".js", context);
    return next(name, context);
  }
});

test("combined entry registers both QC commands, Writ, recruitment, weapons and Banner together", async t => {
  t.mock.method(console, "warn", () => {});
  function signal() {
    const handlers = [];
    return {
      subscribe(fn) { handlers.push(fn); },
      fire(event) { for (const fn of handlers) fn(event); }
    };
  }
  const interactions = signal(), commands = signal(), timers = new Map(), queue = [];
  world.beforeEvents = { playerInteractWithEntity: interactions };
  for (const name of ["playerLeave", "entitySpawn", "entityLoad", "entityHurt", "entityDie", "dataDrivenEntityTrigger"]) {
    world.afterEvents[name] = signal();
  }
  system.afterEvents.scriptEventReceive = commands;
  system.runInterval = (fn, period) => timers.set(period, fn);
  system.run = fn => queue.push(fn);
  const advance = () => queue.splice(0).forEach(fn => fn());
  await import("../behavior_pack/scripts/main.js");
  advance();
  assert.ok(timers.has(10) && timers.has(200));
  let registered;
  system.beforeEvents.startup.fire({ blockComponentRegistry: { registerCustomComponent(id) { registered = id; } } });
  assert.equal(registered, "warchief:populate");

  const player = Object.assign(new Player(), { isValid: true, id: "qc", name: "QC", selectedSlotIndex: 0 });
  world.players = [player];
  world.difficulty = "Normal";
  world.gameRules = { doMobSpawning: true };
  let held, soldier;
  const gear = new Map(), props = new Map(), events = [], drops = [];
  const location = player.location;
  const dimension = player.dimension = {
    id: "minecraft:overworld", heightRange: { min: -64, max: 320 },
    getBlocks: () => ({ getBlockLocationIterator: () => [] }),
    getEntities: () => soldier ? [soldier] : [],
    spawnItem(item) { drops.push(item.typeId); },
    spawnEntity(typeId, at) {
      assert.equal(typeId, "minecraft:iron_golem");
      assert.equal(at, location);
      assert.equal(soldier, undefined);
      soldier = {
        dimension, location, typeId, isValid: true, setRotation() {},
        setDynamicProperty: (key, val) => props.set(key, val),
        getDynamicProperty: key => props.get(key),
        getProperty: key => key === "warchief:phase02_unit" ? true : undefined,
        triggerEvent: event => events.push(event),
        getComponent: id => id === "minecraft:equippable" ? {
          setEquipment(slot, item) { gear.set(slot, item.typeId); return true; },
          getEquipment: slot => gear.has(slot) ? { typeId: gear.get(slot) } : undefined
        } : undefined
      };
      return soldier;
    }
  };
  for (const phase of [5, 6]) {
    commands.fire({ sourceEntity: player, sourceType: "Entity", message: "status", id: "warchief:phase" + phase });
  }
  assert.equal(player.messages.length, 2);
  assert.match(player.messages[0], /Bell tidak ditemukan/);
  assert.match(player.messages[1], /Penanda tersisa=0/);

  player.getComponent = () => ({ container: { getItem: () => held, setItem: (_, item) => { held = item; } } });
  const use = (target, type) => {
    held = new ItemStack(type, 1);
    const event = { target, itemStack: held, player };
    interactions.fire(event);
    assert.equal(event.cancel, true);
    advance();
    assert.equal(held, undefined, type);
  };
  const villager = {
    isValid: true, typeId: "minecraft:villager_v2", location, dimension,
    remove() { this.isValid = false; }, getRotation() {}, getComponent() {}
  };
  use(villager, "warchief:military_token");
  assert.equal(villager.isValid, false);
  use(soldier, "minecraft:emerald");
  assert.equal(props.get("warchief:p02_owner_id"), player.id);
  use(soldier, "minecraft:iron_sword");
  assert.equal(gear.get("Mainhand"), "minecraft:iron_sword");
  use(soldier, "minecraft:bow");
  assert.equal(gear.get("Mainhand"), "minecraft:bow");
  assert.equal(events.at(-1), "warchief:set_combat_ranged");
  assert.deepEqual(drops, ["minecraft:iron_sword"]);
  held = new ItemStack("minecraft:banner", 1);
  timers.get(10)();
  assert.equal(events.at(-1), "warchief:set_follow");
  held = undefined;
  timers.get(10)();
  assert.equal(events.at(-1), "warchief:set_patrol");
});
