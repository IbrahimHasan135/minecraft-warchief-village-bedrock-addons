# Phase 05 — Population and random attacks

Use the combined `dist/Warchief_Village_Phase_06_0-6-2.mcaddon` for both phases. It targets Bedrock 1.26.40 with stable `@minecraft/server` 2.9.0. In-game acceptance is open. Use a copy of a world, especially for the attack tests. Villagers can die.

## Population audit

The comparison against [Mojang villager_v2 at v1.26.40.05](https://github.com/Mojang/bedrock-samples/blob/v1.26.40.05/behavior_pack/entities/villager_v2.json) found that the base components, work schedule, birth and growth events already match. In b58699b the direct spawn selector had lost the baby/adult and profession branches. It could apply a Toolsmith catalog without adult or breeding groups. The direct farmer and armorer routes also selected trade catalogs in place of professions. The librarian route applied a second catalog even to cartographers.

`behavior_pack/entities/villager_v2.json` restores the 5/95 age split and vanilla profession pools. Direct profession branches reuse the existing `become_*` events, including the Farmer schedule, through [event triggers](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/entityreference/examples/eventactions/trigger?view=minecraft-bedrock-stable). Existing workstation weights and all 26 tables stay intact. The patch does not reroll already saved villagers. Test newly spawned and previously saved villagers separately.

The [farm goal](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/entityreference/examples/entitygoals/minecraftbehavior_harvest_farm_block?view=minecraft-bedrock-stable) uses inventory. [Item sharing](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/entityreference/examples/entitygoals/minecraftbehavior_share_items?view=minecraft-bedrock-stable) and [breeding](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/entityreference/examples/entitygoals/minecraftbehavior_make_love?view=minecraft-bedrock-stable) stay native. No free food, baby spawns, bed claims or AI overrides are added by script.

## Attack design

`src/main.ts` registers `src/phase05/attacks.ts`. Settings and scoring live in `policy.ts`, local queries and spawn safety in `village.ts`. Compiled scripts are under `behavior_pack/scripts/phase05/`. Phase 05 and Phase 06 share a single script entry. Rebuild with `npm test`, `npm run validate`, then `npm run package`. The tests require Node with `node:module.registerHooks` (tested on 24.14.1).

- Every 10 seconds, search loaded blocks around Survival/Adventure players in the Overworld. The nearest bell must be within **64 blocks horizontally and ±16 vertically**. Previously the bell range was 24 and the population range was 32. Each query covers at most 29 × 33 × 29 blocks, starting from the nearest tile. Bells within 64 horizontal blocks share scheduling.
- Require at least one bed in the scanned tiles around the bell (up to 64 blocks on X/Z and ±16 vertically), 5 villagers within 64 blocks, at least 2 adults, mob spawning enabled and difficulty above Peaceful. This approximates a village. The query cannot check bed ownership. At low simulation distances unloaded chunks may leave part of the village invisible. Adjacent settlements can influence the same census.
- Score = villagers + 2 × recruited Soldiers + 3 × Expert/Master villagers. Count ownership from Phase 02 or native taming on the Iron Golem replacement. Mercenaries and unclaimed Soldiers do not contribute.
- The stable API lacks direct trade tier access. [Molang](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/molangreference/examples/molangconcepts/queryfunctions?view=minecraft-bedrock-stable) supplies `query.trade_tier`. [Mojang's client](https://github.com/Mojang/bedrock-samples/blob/v1.26.40.05/resource_pack/entity/villager_v2.entity.json) indexes levels from zero. A [behavior controller](https://learn.microsoft.com/en-us/minecraft/creator/documents/animations/behaviorpackanimationscontrollers?view=minecraft-bedrock-stable) in `animation_controllers/warchief_trade_tier.json` signals threshold crossings via [entity properties](https://learn.microsoft.com/en-us/minecraft/creator/documents/introductiontoentityproperties?view=minecraft-bedrock-stable). Only adult villager_v2 contributes this bonus. Confirm server-side Molang behavior in QC.
- First check after 5 minutes of world time. Retry once per minute after an unsuccessful roll. The values below are initial balance choices.

| Threat | Attack | Chance per check | Total enemies | Vindicators included |
| --- | --- | ---: | ---: | ---: |
| <12 | Skirmish | 20% | 4–6 | 0 |
| 12–23 | Assault | 30% | 8–12 | 2–3 |
| ≥24 | Major Assault | 40% | 14–21 | 4–6 |

- [Dimension queries](https://learn.microsoft.com/en-us/minecraft/creator/scriptapi/minecraft/server/dimension?view=minecraft-bedrock-stable) restrict spawn points to loaded, open surface columns on selected ground, 10–72 blocks from the bell, ≥9 blocks from players and ≥6 from villagers horizontally. Require a clear ray toward an adult within attack range, two air blocks and space between spawns. Inspect up to 16 candidates per requested attacker, with a hard limit of 252 candidates. A wave can shrink to the available safe positions. Defer it if fewer than the tier minimum are available. A partial engine failure tracks exactly the successful spawns. Native AI controls movement. Enclosed or densely built villages may have no suitable sites.
- [World properties and absolute time](https://learn.microsoft.com/en-us/minecraft/creator/scriptapi/minecraft/server/world?view=minecraft-bedrock-stable) persist up to 96 area records across four pages of 24, with migration from the previous single list. Tracked deaths or a 4-minute timeout begin a random 10–30 minute cooldown. Unloading a chunk does not count as a death. No forced despawns or changes to loot. Moving the clock manually can affect timers.
- The stable API has no direct Raid status. Delay for 2 minutes on a nearby Omen or detected raid-type mob, and extend nearby schedules on observed [vanilla wave events](https://learn.microsoft.com/en-us/minecraft/creator/scriptapi/minecraft/server/worldafterevents?view=minecraft-bedrock-stable). See [Pillager](https://github.com/Mojang/bedrock-samples/blob/v1.26.40.05/behavior_pack/entities/pillager.json) and [Vindicator](https://github.com/Mojang/bedrock-samples/blob/v1.26.40.05/behavior_pack/entities/vindicator.json). Patrols and witches within 96 blocks can also delay attacks. Tagged Phase 06 outpost Pillagers only block the custom wave within 32 horizontal blocks, so a neighbouring permanent post cannot lock the whole village indefinitely. Vanilla mobs [can join raids](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/entityreference/examples/entitycomponents/minecraftcomponent_can_join_raid?view=minecraft-bedrock-stable), so starting a Raid during an existing attack can mix encounters. The script does not invoke Raid events, cancel Raids, change effects or touch rewards.

## Automatic defenders

The [Mojang Iron Golem definition](https://github.com/Mojang/bedrock-samples/blob/v1.26.40.05/behavior_pack/entities/iron_golem.json) gives a golem spawned via `minecraft:from_village` a [defender role](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/entityreference/examples/entitycomponents/minecraftcomponent_dweller?view=minecraft-bedrock-stable). The script uses this event with [initialPersistence](https://learn.microsoft.com/en-us/minecraft/creator/scriptapi/minecraft/server/spawnentityoptions?view=minecraft-bedrock-stable) on the existing Soldier replacement. Vanilla spawning stays enabled. The add-on supplements the local count without intercepting eggs, Writ conversion or player-built golems.

| Villagers | 0–4 | 5–9 | 10–19 | 20–29 | 30+ |
| --- | ---: | ---: | ---: | ---: | ---: |
| Local target including recruits | 0 | 2 | 4 | 8 | 12 |

The target of four per full group of ten is a balance decision based on the [vanilla Bedrock population limit](https://minecraft.wiki/w/Iron_Golem#Villages). The actual spawn rate depends on the world. A qualifying player must be within 40 horizontal blocks of the bell. The first check registers the village. Each eligible check thereafter can add one unowned Soldier every 10 seconds. A full target or detected danger delays the next check by 30 seconds. Active attacks and Raid holds pause replenishment. Locations must be loaded, unoccupied, on safe ground near the bell and have two air blocks above. The target limits this script only. It neither removes existing units nor grants players free recruits.

## Validation checkpoint

See the [combined audit](../WORLDGEN_RESEARCH.md#audit-lokal). Simulated checks cover scheduling, spawn failures, target limits, persistence, multiplayer, both QC commands, Writ conversion, Emerald recruitment, sword, bow and Banner. Real AI and timing still need in-game QC.

## QC 05 — checklist untuk pemain

Pakai BP dan RP 0.6.2 dari satu impor di salinan world. Matikan Worldgen, Patrols dan Scout Camp lama. Fokus ulang pada **05-03, 05-04 dan 05-09**. Simpan cadangan sebelum serangan. Untuk [perintah QC](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/commandsreference/examples/commands/scriptevent?view=minecraft-bedrock-stable) pakai akun operator dengan cheats di world uji. Berdiri dekat bell. `rules.debug` mengaktifkan dua perintah ini. Serangan otomatis tetap bekerja tanpa cheats.

```mcfunction
/scriptevent warchief:phase5 status
/scriptevent warchief:phase5 attack
```

`status` hanya membaca kondisi. `attack` melewati masa tenang awal dan undian acak, tetap memeriksa keamanan, Raid, gelombang aktif dan cooldown. Untuk membandingkan ukuran dengan cepat, gunakan salinan terpisah sebelum menyerang.

- [ ] **05-01** Buka world baru dan salinan world lama. Cek Content Log. Uji Villager baru dari egg serta desa alami. Pastikan profesi bervariasi, bayi tidak bisa diconscript, Farmer bekerja dan Librarian baru menawarkan Writ di Journeyman, Banner putih di Expert serta Writ lagi di Master.
- [ ] **05-02** Dalam Creative, siapkan 2 dewasa, 1 komposter yang diklaim Farmer, ladang wortel matang, rumah, bell, akses ke bed dan mobGriefing aktif. Mulai dengan 2 bed. Tambah bed kosong yang bisa dijangkau. Amati panen, tanam ulang, berbagi dan bayi selama beberapa hari di chunk aktif tanpa melempar makanan. Catat hari dan perubahan jumlah dewasa/bayi.
- [ ] **05-03** Di desa besar coba status pada jarak 20, 40, 60 lalu 65 blok dari satu bell yang tetap termuat. Harapkan terbaca sampai 64 dan tidak terbaca setelahnya jika tak ada bell lain. Ulangi dengan populasi 2, 5, 12 dan 24. Untuk menguji bonus, bawa satu Soldier yang sudah direkrut dari luar radius agar jumlah Villager tidak berubah. Naikkan satu Villager dari Journeyman ke Expert lalu Master. Pastikan skor berubah +2 lalu +3, dan tidak bertambah dua kali di Master. Cek ulang setelah reload.
- [ ] **05-04** Dalam Normal, uji attack dekat bell dengan tanah terbuka, bed, setidaknya 2 dewasa dan tanpa Bad Omen. Gunakan salinan terpisah dengan 5, 12 dan 24 Villager tanpa bonus. Harapkan 4–6, 8–12 dan 14–21 penyerang jika ada cukup lokasi aman. Periksa jarak, arah serangan dan respons Soldier. Di lahan tertutup, saat Peaceful, atau ketika mob spawning dimatikan, pastikan tidak ada spawn paksa.
- [ ] **05-05** Uji terpisah di Survival tanpa perintah attack. Tunggu masa tenang dan beberapa undian. Cek status tiap menit. Catat waktu serangan pertama, jumlah pemain dan jumlah musuh. Coba dua pemain di bell berdekatan.
- [ ] **05-06** Saat serangan aktif, ulangi attack lalu keluar dan masuk world. Habisi musuh atau tunggu timeout. Pastikan status cooldown bertahan setelah reload. Cek juga saat berpindah dimensi.
- [ ] **05-07** Picu Raid vanilla pada salinan lain. Cek penundaan ketika ada Omen, gelombang dan jeda antar-gelombang. Pastikan Raid, kemenangan dan hadiah tetap normal.
- [ ] **05-08** Uji ulang Writ → rekrut 1 Emerald → pedang/bow → Banner FOLLOW/PATROL, dan pastikan pemain kedua tidak mengambil alih Soldier.
- [ ] **05-09** Di Survival atau Adventure, Normal, mob spawning aktif, satu bed dan sedikitnya 2 dewasa, berdiri dalam 40 blok dari bell di desa aman. Siapkan tanah terbuka. Dengan 10 Villager dan tanpa Soldier, cek `Total/target` sampai 4/4. Tunggu 60–90 detik lalu rekrut satu dengan Emerald. Target tetap 4 dan Soldier bebas berkurang satu. Cek setelah reload dan saat dua pemain hadir. Uji pula desa 5, 20 dan 30 Villager.

Format catatan per kasus `05-xx | versi Bedrock | world lama/baru | mode | output status | hasil aktual | screenshot/log`.
