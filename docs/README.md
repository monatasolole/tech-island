# Tech Island - Documentation

## Chapter 2 - Building exploration and character cameras

Snapshot 2.1, 15 Desember / December 2026, tetap dalam Chapter 2. Panduan step by step, library,
penjelasan tiap modul, diagram arsitektur/alur, konfigurasi, troubleshooting,
checklist manual dan source lengkap 30 file bernomor baris dengan SHA-256.
Manifest juga mencatat hash dan struktur ketiga GLB karakter.

| Bahasa | Markdown | PDF |
| --- | --- | --- |
| Bahasa Indonesia | [Chapter 2 lengkap](tech-island-chapter-2.id.md) | [PDF 63 halaman](../output/pdf/tech-island-chapter-2.id.pdf) |
| English | [Complete Chapter 2](tech-island-chapter-2.en.md) | [63-page PDF](../output/pdf/tech-island-chapter-2.en.pdf) |

Topik: kategori/filter bangunan, pemetaan anchor dan roof mesh, fokus gedung,
visibilitas bounding box, lighting, follow karakter, transisi masuk/keluar,
switch POV depan/belakang dan pemisahan motion dari aksi fokus.
Revisi 2.1 menambahkan Doctor (Walk/Idle/Run/Wave), speed multiplier, panel custom
appearance, mapping mesh/material, isolasi cache GLB, reset appearance, framing
panel responsive, label kantor English dan temuan ekspresi wajah.

Bagian 12 menjelaskan Doctor/custom appearance; bagian 13 mencatat perubahan
2.0 -> 2.1; bagian 14 berisi source snapshot terbaru. Diagram tambahan:
[Doctor appearance flow](assets/chapter2-doctor-appearance.png).

Hasil pemeriksaan: [verification](chapter-2-verification.txt).
Identitas source: [manifest SHA-256](chapter-2-source-manifest.json).
Pemeriksaan visual aplikasi di browser masih perlu dilakukan; pemeriksaan PDF
tidak menggantikan pengujian interaksi aplikasi.

Regenerasi Chapter 2 (jalankan dari root tech-island):

```sh
python3 scripts/build-chapter2-docs.py
python3 -m venv /tmp/tech-island-chapter2-env
/tmp/tech-island-chapter2-env/bin/pip install reportlab pypdf pymupdf pillow
/tmp/tech-island-chapter2-env/bin/python scripts/render-chapter2-pdf.py
```

Generator Markdown tidak memerlukan package Python tambahan. Renderer PDF memakai
font Arial/Courier New macOS; sesuaikan font path untuk OS lain. Diagram PNG berada
di docs/assets dan hasil QA render di tmp/pdfs/chapter-2. Verifikasi aplikasi dan
inspeksi ulang hasil PDF setiap regenerasi; file verification merupakan catatan
run dokumentasi ini, bukan hasil otomatis dari generator.

## Chapter 1 - Foundation

Snapshot dokumentasi 1.0, 11 Desember 2026. Aplikasi tidak diubah pada proses dokumentasi ini.

| Bahasa | Markdown | PDF |
| --- | --- | --- |
| Bahasa Indonesia | [Panduan lengkap](tech-island-chapter-1.id.md) | [PDF 43 halaman](../output/pdf/tech-island-chapter-1.id.pdf) |
| English | [Complete guide](tech-island-chapter-1.en.md) | [43-page PDF](../output/pdf/tech-island-chapter-1.en.pdf) |

Isi: setup, library, arsitektur, diagram graph jalan, formula gerakan, state/pose,
penjelasan tiap file, konfigurasi, panduan perubahan, troubleshooting dan source
lengkap bernomor baris dengan hash snapshot. Hasil cek: [verification](chapter-1-verification.txt).

## Regenerasi / Regeneration

Gunakan Node 22 dan environment Python terpisah agar dependency PDF tidak masuk
ke aplikasi. Renderer saat ini memakai font Arial dan Courier New dari macOS.
Pada OS lain, sesuaikan lokasi font pada script renderer.

```sh
node scripts/build-chapter1-docs.mjs
python3 -m venv /tmp/tech-island-docs-env
/tmp/tech-island-docs-env/bin/pip install reportlab pypdf pymupdf pillow
/tmp/tech-island-docs-env/bin/python scripts/render-chapter1-pdf.py
```

Generator Markdown mengambil source dari disk. Renderer menghasilkan diagram PNG
di docs/assets, PDF di output/pdf dan halaman QA/contact sheet di tmp/pdfs/chapter-1.
Periksa ulang versi, tanggal, hasil verifikasi dan setiap halaman PDF setelah source
berubah; jangan menganggap hasil cek snapshot ini berlaku untuk perubahan berikutnya.
