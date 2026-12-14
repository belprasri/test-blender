# Praktikum VA — Blender 5.2 + MCP

Proyek praktikum Visualisasi dan Animasi: karakter low-poly (Modul 1), aset
jalan (Modul 2), environment kota (Modul 3), dan scene penyeberangan lengkap.
Video animasi final sudah dirender dari scene gabungan yang memakai aset
hasil tiap modul.

## Output per modul

Folder `output/` berisi tiga deliverable terpisah, masing-masing dengan file
`.blend` dan preview PNG:

| Modul | File | Preview | Isi |
| --- | --- | --- | --- |
| 1 | `output/modul-1-human-model/Modul_1_Human_Model.blend` | `preview_modul_1.png` | Karakter T-pose + rig, tanpa animasi |
| 2 | `output/modul-2-asset/Modul_2_Asset.blend` | `preview_modul_2.png` | 4 mobil, 1 pohon, 1 lampu penyebrangan |
| 3 | `output/modul-3-environment/Modul_3_Environment.blend` | `preview_modul_3.png` | 5 gedung, jalan, trotoar, zebra cross |

Penjelasan lengkap ada di `output/README.md`.

## File utama

| File | Isi |
| --- | --- |
| `praktikum-va.blend` | Scene gabungan: karakter, rig, aset, environment, animasi, kamera, lighting |
| `scripts/build_character.py` | Membangun karakter Modul 1 |
| `scripts/build_assets.py` | Membangun mobil, pohon, lampu, gedung, jalan, trotoar, zebra |
| `scripts/build_animation.py` | Rig, weight, walk cycle, animasi mobil & lampu, kamera |
| `scripts/build_module_outputs.py` | Membuat tiga file output modul + preview PNG |
| `scripts/render_showcase.py` | Render still showcase frame 250 |
| `scripts/render_animation.py` | Render video MP4 final |
| `scripts/render_deliverables.py` | Render showcase dan tampak karakter (legacy) |
| `scripts/render_extras.py` | Render sheet aset studio dan turnaround T-pose (legacy) |
| `scripts/render_face_check.py` | Render close-up wajah |
| `scripts/combine_turnaround.ps1` | Gabung tampak depan/samping/belakang |
| `scripts/start_blender_mcp.py` | Menjalankan instance Blender kedua dengan MCP |
| `renders/showcase.png` | Still frame 250: lampu hijau, karakter menyeberang |
| `renders/animasi_menyebrang.mp4` | Video final 1280×720, 24 fps, 16 detik, H.264 tanpa audio |
| `renders/aset.png` | Sheet aset (sama dengan preview Modul 2) |
| `renders/karakter_turnaround.png` | Tampak depan / samping / belakang, T-pose |
| `renders/face_check.png` | Close-up wajah karakter |
| `low-poly-girl.jpg` | Referensi karakter Modul 1 |
| `ref jalan.jpeg` | Referensi jalan/trotoar/zebra Modul 3 |

## Setup MCP untuk Blender 5.2

Yang sudah dipasang:

- `uv` / `uvx` (winget, `astral-sh.uv`)
- Server `mcp-for-blender` (dijalankan lewat `uvx mcp-for-blender`)
- Add-on Blender di
  `%APPDATA%\Blender Foundation\Blender\5.2\scripts\addons\blender_mcp.py`
- Entri global OpenCode `blender` di
  `C:\Users\STITEK\.config\opencode\opencode.json`

Cek koneksi:

```powershell
opencode mcp list
```

Hasil yang diharapkan: `✓ blender connected`.

### Menjalankan instance Blender kedua

Instance pertama milik pengguna tidak disentuh. Instance kedua dibuka dengan
file project dan add-on MCP:

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' `
  'C:\blender-test\praktikum-va.blend' `
  --python 'C:\blender-test\scripts\start_blender_mcp.py'
```

Server MCP mendengarkan di `127.0.0.1:9876`. Add-on hanya menerima koneksi
localhost.

### Konfigurasi OpenCode

Entri MCP dibuat dengan:

```powershell
opencode mcp add blender --global `
  --env BLENDER_HOST=localhost `
  --env BLENDER_PORT=9876 `
  -- "C:\Users\STITEK\AppData\Local\Microsoft\WinGet\Packages\astral-sh.uv_Microsoft.Winget.Source_8wekyb3d8bbwe\uvx.exe" mcp-for-blender
```

## Membuat output modul

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' -b `
  'C:\blender-test\praktikum-va.blend' `
  --python 'C:\blender-test\scripts\build_module_outputs.py'
```

Script ini membuka scene gabungan tiga kali, memangkas isi sesuai modul,
menyimpan `.blend` baru, lalu merender preview PNG. File output tidak memuat
action/animasi.

Render ulang still showcase:

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' -b `
  'C:\blender-test\praktikum-va.blend' `
  --python 'C:\blender-test\scripts\render_showcase.py'
```

## Video final

Video penyeberangan sudah dirender: 384 frame, 16 detik, 1280×720, 24 fps,
H.264, tanpa audio (1,95 MB). Video memakai aset yang sudah disetujui per
modul: karakter Modul 1, mobil/pohon/lampu versi Modul 2, dan environment
Modul 3. Pada awal video, mobil putih, kuning, dan biru di lajur jauh melaju
ke kiri keluar frame, sehingga opening tidak statis.

