# Q001 · Phase 4D · Research Freeze

**LOCKED · v1.1.0 · 17 Desember 2026 · Persetujuan Phase 5 belum diberikan**

Mulai dari [pra-registrasi](PREREGISTRATION.md), [konfigurasi keputusan](LOCK.toml), [audit eksplorasi](AUDIT.md) dan [inventaris keluaran](EXPOSURE.csv). Ini adalah pra-registrasi internal setelah hasil 2020–2024 diketahui. Model keputusan baru memakai Bid/Ask untuk OOS saja. Protokol v1.0 tidak ditimpa. Strategi, kalender, skrip Phase 3B dan hasil terdahulu tidak berubah.

## Verifikasi pada commit publikasi

Gunakan checkout bersih dengan byte asli dan akhir baris LF, Python 3.12.16, DuckDB 1.4.4 dan NumPy 2.3.5. Perintah berikut hanya memeriksa integritas repo dan menjalankan tes sintetis atau metadata. Tidak ada perintah pembukaan holdout.

```sh
(cd research/Q001-gotobi/phase-4d && sha256sum -c SHA256SUMS)
python verify_q001_lock.py
python -m unittest discover -s tests -v
```

Untuk memeriksa juga keenam ZIP riset asli, gunakan folder yang berisi pilot Maret 2024, snapshot v1.0.0, Phase 3B, 4, 4B dan 4C. Hanya nama eksplisit di verifikator yang diterima. Tidak diperlukan vault. Ganti research-zips dengan lokasi paket sebelum menjalankan.

```sh
python verify_q001_lock.py --bundles research-zips
python audit_exposure_q001.py research-zips
```

[MANIFEST.json](MANIFEST.json) memuat commit dan tree sumber, hash 256-bit setiap berkas sumber terlacak, keenam arsip dan tiap anggotanya. [SHA256SUMS](SHA256SUMS) memuat hash manifest. Kedua file diterbitkan bersama pada commit lanjutan untuk menghindari referensi hash diri. Cocokkan pula hash manifest dengan tanda terima eksternal. Arsip riset lama berada di Library, tidak disalin ke Git. Penambahan atau perubahan file terlacak menyebabkan pemeriksaan gagal. Gunakan commit publikasi ini untuk audit mendatang.

Kunci bersifat prosedural dan berlaku pada alat verifikasi dan jalur riset. Hak akses administrator, penyimpanan vault dan alur akuisisi/QC yang sudah terpisah tidak diubah. Hash OOS dan izin evaluasi tidak disertakan. Persetujuan baru harus menyebut pembukaan Phase 5 secara eksplisit. Tidak ada izin tersirat dari keberhasilan verifikasi ini.
