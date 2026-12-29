# Alternatif Phase 06 — Worldgen dengan Feature Rules

## Tujuan

Dokumen ini mencatat alternatif worldgen Phase 06 berdasarkan tiga addon referensi:

- `Abandoned-Ruin-Structures-v1.16.2.mcaddon`
- `Better-On-Bedrock-Addon-MCPE-1.20.mcaddon`
- `More-Simple-Structures-Addon-MCPE-1.20.mcaddon`

Ketiganya tidak memakai sistem Jigsaw modern. Polanya adalah:

```text
feature_rules/<rule>.json
        |
        v
features/<feature>.json
        |
        v
structures/<namespace>/<file>.mcstructure
```

## Apakah metode ini bisa dipakai?

Bisa, dan secara teknis layak dijadikan alternatif utama untuk target kita:
village, outpost, dan camp permanen muncul saat chunk baru dibuat.

Namun tidak boleh disebut pasti berhasil sebelum diuji pada Bedrock Android.
Hasil tetap dipengaruhi versi Bedrock, biome, terrain, ukuran struktur, dan isi
`.mcstructure`.

Kelebihan:

- Tidak bergantung pada `structure_set` Jigsaw yang sekarang bermasalah.
- Dapat langsung menempatkan `.mcstructure`.
- Posisi Y dapat mengikuti heightmap.
- Setiap kategori dapat memiliki frekuensi sendiri.
- Dapat memakai `grounded`, `leveled`, dan `adjustment_radius`.
- Polanya sama dengan tiga addon referensi.

Keterbatasan:

- Struktur hasil feature rule tidak otomatis menjadi target `/locate structure`.
- Tidak ada `spacing/separation` global yang presisi.
- Rule berbeda dapat memilih lokasi berdekatan atau bertumpuk.
- Struktur besar dapat gagal di terrain miring.

Referensi resmi:

