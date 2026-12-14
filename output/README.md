# Output Praktikum Visualisasi dan Animasi

Folder ini berisi hasil praktikum yang dipisah sesuai tuntutan tiap modul.
Video penyeberangan final berada di luar folder ini, yaitu
`../renders/animasi_menyebrang.mp4`.

## Daftar file

| Modul | File Blender | Preview | Isi |
| --- | --- | --- | --- |
| 1 — Human Model | `modul-1-human-model/Modul_1_Human_Model.blend` | `preview_modul_1.png` (1000×1250) | Karakter low-poly perempuan, material lengkap, rig 18 bone, pose T |
| 2 — Asset | `modul-2-asset/Modul_2_Asset.blend` | `preview_modul_2.png` (1280×720) | 4 mobil warna berbeda, 1 pohon, 1 lampu penyebrangan |
| 3 — Environment | `modul-3-environment/Modul_3_Environment.blend` | `preview_modul_3.png` (1400×800) | 5 gedung, jalan, trotoar, kerb, zebra cross, garis jalan |

## Spesifikasi singkat

### Modul 1 — Human Model

- Tinggi karakter ±1,762 m; 1.948 vertex dan 1.779 face.
- Rambut bob coklat dengan poni disapu, kaos merah, jeans navy, sneaker putih.
- Wajah low-poly: mata, alis, hidung, dan mulut tersenyum.
- Rig 18 bone dengan weighting per bagian tubuh (`PART_*`).
- File disimpan dalam pose T, tanpa action/animasi.

### Modul 2 — Asset

- Mobil sedan boxy low-poly: merah, biru, kuning, putih.
- Bodi dan kabin dibuat satu mesh; sisi kabin dipecah menjadi jendela depan
  dan belakang, lalu tiap bidang jendela di-inset dan didorong masuk. Kaca
  adalah sisi yang diperdalam, bukan panel terpisah. Roda silinder 12 sisi
  dan lubang roda hasil boolean.
- Pohon: batang konis 8 sisi + satu ico-sphere rendah poligon yang dibentuk
  abstrak (sesuai Modul 2).
- Lampu penyebrangan: tiang kotak hasil profil, housing, bezel, serta lensa
  merah dan hijau.
- Semua aset disusun di studio netral; tanpa animasi.

### Modul 3 — Environment

- 5 gedung berjajar, masing-masing 6 × 6 m, 3 lantai (tinggi total ±9,2 m):
  kuning, biru, oranye, hijau, ungu.
- Lis putih mengelilingi tiap lantai dan atap, pintu coklat berbingkai putih,
  jendela kaca hitam berbingkai putih (5 jendela per gedung).
- Jalan aspal lebar 8 m dengan garis putus tengah dan garis tepi putih.
- Trotoar 3,6 m di kedua sisi dengan material tile 1 m dan kerb terangkat.
- Zebra cross 12 garis putih membentang selebar jalan.
- Tanpa karakter, mobil, pohon, atau lampu; fokus pada environment Modul 3.

## Cara membuka

Buka salah satu file `.blend` dengan Blender 5.2. Setiap file sudah memiliki
kamera, lighting, dan pengaturan render PNG sendiri, jadi cukup tekan
`F12` untuk melihat preview dari sudut yang sama.

Scene gabungan lengkap (karakter + aset + environment + animasi) tetap berada
di `../praktikum-va.blend`. Video final ada di
`../renders/animasi_menyebrang.mp4`; MP4 dirender dari scene gabungan yang
memakai aset per modul ini.
