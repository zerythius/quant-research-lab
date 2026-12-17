# Quant Research Lab

Laboratorium riset kuantitatif untuk menguji hipotesis pasar secara terukur. Hanya riset dan simulasi. Jangan simpan kredensial broker atau kirim order riil.

## Q001 · USDJPY Gotobi Anomaly

Apakah USDJPY cenderung naik menjelang fixing Tokyo dan turun sesudahnya pada hari Gotobi dibanding hari biasa?

**Fase 2** · [Pipeline data USDJPY](data/README.md) tersedia. [Audit 5 Maret 2024](reports/Q001/2024-03-05.md) menemukan 1.438 menit valid. [Pilot Maret 2024](reports/Q001/2024-03/README.md) selesai dengan 30.560 menit valid. Cakupan 2020–2026 masih perlu diperiksa. Belum ada hasil replikasi.

Uji satu hari terlebih dahulu dari root repo dengan Python 3.11 atau 3.12.

```sh
python -m pip install -r requirements.txt
python fetch_usdjpy.py --start 2024-03-05 --end 2024-03-05
```

Untuk seluruh rentang Q001 jalankan `python fetch_usdjpy.py`. Cek status JSON sebelum melanjutkan. HTTP 429 menghentikan proses.

1. Baca [protokol](research/Q001-gotobi/PROTOCOL.md) dan [sumber asli](papers/README.md).
2. Periksa [parameter](research/Q001-gotobi/config.toml) dan jalankan tes dari root dengan Python 3.11+ setelah memasang dependensi.

```sh
python -m unittest discover -s tests -v
```

3. Fase 2 dimulai dengan [audit sumber dan skema data](data/README.md). Catat revisi di [log](research/Q001-gotobi/CHANGELOG.md) sebelum menghitung hasil.
4. Gunakan [format laporan](reports/Q001/README.md) untuk mencatat semua hasil, termasuk yang negatif.

## Struktur

| Lokasi | Kegunaan |
|---|---|
| papers/ | Rujukan dan batas replikasi |
| research/Q001-gotobi/ | Protokol, parameter, log dan notebooks untuk eksplorasi |
| data/ | Data lokal, kalender dan petunjuk audit |
| src/quant_lab/ | Modul Python yang disiapkan untuk strategi, backtesting, statistik dan simulasi eksekusi |
| tests/ | Pemeriksaan konsistensi protokol |
| reports/Q001/ | Hasil agregat dan catatan reproduksi |

Untuk studi baru, gunakan ID berikutnya dengan protokol dan konfigurasi terpisah. Modul bersama tidak boleh memuat parameter spesifik studi.

## Q001 · Akuisisi tahunan

[Run 49708752711](https://github.com/zerythius/quant-research-lab/actions/runs/49708752711) memproses satu tahun per job, dengan jeda lima detik dan filter pilot. Tahun 2026 dibatasi hari UTC terakhir yang sudah selesai ketika job dimulai. [Workflow audit](.github/workflows/q001-audit.yml) mengolah mask kualitas tanpa harga. [Jadwal Gotobi](research/Q001-gotobi/calendar/README.md) hanya mencakup 2020–2024.

Gunakan research-YYYY untuk penelitian. Seluruh vault adalah arsip mentah terbatas, termasuk partisi yang melintasi batas tahun JST. Jangan gabung dengan data penelitian. Retensi artefak yang diminta 90 hari. [Penutupan 2026](.github/workflows/q001-close.yml) dijadwalkan 2 Januari 2027 UTC untuk melengkapi arsip yang belum tersedia, menyimpan holdout terpisah dan menghitung ulang cakupan. GitHub cron tidak memiliki kolom tahun. Pemeriksaan tahun menonaktifkan pengambilan di tahun lain. Hapus workflow penutupan setelah verifikasi akhir.

## Q001 · Phase 3A

Gunakan [snapshot in-sample v1.0.0](reports/Q001/v1.0.0/README.md) untuk penelitian 2020–2024. Snapshot memuat empat perbaikan UTC setelah akuisisi tahunan. Verifikasi SHA-256 sebelum digunakan.

## Q001 · Phase 3B

[Mesin backtest dan laporan baseline](reports/Q001/phase-3b/README.md) memakai snapshot v1.0.0. Jalankan `python backtest_q001.py incoming/v1 incoming/phase3b` dari root repo. Tes otomatis dijalankan sebelum pembacaan data.

## Q001 · Phase 4

[Validasi statistik 2020–2024](reports/Q001/phase-4/README.md) mencakup bootstrap blok, koreksi Holm, permutasi dalam strata, transaksi ekstrem dan stabilitas antarperiode. Holdout tetap tertutup.

## Q001 · Phase 4B

[Stres waktu dan biaya eksekusi](reports/Q001/phase-4b/README.md) bersifat eksploratif dan terbatas pada data 2020–2024. Seluruh aturan baseline dipertahankan.

## Q001 · Phase 4C

[Rezim volatilitas, kalender dan stabilitas 2020–2024](reports/Q001/phase-4c/README.md) menggunakan data sebelum entry untuk klasifikasi volatilitas. Seluruh hasil bersifat eksploratif.

## Q001 · Phase 4D · LOCKED

[Pra-registrasi internal v1.1.0 dan manifest freeze](research/Q001-gotobi/phase-4d/README.md) mengunci aturan, hipotesis dan kriteria keputusan sebelum pengujian independen. Verifikasi integritas tidak membuka holdout. Phase 5 memerlukan persetujuan eksplisit terpisah.
