# Phase 06 — Desa, outpost, camp permanen dan patroli Pillager

**Build lokal untuk QC 0.6.1** memakai Bedrock 1.26.40, Script API stabil 2.9.0 dan paket inti 0.5.0. Riset, pembuatan struktur, build dan pemeriksaan offline sudah dilakukan. Frekuensi sebenarnya, keamanan terrain, perilaku AI dan kompatibilitas Raid masih menunggu tes Bedrock. Catatan hasil [QC Phase 05](phase/PHASE_05_POPULATION_AND_RANDOM_ATTACKS.md) disimpan terpisah.

## Instalasi dan cara membandingkan

Cadangkan world utama. Untuk instalasi baru, impor `dist/Warchief_Village_Phase_06_0-6-1.mcaddon` sekali. Arsip memuat empat pack yang bisa dipilih di pengaturan world. Jika BP dan RP 0.5.0 sudah terpasang, cukup impor `Warchief_Village_Worldgen_0-6-1.mcpack` dan `Warchief_Village_Patrols_0-6-1.mcpack` dari `dist/`. Abaikan prototipe Scout Camp 0.6.0. Hindari pack lain yang mengganti Villager, Wolf, Iron Golem atau aturan patrol selama pembandingan.

Buat tiga world **baru** dengan seed, rute, difficulty, simulation distance dan jumlah pemain yang sama. Pilih generator Overworld normal, aktifkan struktur, mob spawning dan Content Log. Mulai di Normal tanpa Beta APIs. Pastikan BP dan RP inti aktif di setiap world.

| World | Aktif | Tujuan |
| --- | --- | --- |
| A | Inti 0.5.0 | QC Phase 05 dan pembanding distribusi vanilla |
| B | A + Worldgen 0.6.1 | Uji sembilan lokasi tambahan dan penghuni tanpa perubahan patroli |
| C | B + Patrols 0.6.1 | Bandingkan patroli di lokasi dan waktu yang sama dengan B |

Lokasi baru hanya ditambahkan saat terrain dibuat. Chunk yang sudah terbentuk tidak diisi ulang saat pemain mendekat. Pada salinan world lama, uji batas antara chunk lama dan baru. Tidak ada skrip penempatan bangunan di sekitar pemain atau pemulihan bangunan yang dibongkar. Melepas pack tidak membatalkan perubahan dunia. Blok penanda yang belum diproses dapat menjadi blok tak dikenal jika Worldgen dilepas. Simpan cadangan sebelum impor. Jangan pakai perintah penempatan di dekat area yang ingin dipertahankan.

## Hasil riset bentuk dan gameplay

