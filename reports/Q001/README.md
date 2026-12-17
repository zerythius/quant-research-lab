# Q001 · Ringkasan penelitian

[Hasil baseline 2020–2024](phase-3b/README.md) dan [validasi statistik](phase-4/README.md) sudah tersedia. Holdout tetap tertutup. Isi satu laporan per versi, sumber dan tanggal ekstraksi.

## Reproduksi

Cantumkan commit protokol dan kode, versi lingkungan, perintah, seed, batas data JST, hash manifest dan kalender, serta waktu pembukaan holdout.

## Cakupan

Laporkan jumlah tanggal nominal, pemajuan, konflik, menit hilang dan transaksi valid per kelompok, variasi, hari dan tahun. Jelaskan bias seleksi.

## Hasil utama

| Strategi | Periode | N Gotobi / kontrol | Mean G / C (pip) | Δ (CI 95%) | p Holm Δ | p Holm mean G | Kesimpulan |
|---|---|---|---|---|---|---|---|
| A23 | 2020–2024 | 295 / 703 | 5,18 / 0,64 | 4,54 (−0,93 hingga 9,43) | 0,0726 | 0,0164 | G signifikan, Δ belum |
| B15 | 2020–2024 | 342 / 890 | 3,53 / −2,39 | 5,92 (0,27 hingga 11,49) | 0,0567 | 0,0839 | Keduanya belum signifikan |

Lampirkan seluruh 24 variasi, median, win rate, total pip, profit factor, drawdown kumulatif dalam pip dari puncak sebelumnya, losing streak dan ketergantungan pada transaksi ekstrem. Catat MAE/MFE hanya pada rentang intratrade lengkap.

## Sensitivitas dan keputusan

Bandingkan placebo, biaya aktual, biaya impas, periode dan hasil eksploratif. Catat keterbatasan, penyimpangan protokol dan keputusan untuk setiap hipotesis.
