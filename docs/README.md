# Chapter 1 - Tech Island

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
