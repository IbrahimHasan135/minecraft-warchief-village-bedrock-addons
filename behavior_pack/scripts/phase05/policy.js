const second = 20;
const minute = 60 * second;
export const rules = {
    scanInterval: 10 * second,
    checkInterval: minute,
    firstPeace: 5 * minute,
    raidDelay: 2 * minute,
    timeout: 4 * minute,
    minCooldown: 10 * minute,
    maxCooldown: 30 * minute,
    bellRadius: 24,
    verticalRange: 6,
    populationRadius: 32,
    sharedRadius: 64,
    raidRadius: 96,
    minVillagers: 5,
    minAdults: 2,
    minRing: 10,
    maxRing: 34,
    playerBuffer: 9,
    villagerBuffer: 6,
    maxSlope: 3,
    pillagerRange: 15,
    vindicatorRange: 11.5,
    spawnAttempts: 48,
    maxRecords: 96,
    debug: true
};
export function threat(census) {
    const score = census.villagers + 2 * census.soldiers + 3 * census.experts;
    if (score >= 24)
        return { score, name: "Major Assault", chance: 0.4, pillagers: 5, vindicators: 2 };
    if (score >= 12)
        return { score, name: "Assault", chance: 0.3, pillagers: 3, vindicators: 1 };
    return { score, name: "Skirmish", chance: 0.2, pillagers: 2, vindicators: 0 };
}
export function distanceXZ(a, b) {
    return Math.hypot(a.x - b.x, a.z - b.z);
}
export function finish(village, now) {
    delete village.attackers;
    village.state = "cooldown";
    village.until = now + rules.minCooldown +
        Math.floor(Math.random() * (rules.maxCooldown - rules.minCooldown + 1));
}
export function attackBlocked(village, now, manual) {
    // Operator QC can skip the initial delay and failed rolls only.
    return village.state === "active" ||
        (now < village.until && !(manual && (village.state === "peace" || village.state === "retry")));
}
//# sourceMappingURL=policy.js.map