# Analisis Phase 6

## Masalah yang sedang diuji

Ada dua gejala yang terlihat seperti satu masalah, tetapi jalurnya berbeda.

1. Village, outpost dan camp milik add-on tidak ditemukan oleh `/locate`.
2. Villager Soldier yang memakai entity `minecraft:iron_golem` tidak muncul setelah struktur village ditempatkan dengan `/place`.

Kesimpulan awal dari source code 0.6.2 adalah sebagai berikut.

- Phase 6 sekarang memiliki satu marker `soldier` permanen pada setiap template village.
- Iron Golem tambahan dibuat oleh loop Phase 5, bukan oleh worldgen Phase 6.
- `/place structure` dan worldgen alami menggunakan jalur engine yang berbeda.
- Berhasil memakai `/place` membuktikan template dapat dibaca. Itu belum membuktikan struktur sudah terdaftar di `structure_set` atau akan dipilih ketika chunk baru dibuat.
- Pesan `No valid structure found with a reasonable distance` belum cukup untuk menyatakan template `.mcstructure` rusak. Pesan itu bisa muncul ketika struktur belum terdaftar, worldgen Jigsaw belum aktif, filter biome menolak kandidat, atau pencarian hanya melihat chunk yang tidak memenuhi mode pencarian.

## 1. Jalur Iron Golem yang aktif sekarang

### Phase 6 tidak membuat Iron Golem

File `src/phase06/main.ts` hanya memiliki role berikut.

| Role marker | Entity | Spawn event |
| --- | --- | --- |
| `resident` | `minecraft:villager_v2` | `minecraft:become_unskilled` |
| `farmer` | `minecraft:villager_v2` | `minecraft:become_farmer` |
| `librarian` | `minecraft:villager_v2` | `minecraft:become_librarian` |
| `soldier` | `minecraft:iron_golem` | `minecraft:from_village` |
| `guard` | `minecraft:pillager` | `minecraft:entity_spawned` |
| `captain` | `minecraft:pillager` | `minecraft:spawn_as_illager_captain` |
| `mercenary` | `minecraft:wolf` | `minecraft:spawn_wild_adult` |

Template village sekarang memiliki satu marker `soldier`, sehingga `/place structure warchief:village` maupun Feature Rule natural generation dapat langsung membuat satu Villager Soldier permanen. Reinforcement Phase 5 tetap merupakan sistem tambahan yang terpisah.

### Jalur Iron Golem ada di Phase 5

`src/phase05/village.ts` memanggil:

```ts
dimension.spawnEntity("minecraft:iron_golem", at, {
  spawnEvent: "minecraft:from_village",
  initialPersistence: true
});
```

`minecraft:from_village` adalah event yang menambahkan component group `minecraft:village_created` pada entity override Iron Golem. Event tersebut memberi role defender dan `minecraft:dweller`. Event itu sendiri bukan perintah yang memulai proses spawn. Proses spawn sudah dilakukan oleh `dimension.spawnEntity`.