Perintah render ulang:

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' -b `
  'C:\blender-test\praktikum-va.blend' `
  --python 'C:\blender-test\scripts\render_animation.py' -- `
  --start 1 --end 384 --out 'C:\blender-test\renders\animasi_menyebrang.mp4'
```

`render_animation.py` mengatur sendiri output MP4, resolusi 1280×720, 24 fps,
dan audio nonaktif. Scene utama tetap disetel ke output PNG agar render frame
tunggal tidak menimpa video.

## Rebuild dari nol

Jalankan berurutan (headless):

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'
& $blender -b 'C:\blender-test\praktikum-va.blend' --python 'C:\blender-test\scripts\build_character.py'
& $blender -b 'C:\blender-test\praktikum-va.blend' --python 'C:\blender-test\scripts\build_assets.py'
& $blender -b 'C:\blender-test\praktikum-va.blend' --python 'C:\blender-test\scripts\build_animation.py'
& $blender -b 'C:\blender-test\praktikum-va.blend' --python 'C:\blender-test\scripts\build_module_outputs.py'
```

`build_character.py` menghapus isi koleksi Karakter, `build_assets.py`
menghapus isi Aset & Environment, `build_animation.py` membangun ulang rig
serta action, dan `build_module_outputs.py` membuat deliverable per modul.

## Timeline animasi (384 frame, 24 fps)

| Frame | Detik | Kejadian |
| --- | --- | --- |
| 1–72 | 0–3 | Mobil putih, kuning, biru di lajur jauh melaju ke kiri; mobil merah datang dari kiri, lampu merah |
| 72–120 | 3–5 | Mobil merah berhenti di zebra; tiga mobil lajur jauh keluar frame; karakter menunggu |
| 120–132 | 5–5,5 | Lampu penyebrangan berubah hijau |
| 132–324 | 5,5–13,5 | Karakter menyeberang 10 m dengan walk cycle |
| 324–325 | 13,5 | Lampu kembali merah |
| 336–372 | 14–15,5 | Mobil merah berakselerasi pergi |
| 372–384 | 15,5–16 | Hold akhir |

## Isi scene gabungan

Koleksi:

- **Karakter** — mesh `Karakter` + armature `Rig_Karakter`
- **Aset** — `Mobil_Merah`, `Mobil_Biru`, `Mobil_Kuning`, `Mobil_Putih`,
  `Pohon_01`–`Pohon_08`, `Lampu_Meram`, `Lampu_Meram_2`
- **Environment** — `Gedung_1`–`Gedung_5`, jalan, trotoar, kerb, zebra,
  garis jalan, tanah
- **Referensi** — koleksi kosong untuk gambar referensi

### Modul 1 — karakter

- 1.948 vertex, 1.779 face, tinggi ±1,76 m (proporsi diukur dari
  `low-poly-girl.jpg`; kepala ±21% tinggi badan).
- Rambut bob coklat dengan poni disapu, kaos merah, jeans navy, sneaker putih
  dengan outsole/panel/collar hitam.
- Wajah: mata rounded-rectangle gelap, alis, hidung ridge, mulut tipis
  tersenyum.
- Rig 18 bone: root, hips, spine, chest, neck, head, lengan, tangan, kaki, foot.
- Weight dihitung dari tag `PART_*` per bagian tubuh agar bagian yang terpisah
  tidak saling tertarik.
- Walk cycle 24 frame dengan ayunan kaki, lutut, lengan, dan bob badan.

### Modul 2 — aset

- **Mobil** — sedan boxy low-poly, 4 warna (merah, biru, kuning, putih).
  Bodi dan kabin satu mesh: sisi kabin dipecah menjadi jendela depan dan
  belakang, tiap jendela di-inset 7,5 cm lalu didorong masuk 3,5 cm sehingga
  kaca hanya berupa sisi yang diperdalam (bukan panel terpisah). Roda silinder
  12 sisi, lubang roda hasil boolean.
- **Pohon** — batang konis 8 sisi + satu ico-sphere rendah poligon yang
  dibentuk abstrak, sesuai langkah Modul 2.
- **Lampu penyebrangan** — tiang kotak, housing, bezel putih, lensa merah dan
  hijau dengan emission yang dianimasikan.

### Modul 3 — environment

- **Gedung** — 5 gedung identik 6 × 6 m, 3 lantai, warna kuning, biru, oranye,
  hijau, ungu. Lis putih mengelilingi tiap lantai dan atap, pintu coklat
  berbingkai putih, jendela kaca hitam berbingkai putih (5 jendela per gedung).
- **Jalan** — aspal 8 m, garis putus tengah, garis tepi putih, garis stop.
- **Trotoar** — 3,6 m di kedua sisi, material tile 1 m, kerb terangkat.
- **Zebra cross** — 12 garis putih membentang selebar jalan.
- **Tanah kota** — bidang netral di luar jalan/trotoar.

## Catatan

- Video belum memiliki audio. Modul menyebut suara jalan; audio bisa ditambahkan
  di editor video setelah MP4 final dibuat.
- Gaya sengaja low-poly/flat sesuai referensi modul.
- `mcp-for-blender` adalah pihak ketiga dan menjalankan Python di dalam Blender;
  server dibatasi ke `localhost`.
- Jika instance MCP crash saat mengeksekusi script berat, jalankan script lewat
  Blender headless (`blender.exe -b ... --python ...`) seperti yang dipakai di
  proyek ini, lalu buka hasilnya di instance MCP untuk inspeksi.
