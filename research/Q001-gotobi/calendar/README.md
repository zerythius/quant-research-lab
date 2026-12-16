# Kalender Q001 · 2020–2024

Sumber tanggal merah adalah [Cabinet Office Jepang](https://www8.cao.go.jp/chosei/shukujitsu/gaiyou.html). Ekstrak 89 tanggal unik dari [CSV CP932](https://www8.cao.go.jp/chosei/shukujitsu/syukujitsu.csv), SHA-256 sumber 19cec37a743c96995cdb9cb52b685c9003634682a9b0e1a640a6b9b96881fe964a. Termasuk hari libur pengganti dan perubahan kalender Olimpiade.

[Daftar lengkap](schedule.csv) mengikuti [protokol](../PROTOCOL.md). Target adalah tanggal kandidat, hanya baris included=1 yang digunakan. Hari Sabtu, Minggu dan Senin libur dipindahkan ke Jumat terdekat sebelumnya. Jika Jumat itu libur, keluarkan tanpa pemajuan kedua. Abaikan libur Selasa–Jumat yang jatuh pada tanggal nominal.

| Tahun | Nominal | Reguler | Maju sah | Libur langsung | Konflik Jumat | Efektif |
|---|---:|---:|---:|---:|---:|---:|
| 2020 | 71 | 48 | 20 | 2 | 1 | 68 |
| 2021 | 71 | 49 | 20 | 1 | 1 | 69 |
| 2022 | 71 | 46 | 22 | 1 | 2 | 68 |
| 2023 | 71 | 49 | 20 | 1 | 1 | 69 |
| 2024 | 71 | 50 | 18 | 1 | 2 | 68 |
| Total | 355 | 242 | 100 | 6 | 7 | 342 |

Validasi kalender tidak memerlukan data harga. Untuk memvalidasi ketersediaan menit, gunakan laporan gotobi.csv dan windows.csv dari [workflow audit](../../../.github/workflows/q001-audit.yml). Jendela dinilai berdasarkan kedua ujung saja. A23 memakai 23.00 hari kalender sebelumnya. Tidak ada substitusi jam.

## Reproduksi

Dari root repo jalankan `python audit_history.py --calendar-only --out research/Q001-gotobi/calendar`. Untuk data QC hasil Actions, ekstrak setiap artefak qc-* ke incoming/ dengan mempertahankan folder nama artefaknya. Jalankan `python collect_quality.py incoming history-report --cutoff 2026-12-31` ke direktori baru. Batas akhir mengikuti tanggal terakhir di mask 2026 jika lebih awal. Jika batch belum ada, observasi diberi tanda unknown.

## Arti kolom

- scheduled menghitung sesi FX reguler Minggu 17.00 sampai Jumat 17.00 waktu New York, termasuk penyesuaian DST. Penutupan khusus Natal dan Tahun Baru bisa muncul sebagai anomali. Periksa sebelum menyebutnya gangguan feed.
- valid adalah menit unik yang lulus filter. zero_volume berarti ada dua sisi mentah dan minimal satu bervolume nol. raw_missing berarti menit mentah tidak berpasangan dalam arsip yang tersedia. rejected mencakup penolakan lain. unknown berarti cakupan arsip belum bisa dipastikan. outside_valid adalah menit valid di luar sesi reguler, dipisahkan dari penyebut.
- coverage_pct = 100 × valid / scheduled. Lihat annual.csv, monthly.csv, daily.csv dan anomalies.csv. Semua angka memakai JST. Mask V/Z/M/R/?/S masing-masing mewakili valid, volume nol, tidak berpasangan, penolakan lain, belum diketahui dan Sabtu UTC.
- Hanya gunakan artefak research-2020 sampai research-2024 untuk penelitian, dengan buffer 31 Desember 2019 dikeluarkan dari hitungan. Arsip vault memakai partisi UTC yang dapat melintasi batas JST. Simpan terpisah. Audit hanya memakai qc-*, tanpa OHLC atau return. Pemisahan ini logis dalam repo privat, bukan pembatasan izin per artefak.
