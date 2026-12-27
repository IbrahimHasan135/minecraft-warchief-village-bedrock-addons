# Phase 05 — Population and random attacks

Local checkpoint 0.5.0 targets Bedrock 1.26.40 with stable `@minecraft/server` 2.9.0. In-game acceptance is open. Use a copy of a world, especially for the attack tests. Villagers can die.

## Population audit

The comparison against [Mojang villager_v2 at v1.26.40.05](https://github.com/Mojang/bedrock-samples/blob/v1.26.40.05/behavior_pack/entities/villager_v2.json) found that the base components, work schedule, birth and growth events already match. In b58699b the direct spawn selector had lost the baby/adult and profession branches. It could apply a Toolsmith catalog without adult or breeding groups. The direct farmer and armorer routes also selected trade catalogs in place of professions. The librarian route applied a second catalog even to cartographers.

`behavior_pack/entities/villager_v2.json` restores the 5/95 age split and vanilla profession pools. Direct profession branches reuse the existing `become_*` events, including the Farmer schedule, through [event triggers](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/entityreference/examples/eventactions/trigger?view=minecraft-bedrock-stable). Existing workstation weights and all 26 tables stay intact. The patch does not reroll already saved villagers. Test newly spawned and previously saved villagers separately.

The [farm goal](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/entityreference/examples/entitygoals/minecraftbehavior_harvest_farm_block?view=minecraft-bedrock-stable) uses inventory. [Item sharing](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/entityreference/examples/entitygoals/minecraftbehavior_share_items?view=minecraft-bedrock-stable) and [breeding](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/entityreference/examples/entitygoals/minecraftbehavior_make_love?view=minecraft-bedrock-stable) stay native. No free food, baby spawns, bed claims or AI overrides are added by script.

## Attack design

`src/main.ts` registers `src/phase05/attacks.ts`. Settings and scoring live in `policy.ts`, local queries and spawn safety in `village.ts`. Compiled scripts are under `behavior_pack/scripts/phase05/`. Pack manifests, npm version and packaging follow the Phase 05 version convention. Rebuild with `npm test`, `npm run validate`, then `npm run package`. The tests require Node with `node:module.registerHooks` (tested on 24.14.1).

- Every 10 seconds, search loaded blocks around Survival/Adventure players in the Overworld. Use the nearest bell within 24 horizontal blocks and ±6 vertically. Bell areas within 64 horizontal blocks share scheduling. No full-world entity scans.
- Require a bed within a 49 × 13 × 49 box around the bell, at least 5 villagers within 32 blocks, including 2 adults, non-Peaceful difficulty and mob spawning enabled. This approximates a village. It cannot check bed ownership.
- Score = villagers + 2 × recruited Soldiers + 3 × Expert/Master villagers. Count ownership from Phase 02 or native taming on the Iron Golem replacement. Mercenaries and unclaimed Soldiers do not contribute.
- The stable API lacks direct trade tier access. [Molang](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/molangreference/examples/molangconcepts/queryfunctions?view=minecraft-bedrock-stable) supplies `query.trade_tier`. [Mojang's client](https://github.com/Mojang/bedrock-samples/blob/v1.26.40.05/resource_pack/entity/villager_v2.entity.json) indexes levels from zero. A [behavior controller](https://learn.microsoft.com/en-us/minecraft/creator/documents/animations/behaviorpackanimationscontrollers?view=minecraft-bedrock-stable) in `animation_controllers/warchief_trade_tier.json` signals threshold crossings via [entity properties](https://learn.microsoft.com/en-us/minecraft/creator/documents/introductiontoentityproperties?view=minecraft-bedrock-stable). Only adult villager_v2 contributes this bonus. Confirm server-side Molang behavior in QC.
- First check after 5 minutes of world time. Retry once per minute after an unsuccessful roll. The values below are initial balance choices.

| Threat | Attack | Chance per check | Pillager | Vindicator |
| --- | --- | ---: | ---: | ---: |
| <12 | Skirmish | 20% | 2 | 0 |
| 12–23 | Assault | 30% | 3 | 1 |
| ≥24 | Major Assault | 40% | 5 | 2 |

- [Dimension queries](https://learn.microsoft.com/en-us/minecraft/creator/scriptapi/minecraft/server/dimension?view=minecraft-bedrock-stable) restrict spawn points to loaded, open surface columns on selected ground, 10–34 blocks from the bell, ≥9 blocks from players and ≥6 from villagers horizontally. Require a clear ray toward an adult within attack range, two air blocks and space between spawns. Inspect at most 48 candidates. If there are too few, defer the whole wave. A partial engine failure tracks exactly the successful spawns. Native AI controls movement. Enclosed or densely built villages may have no suitable sites.
- [World properties and absolute time](https://learn.microsoft.com/en-us/minecraft/creator/scriptapi/minecraft/server/world?view=minecraft-bedrock-stable) persist up to 96 area records. Tracked deaths or a 4-minute timeout begin a random 10–30 minute cooldown. Unloading a chunk does not count as a death. No forced despawns or changes to loot. Moving the clock manually can affect timers.
- The stable API has no direct Raid status. Delay for 2 minutes on a nearby Omen or detected raid-type mob, and extend nearby schedules on observed [vanilla wave events](https://learn.microsoft.com/en-us/minecraft/creator/scriptapi/minecraft/server/worldafterevents?view=minecraft-bedrock-stable). See [Pillager](https://github.com/Mojang/bedrock-samples/blob/v1.26.40.05/behavior_pack/entities/pillager.json) and [Vindicator](https://github.com/Mojang/bedrock-samples/blob/v1.26.40.05/behavior_pack/entities/vindicator.json). Patrols and witches can also delay attacks. Vanilla mobs [can join raids](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/entityreference/examples/entitycomponents/minecraftcomponent_can_join_raid?view=minecraft-bedrock-stable), so starting a Raid during an existing attack can mix encounters. The script does not invoke Raid events, cancel Raids, change effects or touch rewards.

## Validation checkpoint

13 automated tests on compiled scripts and entity JSON passed. `tests/bedrock.js` substitutes a small fake world. `tests/phase05.test.js` exercises the registration callbacks, death, timing, multiplayer, spawn failures and reload. `scripts/validate.js` checks controller wiring, version consistency and the older trade requirements. The local 58-file archive passed ZIP integrity checks.

[Microsoft Creator Tools](https://learn.microsoft.com/en-us/minecraft/creator/documents/mctoolsoverview) 0.23.1 offline, compared against an archive rebuilt from b58699b. Main suite passed with 0 errors and 13 warnings. The stricter cooperative add-on suite failed on 48 inherited findings, including overrides of vanilla IDs and legacy paths/names. Both lists of warnings/errors matched the baseline. These checks do not run the game.

## QC 05 — checklist untuk pemain

Pakai salinan world, aktifkan BP dan RP, simpan cadangan sebelum serangan. Untuk [perintah QC](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/commandsreference/examples/commands/scriptevent?view=minecraft-bedrock-stable) pakai akun operator dengan cheats di world uji. Berdiri dekat bell. `rules.debug` mengaktifkan dua perintah ini. Serangan otomatis tetap bekerja tanpa cheats.

```mcfunction
/scriptevent warchief:phase5 status
/scriptevent warchief:phase5 attack
```

`status` hanya membaca kondisi. `attack` melewati masa tenang awal dan undian acak, tetap memeriksa keamanan, Raid, gelombang aktif dan cooldown. Untuk membandingkan ukuran dengan cepat, gunakan salinan terpisah sebelum menyerang.

- [ ] **05-01** Buka world baru dan salinan world lama. Cek Content Log. Uji Villager baru dari egg serta desa alami. Pastikan profesi bervariasi, bayi tidak bisa diconscript, Farmer bekerja dan Librarian baru menawarkan Writ di Journeyman, Banner putih di Expert serta Writ lagi di Master.
- [ ] **05-02** Dalam Creative, siapkan 2 dewasa, 1 komposter yang diklaim Farmer, ladang wortel matang, rumah, bell, akses ke bed dan mobGriefing aktif. Mulai dengan 2 bed. Tambah bed kosong yang bisa dijangkau. Amati panen, tanam ulang, berbagi dan bayi selama beberapa hari di chunk aktif tanpa melempar makanan. Catat hari dan perubahan jumlah dewasa/bayi.
- [ ] **05-03** Jalankan status pada populasi 2, 5, 12 dan 24. Untuk menguji bonus, bawa satu Soldier yang sudah direkrut dari luar radius agar jumlah Villager tidak berubah. Naikkan satu Villager dari Journeyman ke Expert lalu Master. Pastikan skor berubah +2 lalu +3, dan tidak bertambah dua kali di Master. Cek ulang setelah reload.
- [ ] **05-04** Dalam Normal, uji attack dekat bell dengan tanah terbuka, bed, setidaknya 2 dewasa dan tanpa Bad Omen. Gunakan salinan terpisah dengan 5, 12 dan 24 Villager tanpa bonus. Harapkan 2, 4 dan 7 penyerang jika ada cukup lokasi aman. Periksa jarak, arah serangan dan respons Soldier. Di lahan tertutup, saat Peaceful, atau ketika mob spawning dimatikan, pastikan tidak ada spawn paksa.
- [ ] **05-05** Uji terpisah di Survival tanpa perintah attack. Tunggu masa tenang dan beberapa undian. Cek status tiap menit. Catat waktu serangan pertama, jumlah pemain dan jumlah musuh. Coba dua pemain di bell berdekatan.
- [ ] **05-06** Saat serangan aktif, ulangi attack lalu keluar dan masuk world. Habisi musuh atau tunggu timeout. Pastikan status cooldown bertahan setelah reload. Cek juga saat berpindah dimensi.
- [ ] **05-07** Picu Raid vanilla pada salinan lain. Cek penundaan ketika ada Omen, gelombang dan jeda antar-gelombang. Pastikan Raid, kemenangan dan hadiah tetap normal.
- [ ] **05-08** Uji ulang Writ → rekrut 1 Emerald → pedang/bow → Banner FOLLOW/PATROL, dan pastikan pemain kedua tidak mengambil alih Soldier.

Format catatan per kasus `05-xx | versi Bedrock | world lama/baru | mode | output status | hasil aktual | screenshot/log`.
