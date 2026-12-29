// Subset used by the Phase 05 and 06 scripts. No Minecraft client is involved.
export const Difficulty = { Peaceful: "Peaceful" };
export const GameMode = { Survival: "Survival", Adventure: "Adventure" };
export const ScriptEventSource = { Entity: "Entity" };
export const PlayerPermissionLevel = { Operator: 2 };
export const EquipmentSlot = { Chest: "Chest", Mainhand: "Mainhand" };
export const ItemComponentTypes = { Food: "minecraft:food" };
export const EntityDamageCause = { entityAttack: "entityAttack" };
export class ItemStack {
  constructor(typeId, amount) { this.typeId = typeId; this.amount = amount; }
}
export const EntityComponentTypes = {
  Equippable: "minecraft:equippable", Inventory: "minecraft:inventory",
  IsBaby: "minecraft:is_baby", Tameable: "minecraft:tameable", IsIllagerCaptain: "minecraft:is_illager_captain",
  SkinId: "minecraft:skin_id", Variant: "minecraft:variant"
};

export class BlockVolume {
  constructor(from, to) {
    this.from = from;
    this.to = to;
  }
}

export class Player {
  location = { x: 0, y: 64, z: 0 };
  playerPermissionLevel = 2;
  messages = [];
  mode = "Survival";
  effects = new Set();
  getGameMode() { return this.mode; }
  getEffect(name) { return this.effects.has(name); }
  sendMessage(message) { this.messages.push(message); }
}

function signal() {
  return { subscribe(callback, options) { this.fire = callback; this.options = options; } };
}

export const system = {
  run(callback) { this.next = callback; },
  beforeEvents: { startup: signal() },
  afterEvents: { scriptEventReceive: signal() },
  runInterval(callback, interval) { this.tick = callback; this.interval = interval; }
};
export const world = {
  afterEvents: { entityDie: signal(), dataDrivenEntityTrigger: signal() },
  getDifficulty() { return this.difficulty; },
  getAllPlayers() { return this.players; },
  getAbsoluteTime() { return this.now; },
  getDynamicProperty(key) { return this.data.get(key); },
  setDynamicProperty(key, value) { this.data.set(key, value); }
};
