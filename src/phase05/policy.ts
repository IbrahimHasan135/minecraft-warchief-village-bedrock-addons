import type { Vector3 } from "@minecraft/server";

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
  bellRadius: 64,
  verticalRange: 16,
  populationRadius: 64,
  guardInterval: 10 * second,
  guardActivation: 40,
  guardsPerGroup: 4,
  guardLimit: 12,
  sharedRadius: 64,
  raidRadius: 96,
  // A generated hamlet has three villagers and six beds. Let it enter the
  // defence loop, but give it only one initial guard so it can grow naturally.
  minVillagers: 3,
  minAdults: 2,
  minRing: 10,
  maxRing: 72,
  playerBuffer: 9,
  villagerBuffer: 6,
  maxSlope: 3,
  pillagerRange: 15,
  vindicatorRange: 11.5,
  spawnAttempts: 252,
  maxRecords: 96,
  debug: true
} as const;

export type Census = {
  villagers: number;
  adults: number;
  soldiers: number;
  experts: number;
};

export function threat(census: Census) {
  const score = census.villagers + 2 * census.soldiers + 3 * census.experts;
  if (score >= 24) return { score, name: "Major Assault", chance: 0.4, min: 14, max: 21, melee: 2 / 7 };
  if (score >= 12) return { score, name: "Assault", chance: 0.3, min: 8, max: 12, melee: 1 / 4 };
  return { score, name: "Skirmish", chance: 0.2, min: 4, max: 6, melee: 0 };
}

export function rollWave(tier: ReturnType<typeof threat>) {
  const total = tier.min + Math.floor(Math.random() * (tier.max - tier.min + 1));
  return { total, vindicators: Math.round(total * tier.melee) };
}

export type Wave = ReturnType<typeof rollWave>;

export function guardTarget(villagers: number): number {
  if (villagers < rules.minVillagers) return 0;
  if (villagers < 5) return 1;
  if (villagers < 10) return 2;
  return Math.min(rules.guardLimit, Math.floor(villagers / 10) * rules.guardsPerGroup);
}

export function distanceXZ(a: Vector3, b: Vector3): number {
  return Math.hypot(a.x - b.x, a.z - b.z);
}

export type Village = {
  bell: Vector3;
  until: number;
  state: "peace" | "retry" | "raid" | "active" | "cooldown";
  attackers?: string[];
  nextGuard?: number;
};

export function finish(village: Village, now: number): void {
  delete village.attackers;
  village.state = "cooldown";
  village.until = now + rules.minCooldown +
    Math.floor(Math.random() * (rules.maxCooldown - rules.minCooldown + 1));
}

export function attackBlocked(village: Village, now: number, manual: boolean): boolean {
  // Operator QC can skip the initial delay and failed rolls only.
  return village.state === "active" ||
    (now < village.until && !(manual && (village.state === "peace" || village.state === "retry")));
}