- [minecraft:structure_template_feature](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/featuresreference/examples/features/minecraftstructure_template_feature?view=minecraft-bedrock-stable)
- [Feature Rules overview](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/featuresreference/examples/featuresintroduction?view=minecraft-bedrock-stable)
- [Feature Rules reference](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/featurerulesreference/examples/featurerulescomponents/feature_rules_document?view=minecraft-bedrock-stable)
- [Official feature tutorial](https://learn.microsoft.com/en-us/minecraft/creator/documents/featurestutorial_1?view=minecraft-bedrock-experimental)

## Hasil audit tiga addon referensi

| Addon | Teknik worldgen |
|---|---|
| Abandoned Ruin Structures | `features` + `feature_rules` + `.mcstructure` |
| Better on Bedrock | `features` + `feature_rules` + `.mcstructure` |
| More Simple Structures | `features` + `feature_rules` + `.mcstructure` |

Contoh feature yang perlu dibuat:

```json
{
  "format_version": "1.20.30",
  "minecraft:structure_template_feature": {
    "description": {"identifier": "warchief:village_feature"},
    "structure_name": "warchief:ih_warchief_feature/village",
    "adjustment_radius": 8,
    "facing_direction": "random",
    "constraints": {
      "grounded": {},
      "leveled": {"max_steepness": 3}
    }
  }
}
```

Contoh rule yang memanggilnya:

```json
{
  "format_version": "1.13.0",
  "minecraft:feature_rules": {
    "description": {
      "identifier": "warchief:village_rule",
      "places_feature": "warchief:village_feature"
    },
    "conditions": {
      "placement_pass": "surface_pass",
      "minecraft:biome_filter": [
        {"test": "has_biome_tag", "operator": "==", "value": "overworld"},
        {"test": "has_biome_tag", "operator": "!=", "value": "ocean"},
        {"test": "has_biome_tag", "operator": "!=", "value": "river"}
      ]
    },
    "distribution": {
      "iterations": 1,
      "scatter_chance": {"numerator": 1, "denominator": 64},
      "x": {"distribution": "uniform", "extent": [0, 15]},
      "y": "query.heightmap(variable.worldx, variable.worldz)",
      "z": {"distribution": "uniform", "extent": [0, 15]}
    }
  }
}
```

## Masalah generator kita yang harus dicatat

### 1. `structure_set` sekarang memiliki placement bermasalah

Di `tools/package_phase06.py` terdapat:

```python
"spacing": 5,
"separation": 3,
```

Referensi Bedrock menyebut `separation` harus lebih kecil dari setengah
`spacing`. Konfigurasi ini berpotensi membuat structure set ditolak atau tidak
menghasilkan instance.

### 2. Satu set memilih sembilan tipe

Satu kandidat hanya memilih salah satu dari:

```text
hamlet, village, town
watchpost, outpost, fortified_outpost
road_camp, mercenary_camp, mercenary_stronghold
```

Rate tiap ID tidak mudah diprediksi dan kegagalan satu kategori sulit diisolasi.

### 3. Jigsaw terlalu kompleks untuk bangunan tunggal

Setiap tipe memakai template pool, Jigsaw structure, dan structure set. Untuk
bangunan tunggal, `structure_template_feature` langsung lebih sederhana.

### 4. Constraint terrain belum cukup

Generator sekarang memakai `world_surface` dan `beard_thin`, tetapi belum
memakai `grounded` atau `leveled` seperti feature template. Town dan stronghold
dapat gagal atau salah posisi di lereng.

### 5. `/place` tidak membuktikan worldgen alami

`/place` hanya membuktikan template dapat dipanggil manual. Itu tidak
membuktikan rule alami berhasil memilih lokasi dan menempatkan struktur.

## Struktur folder yang perlu disiapkan

```text
behavior_pack/
├── feature_rules/
│   ├── hamlet_rule.json
│   ├── village_rule.json
│   ├── town_rule.json
│   ├── watchpost_rule.json
│   ├── outpost_rule.json
│   ├── fortified_outpost_rule.json
│   ├── road_camp_rule.json
│   ├── mercenary_camp_rule.json
│   └── mercenary_stronghold_rule.json
├── features/
│   └── sembilan feature JSON sesuai rule
└── structures/warchief/ih_warchief/
    └── dua belas file `.mcstructure` hasil generator Python
```

Build Python tetap boleh menjadi sumber `.mcstructure`; file feature dan rule
dapat dibuat otomatis saat packaging.

## Strategi variasi ukuran

Pada pilot, jangan gabungkan semua tipe dalam satu random pool. Gunakan rule
terpisah untuk:

- `hamlet`, `village`, `town`;
- `watchpost`, `outpost`, `fortified_outpost`;
- `road_camp`, `mercenary_camp`, `mercenary_stronghold`.

Dengan begitu rate tiap kategori dapat diukur dan kegagalan lebih mudah
ditelusuri. `scatter_chance` adalah peluang per percobaan chunk, bukan jarak
pasti. Nilai awal pilot yang masuk akal:

```text
hamlet 1/48, village 1/96, town 1/192 chunk
watchpost 1/64, outpost 1/128, fortified_outpost 1/256 chunk
road_camp 1/48, mercenary_camp 1/96, stronghold 1/192 chunk
```

Angka ini bukan final. Town selebar 47 blok dan stronghold selebar 31 blok tidak
aman jika dipaksa muncul setiap dua chunk.

## Masalah yang wajib diselesaikan sebelum migrasi

### `/locate`

Feature rule tidak otomatis mendaftarkan instance sebagai target `/locate`.
Identifier Jigsaw memang digunakan oleh Structure Set dan `/locate`, sedangkan
Feature Rule mengontrol penempatan feature.

Pilihan yang harus dicatat:

1. Feature Rules menjadi generator utama, Jigsaw tetap dipertahankan untuk
   `/place` dan kemungkinan locator.
2. Feature Rules menjadi generator utama, lalu dibuat locator internal berbasis
   koordinat/tag/status.
3. Jigsaw tetap menjadi generator utama jika `/locate` adalah syarat mutlak.

### Benturan antarstruktur

Feature rule berbeda tidak memiliki separation global. Perlu diuji:

- `block_intersection`;
- `grounded` dan `leveled`;
- rate lebih rendah untuk struktur besar;
- benturan dengan village dan outpost vanilla.

### Terrain miring

`adjustment_radius` hanya memberi ruang mencari posisi valid di sekitar titik
awal. Itu tidak meratakan seluruh town. Perlu diputuskan apakah bangunan besar
boleh gagal di lereng, membuat fondasi sendiri, dibatasi ke terrain datar, atau
memakai layout lebih kecil.

### Lantai dan rotasi

Sebelum migrasi, verifikasi bahwa:

- lantai seluruh struktur berada di Y lokal 0;
- fence atau tower tidak dianggap sebagai ground level;
- marker `warchief:foundation` berada di permukaan lantai;
- rotasi tidak menanam bed, pintu, bell, atau marker;
- udara eksplisit tidak membuat lubang berlebihan.

### Marker dan entity

Pola yang sekarang sebaiknya dipertahankan: `.mcstructure` hanya menyimpan
marker, script memproses marker, dan entity hidup tidak disimpan dalam template.
Setelah feature placement harus diuji bahwa `minecraft:tick` tetap memanggil
custom component `warchief:populate`.

### Versi

Addon referensi memakai format lama, sedangkan target kita memakai Bedrock
1.26.40 dan Script API 2.9.0. Format feature harus mengikuti schema resmi yang
didukung target, bukan menyalin manifest referensi secara langsung.

## Rencana migrasi aman

### Tahap A — Pilot `hamlet`

1. Pertahankan Jigsaw dan archive 0.6.2 sebagai fallback.
2. Tambahkan satu feature dan satu rule untuk `hamlet`.
3. Matikan random rotation terlebih dahulu.
4. Buat world baru dan amati worldgen alami.
5. Pastikan bangunan muncul dan tiga marker menjadi villager.
6. Simpan Content Log dan koordinat.

### Tahap B — Terrain safety

1. Tambahkan `grounded`.
2. Tambahkan `leveled` dengan `max_steepness` kecil.
3. Uji plains, forest, meadow, taiga, desert, savanna, lereng, pantai, dan
   sungai.
4. Catat placement gagal dan kerusakan terrain.

### Tahap C — Semua kategori

1. Tambahkan tiga ukuran village.
2. Tambahkan tiga ukuran outpost.
3. Tambahkan tiga ukuran camp.
4. Atur rate per kategori.
5. Uji overlap dan performa.

### Tahap D — Keputusan locator

Setelah feature worldgen terbukti, pilih apakah Jigsaw dipertahankan untuk
`/locate`, locator internal dibuat, atau `/locate` tidak digunakan untuk
feature-generated structure.

## Checklist persiapan

- [ ] Konfirmasi versi Bedrock Android yang diuji.
- [ ] Simpan build Jigsaw 0.6.2 sebagai fallback.
- [ ] Tambahkan generator `features` dan `feature_rules`.
- [ ] Pastikan semua `.mcstructure` masuk ke `behavior_pack/structures`.
- [ ] Buat pilot `hamlet`.
- [ ] Uji `grounded` dan `leveled`.
- [ ] Verifikasi custom block tick dan marker.
- [ ] Verifikasi tidak ada entity duplikat.
- [ ] Catat perilaku `/locate`.
- [ ] Uji overlap dengan struktur vanilla.
- [ ] Uji beberapa seed baru.
- [ ] Periksa Content Log.
- [ ] Baru migrasikan sembilan tipe.
- [ ] Untuk proof, gunakan rate padat dan cari struktur dalam beberapa chunk.
- [ ] Setelah proof berhasil, turunkan rate untuk balance normal.

## Rekomendasi

Feature Rules layak dijadikan jalur pilot utama karena ketiga addon referensi
menggunakannya dan dokumentasi resmi Bedrock mendukung `structure_template_feature`.

## Audit lanjutan dan mode proof

Audit terhadap file referensi menemukan bahwa ketiga addon memakai
`format_version: "1.20.30"` untuk `structure_template_feature`, mengikuti minimum
yang didokumentasikan untuk komponen tersebut pada Bedrock modern. Feature Rules
tetap memakai `format_version: "1.13.0"`, sesuai schema resminya.
Generator Phase 06 sebelumnya memakai `1.21.130` untuk semua file hasil generate.
Mode proof sekarang dinormalisasi ke `1.13.0` dan memakai konfigurasi minimal
yang sama seperti addon referensi:

```json
{
  "adjustment_radius": 8,
  "facing_direction": "random",
  "constraints": {
    "grounded": {}
  }
}
```

`ground_level`, `rotate_around_center`, dan `leveled` tidak digunakan pada
pilot proof pertama agar tidak menambah field baru yang tidak dipakai oleh
referensi yang sudah terbukti berjalan.

Density dinaikkan sementara untuk membuktikan bahwa generator benar-benar
menjalankan placement:

| Kategori | Ukuran kecil | Ukuran sedang | Ukuran besar |
|---|---:|---:|---:|
| Pillager | 1/2 chunk | 1/3 chunk | 1/4 chunk |
| Village | 1/3 chunk | 1/4 chunk | 1/6 chunk |
| Mercenary | 1/6 chunk | 1/8 chunk | 1/12 chunk |

Ini adalah mode diagnosis, bukan balance final. Jika mode ini tetap tidak
menghasilkan satu bangunan pun di world baru, masalahnya bukan lagi jarak atau
rate, melainkan registrasi Feature Rules, dukungan runtime, atau format
`.mcstructure` yang ditolak engine.

### Template Feature dan Template Jigsaw dipisahkan

Template Jigsaw lama memiliki blok anchor `JigsawBlock` di tengah lantai agar
`/place` Jigsaw dapat menemukan `warchief:floor`. Anchor tersebut tidak cocok
untuk `minecraft:structure_template_feature`, karena Feature Rule memerlukan
template bangunan statis dengan lantai nyata untuk constraint `grounded`.

Build sekarang menghasilkan dua salinan:

- `structures/warchief/ih_warchief/*` — template dengan anchor Jigsaw untuk fallback manual;
- `structures/warchief/ih_warchief_feature/*` — template bersih tanpa anchor untuk Feature Rules.

Mencampur kedua jenis template adalah penyebab kode yang sebelumnya belum
diaudit dengan benar.

## Keputusan arsitektur sementara

Phase 06 akan memakai metode `feature_rules` sebagai metode worldgen utama.

Setiap bangunan memiliki generator/feature rule sendiri. Kita tidak memakai
satu weighted `structure_set` yang memilih salah satu dari sembilan bangunan.

```text
warchief_hamlet_rule              -> warchief_hamlet_feature
warchief_village_rule             -> warchief_village_feature
warchief_town_rule                -> warchief_town_feature
warchief_watchpost_rule           -> warchief_watchpost_feature
warchief_outpost_rule             -> warchief_outpost_feature
warchief_fortified_outpost_rule   -> warchief_fortified_outpost_feature
warchief_road_camp_rule           -> warchief_road_camp_feature
warchief_mercenary_camp_rule      -> warchief_mercenary_camp_feature
warchief_stronghold_rule          -> warchief_stronghold_feature
```

Alasan keputusan:

- Setiap bangunan mempunyai peluang muncul sendiri.
- Kegagalan satu bangunan tidak membatalkan kategori lain.
- Village, outpost, dan camp dapat muncul dalam world yang sama tanpa satu
  weighted roll memilih hanya satu tipe pada setiap kandidat.
- Rate setiap ukuran dapat diseimbangkan secara independen.
- Content Log dan hasil QC dapat menunjukkan generator mana yang gagal.
- Struktur besar dapat diberi peluang lebih kecil tanpa mengurangi kemunculan
  struktur kecil.

Keputusan ini tidak berarti semua bangunan harus muncul di setiap chunk. Setiap
rule tetap memakai `scatter_chance`, biome filter, dan constraint terrain.
Peluang awal harus dikalibrasi agar bangunan kecil sering terlihat, sementara
town, fortified outpost, dan stronghold tidak bertumpuk.

Definisi Jigsaw dan template lama tetap disimpan sebagai fallback manual sampai
feature rule pilot terbukti berhasil di Bedrock Android. `structure_set` Jigsaw
tidak diaktifkan dalam archive final agar tidak terjadi dua generator alami yang
menempatkan bangunan secara bersamaan. Status `/locate` harus diuji terpisah
karena feature-generated structure tidak otomatis menjadi target `/locate`.

Jangan langsung menghapus Jigsaw. Arsitektur paling aman adalah:

```text
Jigsaw/template lama sebagai fallback manual
        +
Feature Rules untuk pilot worldgen alami
        +
Keputusan `/locate` setelah pilot terbukti
```

Pilot harus dimulai dari satu `hamlet`. Jika hamlet muncul alami, terrain benar,
dan marker berhasil memunculkan villager, pola yang sama dapat diperluas ke
outpost dan mercenary camp.
