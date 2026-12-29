import { BlockVolume, Difficulty, EntityComponentTypes, Player, PlayerPermissionLevel, ScriptEventSource, system, world } from "@minecraft/server";
const foundation = "warchief:foundation";
const floor = "minecraft:cobblestone";
// At most three points, reset on reload. A marker doesn't distinguish /place from generation.
const lastSpawn = new Map();
const roles = {
    resident: ["minecraft:villager_v2", "minecraft:become_unskilled"],
    farmer: ["minecraft:villager_v2", "minecraft:become_farmer"],
    librarian: ["minecraft:villager_v2", "minecraft:become_librarian"],
    soldier: ["minecraft:iron_golem", "minecraft:from_village"],
    guard: ["minecraft:pillager", "minecraft:entity_spawned"],
    captain: ["minecraft:pillager", "minecraft:spawn_as_illager_captain"],
    mercenary: ["minecraft:wolf", "minecraft:spawn_wild_adult"]
};
function spawn(dimension, at, role) {
    const [type, spawnEvent] = roles[role];
    try {
        return dimension.spawnEntity(type, at, { initialPersistence: true, spawnEvent });
    }
    catch (error) {
        // Some builds only accept the publicly summonable villager alias.
        if (type !== "minecraft:villager_v2")
            throw error;
        // Supply one event at creation. The default event would roll age and profession first.
        const entity = dimension.spawnEntity("minecraft:villager", at, { initialPersistence: true, spawnEvent });
        if (entity.typeId !== type) {
            console.warn(`[Warchief 06] Expected ${type} for ${role}, got ${entity.typeId}.`);
        }
        return entity;
    }
}
// Each marker belongs to its own chunk. After consumption, only an ordinary floor remains.
function populate(block) {
    if (!block.isValid || block.typeId !== foundation)
        return;
    const { dimension, x, y, z } = block;
    const role = String(block.permutation.getAllStates()["warchief:role"]);
    if (dimension.id !== "minecraft:overworld" || !Object.prototype.hasOwnProperty.call(roles, role)) {
        block.setType(floor);
        return;
    }
    const hostile = role === "guard" || role === "captain";
    if (!world.gameRules.doMobSpawning || (hostile && world.getDifficulty() === Difficulty.Peaceful)) {
        block.setType(floor);
        return;
    }
    const at = { x: x + 0.5, y: y + 1, z: z + 0.5 };
    if (!block.above()?.isAir || !block.above(2)?.isAir) {
        block.setType(floor);
        return;
    }
    // Defer an occupied spot, including players entering a newly generated camp.
    if (dimension.getEntities({ location: at, maxDistance: 1, closest: 1 }).length)
        return;
    block.setType(floor);
    try {
        const entity = spawn(dimension, at, role);
        entity.addTag("warchief:p06_" + role);
        const category = hostile ? "Pos" : role === "mercenary" ? "Camp" : "Desa";
        lastSpawn.set(category, `${x} ${y + 1} ${z}`);
        // Profession events set the variant. The core village event skips its age/job
        // roll when that component exists, but still applies biome clothing and skin.
        if (entity.typeId === "minecraft:villager_v2") {
            system.run(() => {
                try {
                    if (entity.isValid && entity.hasComponent(EntityComponentTypes.Variant) &&
                        !entity.hasComponent(EntityComponentTypes.SkinId)) {
                        entity.triggerEvent("minecraft:spawn_from_village");
                    }
                }
                catch (error) {
                    console.warn(`[Warchief 06] Villager appearance: ${String(error)}`);
                }
            });
        }
    }
    catch (error) {
        // Never re-arm after a partial failure and risk duplicate inhabitants.
        console.warn(`[Warchief 06] ${role} at ${x} ${y} ${z}: ${String(error)}`);
    }
}
system.beforeEvents.startup.subscribe(({ blockComponentRegistry }) => {
    blockComponentRegistry.registerCustomComponent("warchief:populate", {
        beforeOnPlayerPlace(event) { event.cancel = true; },
        onTick({ block }) {
            try {
                populate(block);
            }
            catch (error) {
                console.warn(`[Warchief 06] Marker: ${String(error)}`);
            }
        }
    });
});
// Count patrol captains observed this session. Outpost captains use a different event.
let patrols = 0;
world.afterEvents.dataDrivenEntityTrigger.subscribe(({ entity }) => {
    if (entity.isValid && entity.dimension.id === "minecraft:overworld")
        patrols++;
}, { entityTypes: ["minecraft:pillager"], eventTypes: ["minecraft:promote_to_patrol_captain"] });
function status(player) {
    const { dimension, location } = player;
    if (dimension.id !== "minecraft:overworld")
        return "Hanya di Overworld.";
    const x = Math.floor(location.x), y = Math.floor(location.y), z = Math.floor(location.z);
    let markers = 0;
    // Four disjoint tiles keep each query below 32K blocks, even near unloaded chunks.
    for (const [x0, x1] of [[x - 32, x], [x + 1, x + 32]]) {
        for (const [z0, z1] of [[z - 32, z], [z + 1, z + 32]]) {
            const volume = new BlockVolume({ x: x0, y: Math.max(y - 12, dimension.heightRange.min), z: z0 }, { x: x1, y: Math.min(y + 12, dimension.heightRange.max - 1), z: z1 });
            const matches = dimension.getBlocks(volume, { includeTypes: [foundation] }, true);
            for (const _ of matches.getBlockLocationIterator())
                markers++;
        }
    }
    const counts = {};
    let pillagers = 0, captains = 0;
    for (const e of dimension.getEntities({ location, maxDistance: 48 })) {
        if (e.typeId === "minecraft:pillager") {
            pillagers++;
            if (e.hasComponent(EntityComponentTypes.IsIllagerCaptain))
                captains++;
        }
        for (const label of e.getTags()) {
            if (!label.startsWith("warchief:p06_"))
                continue;
            const key = label.slice("warchief:p06_".length);
            counts[key] = (counts[key] ?? 0) + 1;
        }
    }
    return [
        `Penanda tersisa=${markers} | mobSpawning=${world.gameRules.doMobSpawning} | ${world.getDifficulty()}`,
        `Penghuni bertanda dalam 48 blok ${JSON.stringify(counts)}`,
        `Semua Pillager dalam 48 blok=${pillagers} (Captain=${captains})`,
        `Promosi Captain Patrol teramati di Overworld sejak reload=${patrols}`,
        "Spawn penanda terakhir sesi ini (termasuk /place) " +
            (Array.from(lastSpawn, ([name, pos]) => name + " " + pos).join(" | ") || "belum ada")
    ].join("\n");
}
system.afterEvents.scriptEventReceive.subscribe(({ id, message, sourceType, sourceEntity }) => {
    if (id !== "warchief:phase6" || sourceType !== ScriptEventSource.Entity ||
        !(sourceEntity instanceof Player) || sourceEntity.playerPermissionLevel !== PlayerPermissionLevel.Operator)
        return;
    try {
        sourceEntity.sendMessage(message.trim() === "status" ? status(sourceEntity) : "/scriptevent warchief:phase6 status");
    }
    catch (error) {
        sourceEntity.sendMessage(`[QC 06] ${String(error)}`);
    }
}, { namespaces: ["warchief"] });
//# sourceMappingURL=main.js.map