# Phase 07 — Balance Playtest 0.7.1

Status: **playtest**, not a stable release. This build is intended for one week of normal survival testing.

## Balance target

The target is that one Soldier or Mercenary feels approximately equivalent to two or three vanilla Pillagers, without making either unit a boss. The comparison is practical rather than a raw health multiplier because Pillagers attack with crossbows and the custom units have different melee/ranged roles.

| Unit | Health | Base damage | Protection / cadence | Role |
|---|---:|---:|---|---|
| Villager Soldier | 36 | 4 | Permanent iron chestplate; melee; ranged mode 2 s | Front-line defender |
| Mercenary | 36 | 4 | Chainmail chestplate; melee/ranged; ranged mode 2 s | Mobile flexible defender |
| Vanilla Pillager | Vanilla | Vanilla | Crossbow | Raid/worldgen attacker |

Soldier and Mercenary deliberately share the same health and base damage. The Soldier has better protection, while the Mercenary has mobility and ranged flexibility. The Mercenary's ranged cooldown prevents its bow from becoming a continuous-damage upgrade over the Soldier.

## Village growth and defence

- A generated hamlet contains three villagers and six beds, so Phase 05 now accepts three villagers and two adults as the minimum viable village.
- A hamlet receives one automatic guard target first. Villages with 5–9 villagers target two guards; larger villages continue scaling by groups of four, capped at twelve.
- The existing raid wave sizes and cooldowns are unchanged in this playtest. This isolates unit balance from attack-frequency balance.
- The generated Soldier marker and the Phase 05 reinforcement system remain separate. A village can therefore start with its permanent defender and grow into additional guards.

## One-week QC

1. Compare a Soldier and Mercenary against two and then three Pillagers in an open area.
2. Check whether either custom unit kills Pillagers too quickly or survives too long.
3. Check a generated hamlet: it should gain one guard after the village conditions are met, without immediately filling with soldiers.
4. Check a village with 5–9 villagers: it should eventually target two guards.
5. Check Mercenary bow combat at close, medium, and maximum range; confirm it is useful but not an automatic replacement for a Soldier.
6. Record difficulty, equipment, terrain, number of defenders, and elapsed time for every abnormal result.

The next stable release should wait until these observations are complete. Any follow-up tuning should change one variable group at a time: unit durability, unit damage, guard population, or raid wave size.

## Reference basis

- [Minecraft Creator — `minecraft:health`](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/entityreference/examples/entitycomponents/minecraftcomponent_health?view=minecraft-bedrock-stable)
- [Minecraft Creator — `minecraft:attack`](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/entityreference/examples/entitycomponents/minecraftcomponent_attack?view=minecraft-bedrock-stable)
- [Mojang Bedrock Samples — humanoid animation controllers](https://github.com/Mojang/bedrock-samples/blob/main/resource_pack/animation_controllers/humanoid.animation_controllers.json)
