import { Difficulty, GameMode, Player, PlayerPermissionLevel, ScriptEventSource, system, world } from "@minecraft/server";
import { attackBlocked, distanceXZ, finish, guardTarget, rollWave, rules, threat } from "./policy.js";
import { inspectVillage, nearestBell, raidWarning, reinforce, spawnPositions } from "./village.js";
const STORAGE = "warchief:p05_villages";
// Up to 21 entity IDs per record. Keep each page below the dynamic property string limit.
const PAGE = 24;
const pageKey = (offset) => offset === 0 ? STORAGE : `${STORAGE}_${offset / PAGE}`;
let villages;
function records() {
    if (!villages) {
        villages = [];
        for (let offset = 0; offset < rules.maxRecords; offset += PAGE) {
            const data = world.getDynamicProperty(pageKey(offset));
            if (typeof data !== "string")
                break;
            try {
                const list = JSON.parse(data);
                if (!Array.isArray(list) || !list.every(v => v?.bell && Number.isFinite(v.until))) {
                    throw new Error("Invalid village list");
                }
                villages.push(...list);
                if (list.length !== PAGE)
                    break; // Also reads the single long list from 0.5.0.
            }
            catch (error) {
                console.warn(`[Warchief] Data desa tidak valid. Jadwal akan dimulai ulang. ${String(error)}`);
            }
        }
    }
    return villages;
}
function save() {
    const list = records();
    for (let offset = 0; offset < list.length; offset += PAGE) {
        world.setDynamicProperty(pageKey(offset), JSON.stringify(list.slice(offset, offset + PAGE)));
    }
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
    const village = {
        bell: { ...bell }, state: "peace", until: now + rules.firstPeace, nextGuard: now + rules.guardInterval
    };
    list.push(village);
    save();
    return village;
}
function processVillage(player, action) {
    const dimension = player.dimension;
    if (dimension.id !== "minecraft:overworld")
        return "Hanya di Overworld.";
    const auto = action === "auto";
    if (auto && !dimension.getEntities({
        location: player.location, maxDistance: rules.populationRadius + rules.bellRadius + 4,
        families: ["villager"], closest: 1
    }).length)
        return "";
    const bell = nearestBell(player);
    if (!bell)
        return `Bell tidak ditemukan dalam ${rules.bellRadius} blok (vertikal ±${rules.verticalRange}).`;
    const now = world.getAbsoluteTime();
    const manual = action === "attack";
    const nearby = records().filter(v => distanceXZ(v.bell, bell) <= rules.sharedRadius);
    // Nearby bells share a window even across chunk boundaries and different players.
    let village = nearby.find(v => attackBlocked(v, now, manual)) ?? nearby[0];
    const central = distanceXZ(player.location, bell) <= rules.guardActivation;
    if (auto && village && attackBlocked(village, now, false) &&
        (!central || village.state === "active" || (village.nextGuard ?? 0) > now))
        return "";
    const { census, hasBed, adults, villagers, free } = inspectVillage(dimension, bell);
    const tier = threat(census);
    const target = guardTarget(census.villagers);
    const eligible = hasBed && census.villagers >= rules.minVillagers && census.adults >= rules.minAdults;
    const allowed = world.getDifficulty() !== Difficulty.Peaceful && world.gameRules.doMobSpawning;
    if (action === "status") {
        const remaining = village ? Math.max(0, Math.ceil((village.until - now) / 20)) : 0;
        const danger = raidWarning(dimension, bell);
        const mode = player.getGameMode();
        const guard = !eligible || !allowed ? "syarat desa belum terpenuhi" :
            mode !== GameMode.Survival && mode !== GameMode.Adventure ? "perlu Survival/Adventure" :
                !central ? `dekati bell (≤${rules.guardActivation} blok)` :
                    census.soldiers + free >= target ? "target tercapai" :
                        danger || village?.state === "active" || (village?.state === "raid" && remaining > 0) ?
                            "menunggu aman" : "menunggu cek lokasi";
        return [
            `Bell ${bell.x} ${bell.y} ${bell.z} | bed=${hasBed} | mobGriefing=${world.gameRules.mobGriefing}`,
            `Villager=${census.villagers} (dewasa=${census.adults}) | Soldier=${census.soldiers} | Expert/Master=${census.experts}`,
            `Threat=${tier.score} | ${tier.name} | Musuh=${tier.min}–${tier.max}`,
            `Radius=${rules.populationRadius} | Soldier bebas=${free} | Total/target=${census.soldiers + free}/${target} | Jarak bell=${Math.round(distanceXZ(player.location, bell))}`,
            `Desa siap=${eligible} | spawn aktif=${allowed} | Omen/musuh=${danger} | Penjaga=${guard}`,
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
    if (auto && central && village.state !== "active" && (village.nextGuard ?? 0) <= now) {
        // Reserve the cooldown before spawning so another player, reload or failed spawn cannot repeat it.
        if (free + census.soldiers < target && !(village.state === "raid" && village.until > now) &&
            !raidWarning(dimension, bell)) {
            village.nextGuard = now + rules.guardInterval;
            save();
            reinforce(dimension, bell);
        }
        else {
            village.nextGuard = now + 3 * rules.guardInterval;
        }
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
    if (!manual && Math.random() >= tier.chance) {
        save();
        return "";
    }
    const wave = rollWave(tier);
    const positions = spawnPositions(dimension, bell, villagers, adults, wave);
    if (positions.length < tier.min) {
        save();
        return `Lokasi aman kurang (${positions.length}/${tier.min}).`;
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
        defender.sendMessage(`[Warchief] ${tier.name}! ${ids.length} musuh menyerang desa.`);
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