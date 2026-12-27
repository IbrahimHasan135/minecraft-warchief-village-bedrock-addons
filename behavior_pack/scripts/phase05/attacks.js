import { Difficulty, GameMode, Player, PlayerPermissionLevel, ScriptEventSource, system, world } from "@minecraft/server";
import { attackBlocked, distanceXZ, finish, rules, threat } from "./policy.js";
import { inspectVillage, nearestBell, raidWarning, spawnPositions } from "./village.js";
const STORAGE = "warchief:p05_villages";
let villages;
function records() {
    if (!villages) {
        const data = world.getDynamicProperty(STORAGE);
        villages = [];
        if (typeof data === "string") {
            try {
                const list = JSON.parse(data);
                if (!Array.isArray(list) || !list.every(v => v?.bell && Number.isFinite(v.until))) {
                    throw new Error("Invalid village list");
                }
                villages = list;
            }
            catch (error) {
                console.warn(`[Warchief] Data desa tidak valid. Jadwal akan dimulai ulang. ${String(error)}`);
            }
        }
    }
    return villages;
}
function save() {
    world.setDynamicProperty(STORAGE, JSON.stringify(records()));
}
function updateAttacks(now, killed) {
    let changed = false;
    for (const village of records()) {
        if (village.state !== "active")
            continue;
        if (killed && village.attackers?.includes(killed)) {
            village.attackers = village.attackers.filter(id => id !== killed);
            changed = true;
        }
        // An unloaded entity is not necessarily dead. Keep its ID until death or timeout.
        if (now >= village.until || !village.attackers?.length) {
            finish(village, now);
            changed = true;
        }
    }
    if (changed)
        save();
}
function remember(bell, now) {
    const list = records();
    if (list.length >= rules.maxRecords) {
        const expired = list.findIndex(v => v.state !== "active" && v.until <= now);
        if (expired < 0)
            return;
        list.splice(expired, 1);
    }
    const village = { bell: { ...bell }, state: "peace", until: now + rules.firstPeace };
    list.push(village);
    save();
    return village;
}
function processVillage(player, action) {
    const dimension = player.dimension;
    if (dimension.id !== "minecraft:overworld")
        return "Hanya di Overworld.";
    const bell = nearestBell(player);
    if (!bell)
        return `Bell tidak ditemukan dalam ${rules.bellRadius} blok (vertikal ±${rules.verticalRange}).`;
    const now = world.getAbsoluteTime();
    const manual = action === "attack";
    const nearby = records().filter(v => distanceXZ(v.bell, bell) <= rules.sharedRadius);
    // Nearby bells share a window even across chunk boundaries and different players.
    let village = nearby.find(v => attackBlocked(v, now, manual)) ?? nearby[0];
    if (action === "auto" && village && attackBlocked(village, now, false))
        return "";
    const { census, hasBed, adults, villagers } = inspectVillage(dimension, bell);
    const wave = threat(census);
    const eligible = hasBed && census.villagers >= rules.minVillagers && census.adults >= rules.minAdults;
    const allowed = world.getDifficulty() !== Difficulty.Peaceful && world.gameRules.doMobSpawning;
    if (action === "status") {
        const remaining = village ? Math.max(0, Math.ceil((village.until - now) / 20)) : 0;
        return [
            `Bell ${bell.x} ${bell.y} ${bell.z} | bed=${hasBed} | mobGriefing=${world.gameRules.mobGriefing}`,
            `Villager=${census.villagers} (dewasa=${census.adults}) | Soldier=${census.soldiers} | Expert/Master=${census.experts}`,
            `Threat=${wave.score} | ${wave.name} | Pillager=${wave.pillagers} Vindicator=${wave.vindicators}`,
            `Desa siap=${eligible} | spawn aktif=${allowed} | Omen/musuh=${raidWarning(dimension, bell)}`,
            `${village?.state ?? "belum terjadwal"} ${remaining}s | ID tersisa=${village?.attackers?.length ?? 0}`
        ].join("\n");
    }
    if (!allowed)
        return "Periksa Peaceful dan doMobSpawning.";
    if (!eligible)
        return `Butuh bed, ${rules.minVillagers} Villager, dan sedikitnya ${rules.minAdults} dewasa.`;
    if (!village) {
        const created = remember(bell, now);
        if (!created)
            return "Semua slot desa masih aktif.";
        village = created;
    }
    if (attackBlocked(village, now, manual))
        return `Tertunda (${village.state}).`;
    if (raidWarning(dimension, bell)) {
        village.state = "raid";
        village.until = now + rules.raidDelay;
        save();
        return "Tertunda karena Omen atau musuh di sekitar desa.";
    }
    village.state = "retry";
    village.until = now + rules.checkInterval;
    if (!manual && Math.random() >= wave.chance) {
        save();
        return "";
    }
    const positions = spawnPositions(dimension, bell, villagers, adults, wave);
    if (positions.length < wave.pillagers + wave.vindicators) {
        save();
        return `Lokasi aman kurang (${positions.length}/${wave.pillagers + wave.vindicators}).`;
    }
    const ids = [];
    for (const position of positions) {
        const type = ids.length < wave.vindicators ? "minecraft:vindicator" : "minecraft:pillager";
        try {
            ids.push(dimension.spawnEntity(type, position).id);
        }
        catch (error) {
            console.warn(`[Warchief] Spawn berhenti setelah ${ids.length} mob. ${String(error)}`);
            break;
        }
    }
    if (!ids.length) {
        save();
        return "Spawn gagal. Periksa Content Log.";
    }
    village.bell = bell;
    village.state = "active";
    village.until = now + rules.timeout;
    village.attackers = ids;
    save();
    for (const defender of dimension.getPlayers({ location: bell, maxDistance: rules.sharedRadius })) {
        defender.sendMessage(`[Warchief] ${wave.name}! ${ids.length} musuh menyerang desa.`);
    }
    return `Spawn ${ids.length}/${positions.length}.`;
}
export function registerPhase05Attacks() {
    system.runInterval(() => {
        updateAttacks(world.getAbsoluteTime());
        for (const player of world.getAllPlayers()) {
            try {
                if (player.getGameMode() === GameMode.Survival || player.getGameMode() === GameMode.Adventure) {
                    processVillage(player, "auto");
                }
            }
            catch (error) {
                console.warn(`[Warchief] Pemeriksaan desa ditunda. ${String(error)}`);
            }
        }
    }, rules.scanInterval);
    world.afterEvents.entityDie.subscribe(({ deadEntity }) => {
        updateAttacks(world.getAbsoluteTime(), deadEntity.id);
    }, { entityTypes: ["minecraft:pillager", "minecraft:vindicator"] });
    // Also cover the lull after the last visible raider in a wave dies.
    world.afterEvents.dataDrivenEntityTrigger.subscribe(({ entity }) => {
        if (!entity.isValid || entity.dimension.id !== "minecraft:overworld")
            return;
        const until = world.getAbsoluteTime() + rules.raidDelay;
        let changed = false;
        for (const village of records()) {
            if (village.state !== "active" && village.until < until &&
                distanceXZ(village.bell, entity.location) <= rules.raidRadius) {
                village.state = "raid";
                village.until = until;
                changed = true;
            }
        }
        if (changed)
            save();
    }, { eventTypes: [
            "minecraft:spawn_for_raid", "minecraft:spawn_for_raid_with_evoker_rider",
            "minecraft:spawn_for_raid_with_pillager_rider"
        ] });
    if (!rules.debug)
        return;
    system.afterEvents.scriptEventReceive.subscribe(({ id, message, sourceType, sourceEntity }) => {
        if (id !== "warchief:phase5" || sourceType !== ScriptEventSource.Entity ||
            !(sourceEntity instanceof Player) || sourceEntity.playerPermissionLevel !== PlayerPermissionLevel.Operator)
            return;
        const action = message.trim();
        if (action !== "status" && action !== "attack") {
            sourceEntity.sendMessage("/scriptevent warchief:phase5 status | attack");
            return;
        }
        try {
            sourceEntity.sendMessage(`[QC 05] ${processVillage(sourceEntity, action)}`);
        }
        catch (error) {
            sourceEntity.sendMessage(`[QC 05] ${String(error)}`);
        }
    }, { namespaces: ["warchief"] });
}
//# sourceMappingURL=attacks.js.map