- [Desa menurut Mojang](https://www.minecraft.net/en-us/article/village) memberi acuan untuk pusat pertemuan, rumah, profesi dan perdagangan. Desa Warchief mempunyai jalan yang menghubungkan rumah dengan bell, pintu, atap bertingkat, lentera, bed, workstation, komposter, air dan wortel matang. Rumah memakai tiga kombinasi kayu, terakota dan bata. Town menambah dua gerbang berbendera. Pengenalan desa oleh engine tetap bergantung pada penghuni dan klaim bed.
- [Outpost menurut Mojang](https://www.minecraft.net/en-us/article/pillager-outpost) memberi acuan untuk kaki menara batu, rangka dark oak, dinding birch, dek tinggi, penjaga dan persediaan. Pos Warchief memiliki jalur masuk, tangga, Captain di dek dan peti. Ukuran lebih besar menambah pagar, lapangan tembak, tenda dan area penyimpanan. Sesuai [konsep bagian 13.2](01_GAME_CONCEPT.md), penjaga yang dikalahkan tidak diganti oleh skrip. Patroli dan spawn vanilla masih bisa melintas.
- Camp memakai tenda kain bergaris sian, bendera, api unggun berpagar dan bangku. Versi besar mempunyai pagar dan sasaran latihan. Desain tidak memasang bed, bell atau peti hadiah di camp. Mercenary awal belum dimiliki siapa pun. Perekrutan 1 Emerald serta pemeriksaan pemilik tetap memakai [sistem Phase 02](../src/phase02/).
- Denah orisinal dibuat dari koordinat blok di [settlements.py](../tools/settlements.py). Tidak ada salinan bangunan vanilla, unduhan aset peta atau dependensi paket pihak ketiga. Bentuk, ukuran dan warna dapat diperiksa melalui `dist/Warchief_Village_Phase_06_0-6-1.html`. Pilih lokasi, putar, buka atap atau tampilkan titik spawn. Atlas membaca data generator saat build. Ia tidak mensimulasikan terrain, AI atau tekstur game.

| ID setelah `warchief:` | Lebar × panjang | Penghuni awal | Isi utama | Bobot |
| --- | ---: | --- | --- | ---: |
| `hamlet` | 23 × 25 | 3 Villager | 3 rumah, 6 bed | 4 |
| `village` | 33 × 25 | 7 Villager | 5 rumah, 10 bed | 5 |
| `town` | 53 × 25 | 13 Villager | 9 rumah, 18 bed, 2 gerbang | 2 |
| `watchpost` | 15 × 15 | 3 Pillager | Dek +5, 1 peti | 5 |
| `outpost` | 25 × 25 | 6 Pillager | Dek +8, 1 tenda, 1 peti | 5 |
| `fortified_outpost` | 33 × 33 | 10 Pillager | Dek +11, 3 tenda, 2 peti | 2 |
| `road_camp` | 15 × 15 | 2 Mercenary | 1 tenda | 4 |
| `mercenary_camp` | 23 × 23 | 4 Mercenary | 2 tenda, meja perbekalan | 3 |
| `mercenary_stronghold` | 31 × 31 | 9 Mercenary | 5 tenda, pagar, lapangan tembak | 1 |

Jumlah Pillager sudah termasuk satu Captain per pos. Jumlah di tabel adalah jumlah titik awal yang direncanakan. AI dapat membuat penghuni berpindah atau terbunuh. Hamlet masih di bawah minimum lima Villager untuk serangan Phase 05.

## Generator dan penempatan

[Referensi Jigsaw Microsoft](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/worldgenreference/examples/jigsawjigsawstructures?view=minecraft-bedrock-stable) menyebut sistem desa lama tidak dapat diubah lewat JSON. Belum ditemukan pengaturan stabil jarak outpost bawaan. Sementara itu, [catatan rilis 1.21.120](https://www.minecraft.net/en-us/article/minecraft--bedrock-edition-1-21-120) menyatakan Jigsaw buatan add-on sudah keluar dari eksperimen. Kedua jenis bangunan vanilla tetap aktif.

[Implementasi](../tools/package_phase06.py) mengikuti [tutorial Microsoft](https://learn.microsoft.com/en-us/minecraft/creator/documents/structures/jigsawtutorial?view=minecraft-bedrock-stable). Setiap ID memiliki satu [template pool](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/worldgenreference/examples/jigsawtemplatepools?view=minecraft-bedrock-stable) dan satu struktur utuh `rigid` sehingga rumah, bed, tangga dan penanda tetap sejajar. Variasi berasal dari sembilan profil tetap. Tidak ada pengacakan ulang tata jalan di dalam profil yang sama.

Satu [structure set](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/worldgenreference/examples/jigsawstructuresets?view=minecraft-bedrock-stable) memilih salah satu dari sembilan profil di setiap kandidat. Ini menghindari tiga percobaan kategori yang saling menimpa pada kandidat yang sama. `random_spread` memakai `spacing=12`, `separation=8`, `salt=73924753`. Sisi sel nominal 192 blok. Angka 8 mengatur padding dalam sel. Jarak aktual antarlokasi dan jarak ke tiap kategori harus diukur. Dari total bobot 31, desa mendapat 11, outpost 12 dan camp 8. Wilayah yang didominasi laut atau bioma tanpa tag yang cocok bisa kosong.

Filter [kelompok kondisi](https://learn.microsoft.com/en-us/minecraft/creator/documents/entityevents?view=minecraft-bedrock-stable) memakai `any_of` untuk tag `plains`, `savanna`, `desert`, `taiga`, `ice_plains`. Uji pembacaan filter ini di Content Log. `world_surface` mengacu ke blok non-udara teratas. Offset -1 menempatkan lapisan dasar di bawah permukaan dan lantai pada lapisan berikutnya. `beard_thin` membantu membentuk tanah di bawah bangunan. Periksa lereng, pantai, pepohonan dan gerbang pada beberapa seed. Grid bersama tidak mencegah tabrakan dengan struktur vanilla dan tidak menyediakan semua pemeriksaan `leveled` atau `block_intersection` pada [Structure Template Feature](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/featuresreference/examples/features/minecraft_structure_template_feature?view=minecraft-bedrock-stable). Bila medan rusak, catat seed, ID, koordinat dan screenshot sebelum mengubah jarak atau offset.

[Penulis NBT](../tools/structure_nbt.py) membuat [mcstructure v1 little-endian](https://wiki.bedrock.dev/nbt/mcstructure) dengan dua lapisan indeks. Nilai -1 mempertahankan blok di luar denah, sedangkan udara eksplisit membuka ruang dalam. Data bed, bell dan peti disimpan di `block_position_data`. Peti merujuk [loot table lokal](../phase06/worldgen/loot_tables/chests/ih_warchief/stores.json) melalui [LootTable](https://wiki.bedrock.dev/loot/randomized-structure-loot). Isinya bisa berupa panah, roti, iron nugget dan crossbow. Periksa bahwa loot hanya diambil sekali.

## Penghuni dan pencegahan duplikasi

[Script Worldgen](../src/phase06/main.ts) mendaftarkan [custom component](https://learn.microsoft.com/en-us/minecraft/creator/documents/scripting/custom-components?view=minecraft-bedrock-stable) pada `warchief:foundation`. [Catatan Bedrock 1.21.20](https://www.minecraft.net/en-us/article/minecraft-1-21-20-bedrock-changelog) mengonfirmasi blok hasil worldgen menerima `minecraft:tick`. [Catatan 1.26.40](https://learn.microsoft.com/en-us/minecraft/creator/documents/update1.26.40?view=minecraft-bedrock-stable) juga menjelaskan perbaikan tick ganda pada struktur. Template tidak menyimpan entitas hidup atau timer.

1. Tiap titik di chunk aktif mendapat tick setiap 35–85 tick selama penanda masih ada. Titik yang ditempati pemain atau entitas menunggu. Di luar Overworld, ketika mob spawning mati, ketika dua blok di atas terhalang atau untuk penjaga dalam Peaceful, penanda menjadi batu tanpa spawn. Mengubah difficulty sesudah itu tidak mengisi ulang lokasi.
2. Penanda berubah menjadi cobblestone **sebelum** memanggil [spawnEntity dengan initialPersistence dan spawnEvent](https://learn.microsoft.com/en-us/minecraft/creator/scriptapi/minecraft/server/spawnentityoptions?view=minecraft-bedrock-stable). Setiap marker hanya memicu satu penghuni. Jika pemanggilan gagal, cek log `[Warchief 06]`. Penanda tidak diaktifkan kembali setelah kegagalan. Penghuni dapat bergerak bebas, direkrut atau mati. Struktur tetap ada.
3. Villager mencoba `minecraft:villager_v2`, lalu alias `minecraft:villager` jika engine menolak ID internal. Uji ini penting karena [definisi Mojang](https://github.com/Mojang/bedrock-samples/blob/v1.26.40.05/behavior_pack/entities/villager_v2.json) menandai versi kedua sebagai tidak summonable. Ada satu Farmer dan satu Librarian per desa. Penduduk lain mulai tanpa profesi. Event penampilan bioma hanya dipanggil setelah komponen profesi ada dan skin belum terpasang. Event inti memeriksa varian sebelum undian umur. Verifikasi klaim dan trade di dalam game.
4. Captain pos memakai `minecraft:spawn_as_illager_captain`, sedangkan Captain patroli memakai `minecraft:promote_to_patrol_captain`. [Event Pillager Mojang](https://github.com/Mojang/bedrock-samples/blob/v1.26.40.05/behavior_pack/entities/pillager.json) memberi keduanya perilaku serangan jarak jauh. Camp memakai `minecraft:wolf` dengan `minecraft:spawn_wild_adult` sesuai entitas pengganti [Phase 02](../behavior_pack/entities/wolf.json).
5. Tidak ada pemindaian lokasi per tick oleh skrip. Status operator menghitung penanda dalam kotak ±32 blok mendatar dan ±12 vertikal, label peran awal dalam radius 48 blok, seluruh Pillager dan Captain lokal serta promosi Captain patroli yang teramati di Overworld sejak reload. Label awal tidak ikut berubah saat profesi berubah. Promosi merupakan petunjuk sesi dan bisa melewatkan kejadian. Untuk QC, tetap catat rombongan yang dilihat langsung.

## Patroli yang lebih sering

[Data asli Mojang 1.26.40.05](https://github.com/Mojang/bedrock-samples/blob/v1.26.40.05/behavior_pack/spawn_rules/pillager_patrol.json) dan [contoh Microsoft](https://learn.microsoft.com/en-us/minecraft/creator/reference/source/vanillabehaviorpack_snippets/spawn_rules/pillager_patrol?view=minecraft-bedrock-stable) menyediakan ID `minecraft:pillager_patrol`. [Paket Patrols](../phase06/patrol/spawn_rules/pillager_patrol.json) memakai ID ini dan tetap bergantung pada `minecraft:pillager_patrols_event`. Satu aturan per difficulty menghindari perebutan peluang antara kondisi yang identik. Tidak ada timer spawn tambahan.

| Pengaturan | Sampel 1.26.40.05 | Phase 06 |
| --- | --- | --- |
| `delay_filter.min/max` | 600–660 | 300–420 |
| `spawn_chance` | 20% | 20% |
| `world_age_filter.min` | 6000 | 6000 |
| Jarak dari pemain | 24–48 blok | 24–48 blok |
| Cahaya | 0–7 | 0–7 |
| Easy | 2–5, maksimum Easy | 2–5, khusus Easy |
| Normal | 2–5 | 2–8 |
| Hard | 2–5, minimum Hard | 3–10, khusus Hard |

**Koreksi catatan sebelumnya.** [Dokumentasi delay_filter](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/entityreference/examples/definitions/nestedtables/delay_filter?view=minecraft-bedrock-stable) tidak menyebut satuan min/max secara eksplisit. Gunakan angka mentah di atas. Jangan menganggap patroli muncul setiap 300–420 tick. Rasio titik tengah interval 630/360 = 1,75 hanya memberi perkiraan peluang percobaan relatif jika kondisi lain identik. [Filter umur, permukaan, jarak, kondisi desa dan bioma](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/spawnrulesreference/examples/spawnrulescomponents/spawn_rules_document?view=minecraft-bedrock-stable), kegagalan undian, lokasi aman dan batas populasi dapat mengubah jumlah yang terlihat. Catat durasi, jumlah grup per jam dan ukuran saat pertama terlihat. Bandingkan B dan C dalam kondisi setara setelah world cukup umur.

`herd` meminta satu promosi Captain dan event `minecraft:spawn_as_patrol_follower` untuk sisa anggota. Rentang pada tabel adalah target kelompok saat dibuat. Peaceful tidak memiliki cabang. Konflik dengan pack lain yang mengganti ID ini mungkin terjadi. Nonaktifkan Patrols sendiri untuk mengisolasi masalah. Controller Phase 05 bisa menunda serangan ketika menemukan Pillager dalam 96 blok dari bell.

## Audit lokal

Jalankan dari root proyek dengan Node.js 24 dan Python 3.10+ setelah `npm install`.

```sh
npm test
npm run validate
npm run package:phase6
```

- Lulus 26 tes JavaScript (13 Phase 05 dan 13 Phase 06) serta 13 tes Python (10 untuk build baru dan 3 untuk preview lama). Tes mencakup struktur, jalur dua blok melalui pintu, sisi kasur, akses workstation, tangga, peti, gerbang, filter, duplikasi, alias, rekrut liar, izin operator, atlas dan hasil bundel. Mock Script API dan simulasi jalur tidak menguji pathfinding Bedrock.
- Pemeriksaan inti mencakup 46 JSON dan 26 variasi trade. Isi 43 file BP dan 15 file RP pada bundel identik dengan arsip 0.5.0. Paket Worldgen mempunyai 34 file dan Patrols 3 file. Pemeriksaan CRC arsip lulus.
- Pembacaan ulang sembilan file NBT dari arsip dengan `prismarine-nbt` memeriksa indeks, dua lapisan, lokasi block entity dan referensi loot. Sebanyak 61 ID blok vanilla dengan 77 kombinasi status cocok dengan [registri Mojang versi target](https://github.com/Mojang/bedrock-samples/blob/v1.26.40.05/metadata/vanilladata_modules/mojang-blocks.json). Blok marker custom diperiksa melalui definisinya sendiri.
- [Microsoft Creator Tools](https://learn.microsoft.com/en-us/minecraft/creator/documents/mctoolsoverview) 0.23.1 offline, suite `main`. Worldgen 0 error dan 0 warning. Patrols 0 error dan 1 warning. Bundel 0 error dan 14 warning. Sebanyak 13 warning berasal dari paket inti. Skema komunitas tidak mencantumkan format spawn rule 1.11.0 yang dipakai sampel Mojang versi ini. Format sampel dipertahankan untuk uji Content Log.
- Suite terpisah `addon` untuk persyaratan cooperative add-on **gagal dengan 23 error pada bundel**. Temuannya meliputi override vanilla, aturan namespace dan folder, beberapa BP serta relasi BP/RP. Hasil tersebut belum memenuhi syarat distribusi cooperative add-on. Jangan membandingkan jumlah ini langsung dengan audit arsip inti yang memakai kemasan berbeda.

## Perintah dan QC Phase 06

Gunakan akun operator dengan cheats di salinan uji. Untuk tes bentuk, pakai lokasi datar yang kosong, satu bangunan per area dengan jarak cukup. Saat berdiri di permukaan, contoh [place structure](https://learn.microsoft.com/en-us/minecraft/creator/commands/commands/place?view=minecraft-bedrock-stable) memberi ruang untuk dua lapisan di bawah kaki. Perintah ini bisa menimpa blok. `true` mengabaikan tinggi awal generator. Uji frekuensi dan terrain harus memakai struktur alami. Pakai [locate structure](https://learn.microsoft.com/en-us/minecraft/creator/commands/commands/locate?view=minecraft-bedrock-stable) sebagai alat pencarian terpisah dan cek koordinat hasilnya. Ganti nama dengan ID pada tabel.

```mcfunction
/place structure warchief:hamlet ~ ~-2 ~ true
/locate structure warchief:town
/locate structure warchief:fortified_outpost
/locate structure warchief:mercenary_stronghold
/scriptevent warchief:phase6 status
```

- [ ] **06-01** Impor dan aktifkan konfigurasi A, B dan C. Periksa Content Log, dependensi, blok asing, event, format Jigsaw dan spawn rule. Status Phase 06 tersedia jika Worldgen aktif.
- [ ] **06-02** Temukan Hamlet, Village dan Town secara alami. Bandingkan dengan atlas, uji pintu, gerbang dan jalur. Setelah beberapa detik di chunk aktif, cek penanda tersisa dan jumlah awal 3/7/13.
- [ ] **06-03** Periksa Farmer, Librarian, profesi lain, tidur, klaim bed dan workstation, panen, bayi, trade Writ/Banner, conscript dan pengenalan desa saat Raid. Uji `phase5 status` dekat bell.
- [ ] **06-04** Temukan ketiga pos secara alami. Periksa medan di dataran, lereng, air dan perbatasan chunk. Periksa tangga, peti 1/1/2 dan kelompok 3/6/10 dengan satu Captain. Bersihkan pos, ambil loot dan reload. Pastikan penghuni awal serta isi peti tidak berganda.
- [ ] **06-05** Cari ketiga camp dengan 1/2/5 tenda dan 2/4/9 Mercenary awal. Jauhi, kembali dan reload. Rekrut dengan 1 Emerald, periksa perintah dan pemilik dengan dua pemain.
- [ ] **06-06** Datangi bersamaan, tinggalkan lokasi lalu kembali. Uji titik terhalang dan mode Peaceful atau mob spawning mati di salinan lain. Pastikan tidak ada spawn ganda, rekrut otomatis, Emerald gratis atau kerusakan bangunan lama.
- [ ] **06-07** Ulangi A/B/C pada minimal tiga seed. Susuri rute identik, misalnya 2.000 blok di kawasan dengan bioma yang sesuai. Pisahkan lokasi vanilla dari custom. Catat koordinat, jarak antarlokasi, titik pertama per kategori, jumlah dan area kosong. Jangan hitung hasil `/place`.
- [ ] **06-08** Bandingkan FPS, waktu membuka chunk baru, jumlah entitas, stutter dan Content Log dengan pengaturan identik, khususnya saat Town dan benteng besar pertama kali dimuat.
- [ ] **06-09** Bandingkan B dan C di alam terbuka, jauh dari desa, Raid dan pos. Gunakan waktu pengamatan setara setelah memenuhi syarat usia dunia. Catat promosi awal/akhir dan grup per jam. Perpanjang sesi bila kedua world belum menunjukkan patroli.
- [ ] **06-10** Ulangi Easy, Normal dan Hard. Catat ukuran rombongan sebelum bertempur, rentang target 2–5, 2–8 dan 3–10. Periksa Peaceful, akumulasi berlebihan serta campur tangan mob cap.
- [ ] **06-11** Periksa satu Captain, pengikut, arah gerak, serangan crossbow dan pemisahan kelompok patroli dari penjaga pos. Periksa bahwa Captain pos tidak menaikkan statistik promosi patroli saat dibuat.
- [ ] **06-12** Uji Raid vanilla dan serangan acak Phase 05 pada salinan terpisah. Cek penundaan saat ada patroli atau Raid, cooldown, hadiah dan kelanjutan serangan setelah area aman. Ulangi regresi rekrut, senjata dan Banner.

Format catatan per kasus `06-xx | Bedrock | A/B/C | seed | XYZ | ID | difficulty | durasi | status | hasil aktual | screenshot/log`.

