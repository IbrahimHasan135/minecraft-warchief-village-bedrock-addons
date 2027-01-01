# Phase 06 — Desa, outpost, camp permanen dan patroli Pillager

**Build QC 0.7.1** menggabungkan [perbaikan Phase 05](phase/PHASE_05_POPULATION_AND_RANDOM_ATTACKS.md), Phase 06, dan tuning playtest Phase 07. Target Bedrock 1.26.40 memakai Script API stabil 2.9.0. Validasi lokal mencakup arsip, denah dan simulasi skrip. Uji pencarian, penempatan alami, ketinggian, AI, frekuensi patroli dan performa di perangkat masih terbuka.

## Instalasi dan urutan tes

1. Cadangkan world lama. Impor hanya `dist/Warchief_Village_0-7-1.mcaddon`. [Format .mcaddon](https://learn.microsoft.com/en-us/minecraft/creator/documents/minecraftfileextensions?view=minecraft-bedrock-stable) ini membungkus satu BP dan satu RP. [Kedua manifest](https://learn.microsoft.com/en-us/minecraft/creator/documents/practices/guidelinesforbuildingcooperativeaddons?view=minecraft-bedrock-stable) mengacu satu sama lain dan memakai UUID inti lama dengan versi baru.
2. Aktifkan Warchief Village BP dan RP **0.7.1**. Nonaktifkan Worldgen dan Patrols 0.6.1 serta Scout Camp 0.6.0. Hindari pack lain yang mengganti Villager, Wolf, Iron Golem atau patrol saat QC.
3. Buat Overworld normal **baru**, Normal, mob spawning aktif, cheats untuk operator dan Content Log. Beta APIs tidak diperlukan. Uji `/locate` dan eksplorasi alami sebelum `/place`. Jika membandingkan versi, pakai seed, rute, simulation distance, difficulty dan durasi yang sama.
4. Lokasi baru hanya muncul ketika terrain dibuat. Bangunan bersifat permanen. Skrip tidak menempatkan ulang bangunan di dekat pemain dan tidak membangun kembali lokasi yang dibongkar. Melepas pack tidak membatalkan perubahan dunia. Penanda yang belum diproses bisa menjadi blok asing. Gunakan salinan uji untuk perintah yang menimpa terrain.

## Hasil riset bentuk dan gameplay

- [Desa menurut Mojang](https://www.minecraft.net/en-us/article/village) memberi acuan untuk pusat pertemuan, rumah, profesi dan perdagangan. Rumah kayu dengan dinding batu sederhana memakai beberapa ukuran, orientasi atap dan jarak dari jalan. Jalur tanah bercabang menghubungkan pintu, ladang beririgasi, bell dan sumur beratap. Setiap rumah mempunyai bed dan workstation. Pengenalan desa oleh engine tetap bergantung pada penghuni dan klaim bed.
- [Outpost menurut Mojang](https://www.minecraft.net/en-us/article/pillager-outpost) memberi acuan untuk kaki menara batu, rangka dark oak, dinding birch, dek tinggi, penjaga dan persediaan. Pos Warchief memiliki jalur masuk, tangga, Captain di dek dan peti. Ukuran lebih besar menambah pagar, lapangan tembak, tenda dan area penyimpanan. Sesuai [konsep bagian 13.2](01_GAME_CONCEPT.md), penjaga yang dikalahkan tidak diganti oleh skrip. Patroli dan spawn vanilla masih bisa melintas.
- Camp memakai tenda kain bergaris sian, bendera, api unggun berpagar dan bangku. Versi besar mempunyai pagar dan sasaran latihan. Desain tidak memasang bed, bell atau peti hadiah di camp. Mercenary awal belum dimiliki siapa pun. Perekrutan 1 Emerald serta pemeriksaan pemilik tetap memakai [sistem Phase 02](../src/phase02/).
- Denah orisinal dibuat dari koordinat blok di [settlements.py](../tools/settlements.py). Tidak ada salinan bangunan vanilla, unduhan aset peta atau dependensi paket pihak ketiga. Atlas untuk tes lokal memakai data yang sama dengan generator.

| ID setelah `warchief:` | Lebar × panjang | Penghuni awal | Isi utama | Bobot |
| --- | ---: | --- | --- | ---: |
| `hamlet` | 31 × 29 | 3 Villager | 3 rumah, 6 bed, 1 ladang | 4 |
| `village` | 39 × 35 | 7 Villager | 5 rumah, 10 bed, 2 ladang | 5 |
| `town` | 47 × 45 | 13 Villager | 9 rumah, 20 bed, 3 ladang | 3 |
| `watchpost` | 15 × 15 | 3 Pillager | Dek +5, 1 peti | 5 |
| `outpost` | 25 × 25 | 6 Pillager | Dek +8, 1 tenda, 1 peti | 5 |
| `fortified_outpost` | 33 × 33 | 10 Pillager | Dek +11, 3 tenda, 2 peti | 3 |
| `road_camp` | 15 × 15 | 2 Mercenary | 1 tenda | 4 |
| `mercenary_camp` | 23 × 23 | 4 Mercenary | 2 tenda, meja perbekalan | 4 |
| `mercenary_stronghold` | 31 × 31 | 9 Mercenary | 5 tenda, pagar, lapangan tembak | 3 |

Jumlah Pillager sudah termasuk satu Captain per pos. Jumlah di tabel adalah jumlah titik awal yang direncanakan. AI dapat membuat penghuni berpindah atau terbunuh. Hamlet masih di bawah minimum lima Villager untuk serangan Phase 05.

## Generator dan penempatan

[Referensi Jigsaw Microsoft](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/worldgenreference/examples/jigsawjigsawstructures?view=minecraft-bedrock-stable) menyebut sistem desa lama tidak dapat diubah lewat JSON. Belum ditemukan pengaturan stabil jarak outpost bawaan. Sementara itu, [catatan rilis 1.21.120](https://www.minecraft.net/en-us/article/minecraft--bedrock-edition-1-21-120) menyatakan Jigsaw buatan add-on sudah keluar dari eksperimen. Kedua jenis bangunan vanilla tetap aktif.

[Generator](../tools/package_phase06.py) mengikuti [contoh Jigsaw Microsoft](https://learn.microsoft.com/en-us/minecraft/creator/documents/structures/jigsawtutorial?view=minecraft-bedrock-stable). Setiap ID mempunyai satu [template pool](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/worldgenreference/examples/jigsawtemplatepools?view=minecraft-bedrock-stable) dengan proyeksi `rigid` agar pintu, bed dan penanda tetap sejajar. Tiap ukuran desa memilih salah satu dari dua denah berbobot sama. Total ada sembilan ID dan dua belas template.

### Analisis temuan QC 0.6.1

- Berhasil menjalankan [`/place`](https://learn.microsoft.com/en-us/minecraft/creator/commands/commands/place?view=minecraft-bedrock-stable) membuktikan bahwa ID, pool dan template dapat dipanggil manual. [`/locate`](https://learn.microsoft.com/en-us/minecraft/creator/commands/commands/locate?view=minecraft-bedrock-stable) juga membutuhkan lokasi yang diakui generator. Pesan `No valid structure found within a reasonable distance` saja belum mengisolasi penyebabnya. Status aktif pack, jenis world, versi, seed, filter dan hasil kunjungan langsung perlu dicatat.
- Sebelumnya filter memakai `any_of` bersarang dan lima tag bioma. [Dokumentasi Jigsaw](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/worldgenreference/examples/jigsawjigsawstructures?view=minecraft-bedrock-stable) menunjukkan tes `has_biome_tag` langsung. Versi ini memakai tes langsung `overworld`, `!= ocean` dan `!= river`. Tag diperiksa pada [bioma Mojang](https://github.com/Mojang/bedrock-samples/tree/v1.26.40.05/behavior_pack/biomes). Uji juga forest, meadow dan cherry grove yang sebelumnya tidak masuk daftar. Filter titik pusat masih memungkinkan tepi bangunan mengenai air.
- Satu [structure set](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/worldgenreference/examples/jigsawstructuresets?view=minecraft-bedrock-stable) memilih satu dari sembilan ID pada tiap kandidat. Nilai `spacing` turun dari 12 ke 5, `separation` dari 8 ke 3, `salt` tetap 73924753. Sisi sel nominal 80 blok. Secara geometri ada 144/25 = 5,76 kali lebih banyak sel per luas yang sama. Keberhasilan aktual bergantung pada engine dan biome. Dari total bobot 36, desa mendapat 12, pos 13 dan camp 11. Jarak dua chunk (32 blok) berisiko menumpuk Town selebar 47 blok. Periksa pula persinggungan dengan struktur vanilla.
- Versi lama menyimpan tanah di Y=0 dan lantai di Y=1, memakai offset alami −1 dan contoh manual yang turun dua blok. Tidak ditemukan perhitungan tinggi yang membaca puncak pagar. Sekarang [titik acuan Jigsaw](https://wiki.bedrock.dev/world-generation/jigsaw-structures) bernama `warchief:floor` tepat di tengah lantai pada Y lokal 0. Sambungan berakhir pada `minecraft:empty` dan diganti cobblestone. `start_height` konstan 0, proyeksi `world_surface` dan `beard_thin` untuk fondasi. Lereng, tajuk pohon, pantai dan permukaan yang tidak rata masih perlu diperiksa.

[Penulis NBT](../tools/structure_nbt.py) membuat [mcstructure v1 little-endian](https://wiki.bedrock.dev/nbt/mcstructure) dengan dua lapisan indeks. Nilai -1 mempertahankan blok di luar denah, sedangkan udara eksplisit membuka ruang dalam. Data bed, bell dan peti disimpan di `block_position_data`. Peti merujuk [loot table lokal](../behavior_pack/loot_tables/chests/ih_warchief/stores.json) melalui [LootTable](https://wiki.bedrock.dev/loot/randomized-structure-loot). Isinya bisa berupa panah, roti, iron nugget dan crossbow. Periksa bahwa loot hanya diambil sekali.

## Penghuni dan pencegahan duplikasi

[Script Worldgen](../src/phase06/main.ts) mendaftarkan [custom component](https://learn.microsoft.com/en-us/minecraft/creator/documents/scripting/custom-components?view=minecraft-bedrock-stable) pada `warchief:foundation`. [Catatan Bedrock 1.21.20](https://www.minecraft.net/en-us/article/minecraft-1-21-20-bedrock-changelog) mengonfirmasi blok hasil worldgen menerima `minecraft:tick`. [Catatan 1.26.40](https://learn.microsoft.com/en-us/minecraft/creator/documents/update1.26.40?view=minecraft-bedrock-stable) juga menjelaskan perbaikan tick ganda pada struktur. Template tidak menyimpan entitas hidup atau timer.

1. Tiap titik di chunk aktif mendapat tick setiap 35–85 tick selama penanda masih ada. Titik yang ditempati pemain atau entitas menunggu. Di luar Overworld, ketika mob spawning mati, ketika dua blok di atas terhalang atau untuk penjaga dalam Peaceful, penanda menjadi batu tanpa spawn. Mengubah difficulty sesudah itu tidak mengisi ulang lokasi.
2. Penanda berubah menjadi cobblestone **sebelum** memanggil [spawnEntity dengan initialPersistence dan spawnEvent](https://learn.microsoft.com/en-us/minecraft/creator/scriptapi/minecraft/server/spawnentityoptions?view=minecraft-bedrock-stable). Setiap marker hanya memicu satu penghuni. Jika pemanggilan gagal, cek log `[Warchief 06]`. Penanda tidak diaktifkan kembali setelah kegagalan. Penghuni dapat bergerak bebas, direkrut atau mati. Struktur tetap ada.
3. Villager mencoba `minecraft:villager_v2`, lalu alias `minecraft:villager` jika engine menolak ID internal. Uji ini penting karena [definisi Mojang](https://github.com/Mojang/bedrock-samples/blob/v1.26.40.05/behavior_pack/entities/villager_v2.json) menandai versi kedua sebagai tidak summonable. Ada satu Farmer dan satu Librarian per desa. Penduduk lain mulai tanpa profesi. Event penampilan bioma hanya dipanggil setelah komponen profesi ada dan skin belum terpasang. Event inti memeriksa varian sebelum undian umur. Verifikasi klaim dan trade di dalam game.
4. Captain pos memakai `minecraft:spawn_as_illager_captain`, sedangkan Captain patroli memakai `minecraft:promote_to_patrol_captain`. [Event Pillager Mojang](https://github.com/Mojang/bedrock-samples/blob/v1.26.40.05/behavior_pack/entities/pillager.json) memberi keduanya perilaku serangan jarak jauh. Camp memakai `minecraft:wolf` dengan `minecraft:spawn_wild_adult` sesuai entitas pengganti [Phase 02](../behavior_pack/entities/wolf.json).
5. Tidak ada pemindaian lokasi per tick oleh skrip. Status operator menghitung penanda dalam kotak ±32 blok mendatar dan ±12 vertikal, label peran awal dalam radius 48 blok, seluruh Pillager dan Captain lokal serta promosi Captain patroli yang teramati di Overworld sejak reload. Label awal tidak ikut berubah saat profesi berubah. Promosi merupakan petunjuk sesi dan bisa melewatkan kejadian. Untuk QC, tetap catat rombongan yang dilihat langsung.

## Patroli yang lebih sering

[Data asli Mojang 1.26.40.05](https://github.com/Mojang/bedrock-samples/blob/v1.26.40.05/behavior_pack/spawn_rules/pillager_patrol.json) dan [contoh Microsoft](https://learn.microsoft.com/en-us/minecraft/creator/reference/source/vanillabehaviorpack_snippets/spawn_rules/pillager_patrol?view=minecraft-bedrock-stable) menyediakan ID `minecraft:pillager_patrol`. [Aturan patroli di BP](../behavior_pack/spawn_rules/pillager_patrol.json) memakai ID ini dan tetap bergantung pada `minecraft:pillager_patrols_event`. Satu aturan per difficulty menghindari perebutan peluang antara kondisi yang identik. Tidak ada timer spawn tambahan.

| Pengaturan | Sampel 1.26.40.05 | Phase 06 |
| --- | --- | --- |
| `delay_filter.min/max` | 600–660 | 240–360 |
| `spawn_chance` | 20% | 25% |
| `world_age_filter.min` | 6000 | 6000 |
| Jarak dari pemain | 24–48 blok | 24–48 blok |
| Cahaya | 0–7 | 0–7 |
| Easy | 2–5, maksimum Easy | 2–3, khusus Easy |
| Normal | 2–5 | 2–4 |
| Hard | 2–5, minimum Hard | 3–5, khusus Hard |

[Dokumentasi delay_filter](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/entityreference/examples/definitions/nestedtables/delay_filter?view=minecraft-bedrock-stable) tidak menyebut satuan min/max secara eksplisit. Gunakan angka mentah di atas. Jangan menganggap patroli muncul setiap 240–360 tick. Rasio titik tengah interval 630/300 = 2,1 hanya memberi perkiraan peluang percobaan relatif jika kondisi lain identik. [Filter umur, permukaan, jarak, kondisi desa dan bioma](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/spawnrulesreference/examples/spawnrulescomponents/spawn_rules_document?view=minecraft-bedrock-stable), kegagalan undian, lokasi aman dan batas populasi dapat mengubah jumlah yang terlihat. Catat durasi, jumlah grup per jam dan ukuran saat pertama terlihat. Patroli berjalan tanpa bell. Bandingkan dengan world vanilla dalam kondisi setara setelah world cukup umur.

`herd` meminta satu promosi Captain dan event `minecraft:spawn_as_patrol_follower` untuk sisa anggota. Rentang pada tabel adalah target kelompok saat dibuat. Peaceful tidak memiliki cabang. Konflik dengan pack lain yang mengganti ID ini mungkin terjadi. Patroli mengikuti aturan hidup dan despawn engine. Controller Phase 05 menunda serangan saat ada patroli dalam 96 blok dari bell. Penjaga pos bertanda di luar 32 blok dikecualikan.

## Audit lokal

Dari root proyek dengan Node.js 24 dan Python 3.10+ setelah `npm install` jalankan perintah berikut.

```sh
npm test
npm run validate
npm run package
```

- 34 tes JavaScript dan 13 tes Python lulus. Cakupan meliputi status, jadwal, batas Soldier, komposisi gelombang, multiplayer, reload, penanda, duplikasi, dua perintah QC di satu entry, Writ, rekrutmen, pedang, bow, Banner, template, jalur, kasur, workstation, peti dan paket. Simulasi dua blok ruang bebas mengasumsikan pintu dapat dibuka.
- Validasi 50 JSON termasuk 26 variasi trade lulus. Hasil build ulang identik. ZIP dan CRC kedua pack lulus. BP berisi 80 file, RP 16. Dibandingkan dengan inti dalam bundel 0.6.1, 38 file BP dan 14 file RP identik, termasuk definisi entitas, skrip Phase 02–03.5, item dan trade.
- Pemeriksaan tambahan pada arsip dengan `prismarine-nbt` membaca 12 template, 166 block entity dan 80 titik penghuni. Semua titik Jigsaw ada tepat di tengah pada Y=0. Sebanyak 60 ID vanilla dengan 84 kombinasi status cocok dengan [registri Mojang](https://github.com/Mojang/bedrock-samples/blob/v1.26.40.05/metadata/vanilladata_modules/mojang-blocks.json). Blok marker diverifikasi lewat definisi lokal. Pratinjau denah diperiksa di browser, termasuk versi tanpa atap.
- [Microsoft Creator Tools](https://learn.microsoft.com/en-us/minecraft/creator/documents/mctoolsoverview) 0.23.1 offline, suite `main` menghasilkan **0 error, 12 peringatan**. Peringatan mencakup override, format data entitas, geometri, suara, tekstur dan versi spawn rule 1.11.0 yang juga dipakai sampel Mojang.
- Suite `addon` untuk [kompatibilitas antar-add-on](https://learn.microsoft.com/en-us/minecraft/creator/documents/practices/guidelinesforbuildingcooperativeaddons?view=minecraft-bedrock-stable) **gagal dengan 58 error dan 10 peringatan**. Ada 43 error aturan folder, 12 aturan namespace dan 3 override entitas vanilla. Override dibutuhkan untuk unit pengganti dan ekonomi saat ini. Format folder Jigsaw mengikuti tutorial publik. Bundle ini ditujukan untuk QC tersendiri.
- Uji tambahan dengan AJV terhadap skema komunitas bawaan Creator Tools meloloskan set dan sembilan pool. Sembilan definisi Jigsaw memunculkan permintaan `start_height.min` yang sama dengan sampel Microsoft `basic_dungeon`. Skema menguji `processor_type` pada kedua cabang padahal tinggi memakai `type`. Format konstan mengikuti contoh resmi `type=constant` dan `value.absolute`. Periksa Content Log di Bedrock sebelum menyatakan generator lulus.
- Server dan klien Bedrock belum dijalankan dalam audit ini. Hasil `/locate` di HP, kemunculan alami, ketinggian, angka patroli dan perilaku AI masih perlu diuji.

## Perintah dan QC Phase 06

Jalankan ini di Overworld baru dengan akun operator. Argumen `true` pada [locate](https://learn.microsoft.com/en-us/minecraft/creator/commands/commands/locate?view=minecraft-bedrock-stable) membatasi pencarian ke chunk baru. Coba lagi tanpa `true` untuk menyertakan chunk yang sudah dibuat. Kunjungi hasilnya. Bila pencarian gagal, susuri daratan yang belum pernah dimuat dan periksa status sebelum mencoba penempatan manual.

```mcfunction
/locate structure warchief:village true
/locate structure warchief:outpost true
/locate structure warchief:mercenary_camp true
/scriptevent warchief:phase6 status
```

Status juga menampilkan koordinat spawn terakhir dari penanda desa, pos dan camp selama sesi di Overworld. Angka ini mencakup lokasi yang dimuat pemain lain dan hasil `/place`. Angka direset saat skrip dimuat ulang. Koordinat menunjukkan titik awal penghuni, bukan lokasi terkini atau pusat bangunan.

Untuk tes bentuk terpisah, berdiri di atas blok penuh pada tanah datar yang kosong. [Place](https://learn.microsoft.com/en-us/minecraft/creator/commands/commands/place?view=minecraft-bedrock-stable) dapat menimpa blok. `~-1` mengarah ke blok di bawah kaki dan `true` mengabaikan tinggi awal worldgen. Gunakan lokasi terpisah, ganti ID sesuai tabel dan cek kedua varian desa. Hindari perintah lama `~-2`.

```mcfunction
/place structure warchief:fortified_outpost ~ ~-1 ~ true
/place structure warchief:mercenary_stronghold ~ ~-1 ~ true
/place structure warchief:town ~ ~-1 ~ true
```

- [ ] **06-01** Pastikan dua pack 0.7.1 aktif. Periksa Content Log, blok asing, event, format Jigsaw dan spawn rule. Jalankan kedua perintah status.
- [ ] **06-02** Sebelum `/place`, catat hasil ketiga `/locate`, lalu kunjungi koordinat. Cari Hamlet, Village dan Town. Bandingkan rumah, sumur, jalan dan kebun. Setelah beberapa detik di chunk aktif, cek penanda tersisa dan penghuni awal 3/7/13.
- [ ] **06-03** Periksa Farmer, Librarian, profesi lain, tidur, klaim bed dan workstation, panen, bayi, trade Writ/Banner, conscript dan pengenalan desa saat Raid. Uji `phase5 status` dekat bell.
- [ ] **06-04** Temukan ketiga pos secara alami. Periksa medan di dataran, lereng, air dan perbatasan chunk. Periksa tangga, peti 1/1/2 dan kelompok 3/6/10 dengan satu Captain. Bersihkan pos, ambil loot dan reload. Pastikan penghuni awal serta isi peti tidak berganda.
- [ ] **06-05** Cari ketiga camp dengan 1/2/5 tenda dan 2/4/9 Mercenary awal. Jauhi, kembali dan reload. Rekrut dengan 1 Emerald, periksa perintah dan pemilik dengan dua pemain.
- [ ] **06-06** Datangi bersamaan, tinggalkan lokasi lalu kembali. Uji titik terhalang dan mode Peaceful atau mob spawning mati di salinan lain. Pastikan tidak ada spawn ganda, rekrut otomatis, Emerald gratis atau kerusakan bangunan lama.
- [ ] **06-07** Ulangi di beberapa seed baru. Susuri rute identik, misalnya 2.000 blok di kawasan dengan bioma yang sesuai. Pisahkan lokasi vanilla dari custom. Catat koordinat, jarak antarlokasi, titik pertama per kategori, jumlah dan area kosong. Jangan hitung hasil `/place`.
- [ ] **06-08** Bandingkan FPS, waktu membuka chunk baru, jumlah entitas, stutter dan Content Log dengan pengaturan identik, khususnya saat Town dan benteng besar pertama kali dimuat.
- [ ] **06-09** Bandingkan dengan vanilla di alam terbuka, jauh dari desa, Raid dan pos. Gunakan waktu pengamatan setara setelah memenuhi syarat usia dunia. Catat promosi awal/akhir dan grup per jam. Perpanjang sesi bila belum melihat patroli.
- [ ] **06-10** Ulangi Easy, Normal dan Hard. Catat ukuran rombongan sebelum bertempur, rentang target 2–3, 2–4 dan 3–5. Periksa Peaceful, akumulasi berlebihan serta campur tangan mob cap.
- [ ] **06-11** Periksa satu Captain, pengikut, arah gerak, serangan crossbow dan pemisahan kelompok patroli dari penjaga pos. Periksa bahwa Captain pos tidak menaikkan statistik promosi patroli saat dibuat.
- [ ] **06-12** Uji Raid vanilla dan serangan acak Phase 05 pada salinan terpisah. Cek penundaan saat ada patroli atau Raid, cooldown, hadiah dan kelanjutan serangan setelah area aman. Ulangi regresi rekrut, senjata dan Banner.
- [ ] **06-13** Di area uji kosong, periksa lantai pos dan camp berpagar. Titik tengah serta gerbang harus rata dengan tanah. Catat perbandingan Y lantai dengan Y tanah sebelum penempatan dan cari blok Jigsaw yang tertinggal.

Format catatan per kasus `06-xx | Bedrock | 0.7.1 | alami atau manual | seed | XYZ | ID | difficulty | durasi | status | hasil aktual | screenshot/log`.

