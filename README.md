# Praktikum VA — Blender 5.2 + MCP

Proyek praktikum Visual Animasi: model karakter low-poly (Modul 1), aset jalan
(Modul 2), dan animasi lengkap penyeberangan jalan.

## File utama

| File | Isi |
| --- | --- |
| `praktikum-va.blend` | Scene final: karakter, rig, aset, environment, animasi, kamera, lighting |
| `scripts/build_character.py` | Membangun karakter Modul 1 |
| `scripts/build_assets.py` | Membangun mobil (4 warna), pohon, lampu penyebrangan, environment |
| `scripts/build_animation.py` | Rig, weight, walk cycle, animasi mobil & lampu, kamera |
| `scripts/render_animation.py` | Render animasi ke MP4 |
| `scripts/render_deliverables.py` | Render showcase & aset |
| `scripts/render_extras.py` | Render sheet aset studio + turnaround T-pose |
| `scripts/start_blender_mcp.py` | Menjalankan instance Blender kedua dengan add-on MCP aktif |
| `renders/animasi_menyebrang.mp4` | Video animasi final (1280×720, 24 fps, 16 detik) |
| `renders/showcase.png` | Still frame 250: lampu hijau, karakter menyeberang, mobil berhenti |
| `renders/aset.png` | Sheet aset: 4 mobil, pohon, lampu penyebrangan |
| `renders/karakter_turnaround.png` | Tampak depan / samping / belakang |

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

Instance pertama milik pengguna (scene unsaved) tidak disentuh. Instance kedua
dibuka dengan file project dan add-on MCP:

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

## Cara render

Render video penuh:
```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' -b `
  'C:\blender-test\praktikum-va.blend' `
  --python 'C:\blender-test\scripts\render_animation.py' -- `
  --start 1 --end 384 --out 'C:\blender-test\renders\animasi_menyebrang.mp4'
```

Render cepat untuk cek pose:

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' -b `
  'C:\blender-test\praktikum-va.blend' `
  --python 'C:\blender-test\scripts\render_checks.py'
```

## Rebuild dari nol

Jalankan berurutan (headless):

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'
& $blender -b 'C:\blender-test\praktikum-va.blend' --python 'C:\blender-test\scripts\build_character.py'
& $blender -b 'C:\blender-test\praktikum-va.blend' --python 'C:\blender-test\scripts\build_assets.py'
& $blender -b 'C:\blender-test\praktikum-va.blend' --python 'C:\blender-test\scripts\build_animation.py'
```

`build_character.py` menghapus isi koleksi Karakter, `build_assets.py` menghapus
isi Aset & Environment, dan `build_animation.py` membangun ulang rig serta
action. Urutan di atas aman dijalankan pada file yang sama.

## Timeline animasi (384 frame, 24 fps)

| Frame | Detik | Kejadian |
| --- | --- | --- |
| 1–72 | 0–3 | Mobil merah melaju dari kiri, lampu merah |
| 72–120 | 3–5 | Mobil berhenti di garis stop, karakter menunggu |
| 120–132 | 5–5,5 | Lampu penyebrangan berubah hijau |
| 132–324 | 5,5–13,5 | Karakter menyeberang 10 m dengan walk cycle |
| 324–325 | 13,5 | Lampu kembali merah |
| 336–372 | 14–15,5 | Mobil berakselerasi pergi |
| 372–384 | 15,5–16 | Hold akhir |

## Isi scene

Koleksi:

- **Karakter** — mesh `Karakter` + armature `Rig_Karakter`
- **Aset** — `Mobil_Merah`, `Mobil_Biru`, `Mobil_Kuning`, `Mobil_Putih`,
  `Pohon_01`–`Pohon_08`, `Lampu_Meram`, `Lampu_Meram_2`
- **Environment** — jalan, trotoar, zebra cross, garis jalan, tanah, gedung
- **Referensi** — disediakan untuk gambar referensi

### Modul 1 — karakter

- 1.244 vertex, 1.180 face, tinggi ±1,75 m
- Material: kulit, rambut coklat, kaos merah, jeans navy, sepatu putih/hitam
- Rig 18 bone: root, hips, spine, chest, neck, head, lengan, tangan, kaki, foot
- Rigify dan LoopTools diaktifkan sesuai modul; untuk animasi dipakai armature
  ringkas 18 bone agar weight low-poly lebih terkontrol
- Weight dihitung per mesh island (bukan automatic weights) agar bagian
  tubuh yang terpisah tidak saling tertarik
- Walk cycle 24 frame dengan ayunan kaki, lutut, lengan, dan bob badan

### Modul 2 — aset

- **Mobil** — sedan boxy low-poly, 4 warna, kaca gelap, lampu depan menyala,
  lampu belakang merah, velg 12 sisi, lubang roda dari boolean
- **Pohon** — batang 8 sisi + 3 ico sphere daun
- **Lampu penyebrangan** — tiang, housing, lensa merah & hijau dengan emission
  yang dianimasikan

## Catatan

- Video belum memiliki audio. Modul menyebut suara jalan; audio bisa ditambahkan
  di editor video (mis. CapCut/Premiere) memakai `animasi_menyebrang.mp4`.
- Gaya sengaja low-poly/flat sesuai referensi modul.
- `mcp-for-blender` adalah pihak ketiga dan menjalankan Python di dalam Blender;
  server dibatasi ke `localhost`.
- Jika instance MCP crash saat mengeksekusi script berat, jalankan script lewat
  Blender headless (`blender.exe -b ... --python ...`) seperti yang dipakai di
  proyek ini, lalu buka hasilnya di instance MCP untuk inspeksi.