Dokumentasi Script API menjelaskan bahwa `spawnEntity` membuat entity dan dapat melempar error jika lokasi berada di chunk yang belum termuat, di luar batas dunia atau tidak valid. `spawnEvent` dikirim setelah entity dibuat. Lihat [SpawnEntityOptions](https://learn.microsoft.com/en-us/minecraft/creator/scriptapi/minecraft/server/spawnentityoptions?view=minecraft-bedrock-stable) dan [Dimension.spawnEntity](https://learn.microsoft.com/en-us/minecraft/creator/scriptapi/minecraft/server/dimension?view=minecraft-bedrock-stable).

### Syarat Phase 5 sebelum Golem tambahan dibuat

Loop otomatis hanya berjalan untuk player dengan mode Survival atau Adventure. Ia juga berhenti jika tidak ada Villager di sekitar player.

Desa harus memenuhi seluruh syarat berikut.

| Syarat | Nilai aktif |
| --- | ---: |
| Bell terdekat | maksimal 64 blok mendatar, vertikal ±16 |
| Villager | minimal 5 dalam radius 64 blok |
| Villager dewasa | minimal 2 |
| Bed | minimal 1 terdeteksi di area desa |
| Difficulty | bukan Peaceful |
| `doMobSpawning` | aktif |
| Jarak player untuk penjaga | maksimal 40 blok dari bell |
| Kondisi bahaya | tidak ada Omen, Raid atau musuh yang memblokir |

Ukuran struktur penting.

- `hamlet` berisi 3 Villager. Struktur ini memang tidak memenuhi syarat minimum Phase 5.
- `village` berisi 7 Villager. Struktur ini secara jumlah dapat memenuhi syarat, jika semua marker sudah berubah menjadi entity dan dua Villager sudah dianggap dewasa.
- `town` berisi 13 Villager. Struktur ini juga memenuhi syarat secara jumlah.

### Ada filter lokasi tambahan yang dapat menggagalkan spawn

Fungsi `surface()` di `src/phase05/village.ts` hanya menerima blok tanah berikut.

```text
grass_block
dirt
coarse_dirt
podzol
stone
gravel
sand
red_sand
snow
```

Ia menolak `grass_path`, `cobblestone`, `stone_bricks` dan material jalan lain. Padahal denah Phase 6 banyak memakai `grass_path`, `gravel` dan `cobblestone` sebagai jalan atau plaza. Ia juga menolak lokasi yang tidak memiliki dua blok udara di atasnya, lokasi yang tidak termuat, lokasi yang terlalu miring dan lokasi yang ditempati entity lain.

Akibatnya, status desa bisa menunjukkan syarat populasi sudah benar, tetapi tidak ada lokasi yang diterima oleh `surface()`. Pada kondisi ini tidak ada Iron Golem yang muncul.

### Apa yang dimaksud vanilla pada implementasi ini

Entity yang dipakai tetap `minecraft:iron_golem`, sehingga event dan perilaku dasar berasal dari definisi Iron Golem. Namun file `behavior_pack/entities/iron_golem.json` adalah override add-on yang menampilkan dan memperlakukan entity tersebut sebagai Villager Soldier.

Dengan kata lain, `minecraft:from_village` dan `minecraft:village_created` memakai komponen vanilla. Pembuatan unit tambahannya tetap dilakukan oleh skrip Phase 5. Ini berbeda dari membiarkan engine vanilla menemukan village dan menjalankan seluruh algoritma native Iron Golem secara otomatis.

## 2. Cara membedakan titik gagal Iron Golem

Gunakan `warchief:village` atau `warchief:town`. Jangan memakai `hamlet` untuk tes ini.

### Langkah A

Tempatkan struktur di area datar yang kosong.

```mcfunction
/place structure warchief:village ~ ~-1 ~ true
```

Tunggu 10 sampai 20 detik, lalu cek.

```mcfunction
/scriptevent warchief:phase6 status
```

Interpretasi baris status.

| Hasil | Arti |
| --- | --- |
| `Penanda tersisa` tetap banyak | Custom block tick atau registrasi custom component tidak berjalan, atau struktur tidak benar-benar memuat marker `warchief:foundation` |
| `Penanda tersisa=0`, Villager tidak terlihat | Spawn marker berjalan tetapi spawn Villager gagal. Periksa Content Log `[Warchief 06]` |
| Villager muncul, tetapi `/locate` tetap gagal | Jalur manual bekerja. Masalah berada di worldgen registration, structure set, experiment atau chunk generation |
| Villager muncul, tetapi Iron Golem tidak | Lanjutkan pemeriksaan Phase 5 di bawah |

### Langkah B

Berdiri dalam 40 blok dari bell, gunakan mode Survival atau Adventure, lalu cek.

```mcfunction
/scriptevent warchief:phase5 status
```

Status yang dibutuhkan kira-kira seperti ini.

```text
Villager=7 ... dewasa minimal 2
Desa siap=true
spawn aktif=true
Omen/musuh=false
Penjaga=menunggu cek lokasi
```

Jika status menunjukkan `dekati bell`, `perlu Survival/Adventure`, `menunggu aman` atau `target tercapai`, loop tidak akan membuat Golem pada pemeriksaan tersebut.

Jika status tetap `menunggu cek lokasi` selama beberapa pemeriksaan dan tidak ada Golem, dugaan paling kuat adalah semua kandidat ditolak oleh `surface()`, jarak, entity yang sudah ada, chunk atau dua blok udara.

### Langkah C

Tes langsung berikut memisahkan masalah entity override dari masalah Phase 5.

```mcfunction
/summon minecraft:iron_golem ~ ~ ~
```

Jika `/summon` gagal, entity override atau pack aktif bermasalah. Jika `/summon` berhasil, definisi entity dapat dimuat dan masalah berada pada kondisi Phase 5, lokasi spawn atau pemanggilan event.

`minecraft:from_village` bukan spawn rule. Ia baru relevan setelah entity berhasil dibuat. Event entity Bedrock bekerja dengan menambahkan component group pada entity yang sudah dibuat. Lihat [Entity Events Microsoft](https://learn.microsoft.com/en-us/minecraft/creator/documents/entityevents?view=minecraft-bedrock-stable) dan [definisi Iron Golem Mojang](https://github.com/Mojang/bedrock-samples/blob/v1.26.40.05/behavior_pack/entities/iron_golem.json).

## 3. Mengapa `/locate` masih tidak menemukan struktur

### Penyebab paling kuat

#### A. Data-Driven Jigsaw Structures belum diaktifkan

Tutorial Jigsaw resmi Microsoft masih meminta world dibuat dengan experiment **Data-Driven Jigsaw Structures** aktif dan menyebut `/locate` sebagai cara menemukan struktur yang sudah dihasilkan. Tutorial tersebut juga menjelaskan bahwa `/place` dapat menempatkan struktur secara manual.

Ini menjelaskan gejala yang sangat penting.

- `/place` dapat membaca template dan menempatkan bangunan.
- Worldgen alami dan `/locate` tidak menemukan kandidat.

Pada release notes Bedrock 1.21.120, Mojang menyatakan Data Driven Jigsaw Structures dirilis di luar konteks experimental. Namun dokumentasi tutorial Microsoft yang lebih baru masih meminta toggle tersebut, dan dokumentasi referensi Jigsaw masih memiliki catatan eksperimental pada bagian tertentu. Karena perilaku engine dan dokumentasinya tidak sepenuhnya konsisten, experiment harus diaktifkan saat diagnosis pada Bedrock 1.26.40.

Referensi resmi yang perlu dibandingkan adalah [tutorial Jigsaw Microsoft](https://learn.microsoft.com/en-us/minecraft/creator/documents/structures/jigsawtutorial?view=minecraft-bedrock-stable), [referensi Jigsaw Structure](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/worldgenreference/examples/jigsawjigsawstructurejson?view=minecraft-bedrock-stable) dan [release notes 1.21.120](https://www.minecraft.net/en-us/article/minecraft--bedrock-edition-1-21-120).

#### B. Pack aktif ketika world dibuat belum benar

Worldgen dibaca ketika world membuat chunk baru. Pastikan hal berikut dilakukan sebelum membuat world.

- BP dan RP `0.6.2` aktif dari file `.mcaddon` yang sama.
- Tidak ada BP Worldgen atau Patrols versi lama yang ikut aktif.
- Experiment Data-Driven Jigsaw Structures aktif untuk diagnosis.
- Content Log aktif.
- World menggunakan Overworld normal.
- Perintah dijalankan sebagai operator.

Mengaktifkan pack setelah sebagian besar area sudah dibuat tidak mengisi ulang chunk lama. World baru yang dibuat sebelum pack aktif juga tidak membuktikan konfigurasi pack yang sekarang.

#### C. `true` pada `/locate` membatasi pencarian ke chunk baru

Sintaks resmi `/locate` adalah sebagai berikut.

```mcfunction
/locate structure <structure> [useNewChunksOnly]
```

Argumen boolean terakhir membatasi pencarian ke chunk baru. Untuk diagnosis jalankan kedua bentuk berikut.

```mcfunction
/locate structure warchief:village
/locate structure warchief:village true
```

Jangan menggunakan `true` sebagai satu-satunya tes. Lihat [dokumentasi Locate Microsoft](https://learn.microsoft.com/en-us/minecraft/creator/commands/commands/locate?view=minecraft-bedrock-stable).

#### D. `/locate` mencari ID Jigsaw, bukan nama pool atau nama file `.mcstructure`

ID yang didaftarkan oleh generator adalah sembilan identifier berikut.

```text
warchief:hamlet
warchief:village
warchief:town
warchief:watchpost
warchief:outpost
warchief:fortified_outpost
warchief:road_camp
warchief:mercenary_camp
warchief:mercenary_stronghold
```

Identifier tersebut berasal dari `worldgen/structures/*.json`. Dokumentasi Microsoft menyebut identifier Jigsaw sebagai ID yang direferensikan oleh Structure Set dan yang digunakan oleh `/locate`.

#### E. Struktur terdaftar, tetapi kandidat gagal pada biome atau placement

Struktur memakai satu `structure_set` dengan `spacing=5` dan `separation=3`. Ini membuat kandidat lebih rapat, tetapi tidak memaksa engine menerima setiap kandidat. Jigsaw tetap memeriksa biome filter dan kelayakan placement.

Filter aktif adalah sebagai berikut.

```json
[
  {"test":"has_biome_tag","operator":"==","value":"overworld"},
  {"test":"has_biome_tag","operator":"!=","value":"ocean"},
  {"test":"has_biome_tag","operator":"!=","value":"river"}
]
```

Filter ini sengaja lebih luas daripada daftar biome lama. Namun ia masih belum menjamin seluruh area berbentuk daratan datar. Kandidat di tepi pantai, sungai, lereng atau area yang berpotongan dengan struktur lain dapat gagal.

#### F. `worldgen/structures` berhasil dibaca offline, tetapi belum terbukti diterima engine

Creator Tools offline memeriksa JSON, ZIP, template pool dan structure set. Ia tidak menjalankan generator Bedrock. Pemeriksaan lokal juga tidak dapat membuktikan bahwa tablet atau HP mendaftarkan `warchief:village` sebagai StructureFeature.

Jika `/place` berhasil tetapi `/locate` dan worldgen alami sama-sama gagal, perbedaan tersebut mengarah ke registrasi worldgen atau experiment. Jika Content Log menampilkan error Jigsaw, identifier, pool atau biome, error runtime itulah bukti utama.

## 4. Urutan diagnosis yang disarankan

Gunakan satu world baru untuk setiap percobaan dan catat hasilnya.

### Percobaan 1, registrasi command

Aktifkan experiment dan kedua pack, lalu buat world baru.

```mcfunction
/locate structure warchief:village
/locate structure warchief:outpost
/locate structure warchief:mercenary_camp
```

Jika autocomplete tidak menawarkan `warchief:village`, masalah terjadi sebelum pencarian jarak. Fokus pada pack BP, manifest, experiment dan Content Log.

### Percobaan 2, generator alami

Jangan memakai `/place` dulu. Susuri Overworld yang belum pernah dimuat. Catat koordinat, biome, jarak dan waktu. Gunakan minimal satu seed yang sama dengan world pembanding.

Jika `/locate` berhasil tetapi bangunan tidak terlihat saat tiba, bedakan dua hal berikut.

- `/locate` memberi koordinat percobaan atau titik struktur.
- Struktur dapat gagal saat post-processing atau berpotongan dengan medan.

### Percobaan 3, marker population

```mcfunction
/place structure warchief:village ~ ~-1 ~ true
/scriptevent warchief:phase6 status
```

Tunggu sampai penanda menjadi Villager. Simpan Content Log. Ini menguji block tick dan custom component, bukan worldgen alami.

Dokumentasi `minecraft:tick` menyatakan bahwa block tick mengirim `onTick` ke custom component yang terpasang pada block. Dokumentasi custom component juga menyebut callback `onTick` dipanggil ketika block tick. Lihat [minecraft:tick](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/blockreference/examples/blockcomponents/minecraftblock_tick?view=minecraft-bedrock-stable) dan [BlockCustomComponent](https://learn.microsoft.com/en-us/minecraft/creator/scriptapi/minecraft/server/blockcustomcomponent?view=minecraft-bedrock-stable).

### Percobaan 4, Soldier Phase 5

Gunakan `warchief:village`, bukan `hamlet`.

```mcfunction
/scriptevent warchief:phase5 status
/scriptevent warchief:phase5 attack
```

Untuk tes auto guard, player harus Survival atau Adventure dan berada dalam 40 blok dari bell. Jangan memakai `/scriptevent attack` sebagai bukti auto guard karena perintah attack menguji jalur serangan, bukan jalur penjaga otomatis.

## 5. Ranking penyebab berdasarkan source saat ini

### Iron Golem tidak muncul

1. **Ekspektasi salah terhadap Phase 6.** Phase 6 tidak memiliki fungsi spawn Golem. Ia hanya membuat Villager, Pillager dan Wolf dari marker.
2. **Struktur yang diuji adalah `hamlet`.** Tiga Villager tidak memenuhi minimum Phase 5 yang membutuhkan lima Villager dan dua dewasa.
3. **Player berada di Creative atau terlalu jauh dari bell.** Loop otomatis hanya dipanggil untuk Survival/Adventure dan guard membutuhkan jarak maksimal 40 blok.
4. **Marker belum selesai diproses.** Jumlah Villager yang terlihat harus diverifikasi lewat `phase6 status` dan `phase5 status`.
5. **Ada Omen, Raid atau mob penghalang.** Phase 5 menunda penjaga ketika bahaya terdeteksi.
6. **Semua kandidat lokasi ditolak.** `surface()` hanya menerima daftar blok tanah yang sempit dan menolak banyak blok jalan yang memang dipakai oleh struktur Phase 6.
7. **Entity override gagal dimuat atau spawn error.** `/summon minecraft:iron_golem` dan Content Log membedakan kasus ini.

### `/locate` tidak menemukan struktur

1. **Data-Driven Jigsaw Structures belum diaktifkan.** Ini penyebab pertama yang harus dicoba karena tutorial Microsoft masih mensyaratkannya.
2. **BP tidak aktif saat world dibuat, atau hanya RP yang aktif.** Worldgen berada di BP.
3. **Pack lama dan baru bercampur.** Struktur set lama, manifest lama atau beberapa versi BP dapat membuat hasil sulit dibaca.
4. **Pencarian menggunakan mode chunk baru pada area yang sudah dibuat.** Tes tanpa argumen `true` dan buat world baru dengan pack sudah aktif.
5. **ID yang dicari salah.** `/locate` memakai `warchief:village`, bukan `ih_warchief/village.mcstructure` atau nama template pool.
6. **Filter biome atau placement menolak kandidat.** Ini harus dibuktikan melalui Content Log dan percobaan beberapa biome.
7. **Runtime Jigsaw menolak detail template.** Validasi offline tidak menggantikan Content Log Bedrock.

## 6. Kesimpulan teknis

Jawaban untuk pertanyaan Iron Golem sekarang adalah **village memiliki satu Soldier permanen melalui marker Phase 6**. Phase 5 masih dapat menambah penjaga berdasarkan census dan kondisi desa. Iron Golem juga sudah diturunkan ke 24 HP dan damage 2 agar tidak terlalu kuat.

Jawaban untuk `/locate` adalah **belum ada bukti bahwa masalahnya berasal dari koordinat atau jarak saja**. Karena `/place` dapat membaca struktur, pemeriksaan berikutnya harus fokus pada experiment Data-Driven Jigsaw Structures, aktivasi BP ketika world dibuat, autocomplete identifier dan Content Log runtime. Setelah itu baru filter biome, placement dan metadata Jigsaw dapat dinilai.

Perubahan kode yang paling masuk akal setelah hasil percobaan dicatat adalah sebagai berikut.

- Tambahkan counter dan alasan penolakan pada jalur marker serta `reinforce()`.
- Tampilkan `villager count`, `bed`, `mode`, `distance`, `danger` dan jumlah kandidat lokasi yang lolos di status Phase 5.
- Perluas daftar blok permukaan untuk mencakup jalan dan plaza yang memang dibuat oleh Phase 6, sambil tetap memeriksa dua blok udara.
- Putuskan secara eksplisit apakah village Phase 6 harus memiliki marker Soldier sendiri atau cukup memakai sistem Phase 5.
- Jangan menyatakan `/locate` sudah diperbaiki sebelum ada hasil Content Log dan satu keberhasilan pada world baru dengan experiment yang sesuai.

