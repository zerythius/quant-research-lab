# Q001 · Phase 4B · Ketahanan eksekusi

**Eksploratif · 17 Desember 2026 · USDJPY M1 · 2020–2024 JST**

Ketika entry dan exit terlambat 10 menit dengan tambahan biaya 3 pip, rata-rata Gotobi setelah spread kuotasi menjadi +1,56 pip untuk A23, −0,85 untuk B15 dan −2,81 untuk A03. Seluruh skenario diuji tanpa pemilihan jam baru. [Keputusan inferensi Phase 4](../phase-4/README.md) tetap berlaku. Tidak ada pengujian atas holdout 2025–2026.

## Acuan dan sampel

[Dataset v1.0.0](../v1.0.0/README.md) dan [baseline Phase 3B](../phase-3b/README.md) diperiksa dengan SHA-256. Model tetap memakai Bid dengan pengurangan 2 pip. Simulasi kuotasi memakai Ask beli dan Bid jual pada open M1, tanpa pengurangan spread kedua. A23 masuk pukul 23.00 sehari sebelumnya, A03 masuk pukul 03.00 dan keduanya keluar pukul 09.55. B15 masuk pukul 09.55 dan keluar pukul 15.00. Waktu dalam JST.

| Strategi | N Gotobi / kontrol | G / Δ model tetap | G / Δ Bid/Ask | G / Δ model tetap +10 menit di kedua sisi |
|---|---:|---:|---:|---:|
| A23 | 295 / 703 | 5,18 / 4,54 | 6,59 / 4,57 | 3,02 / 4,24 |
| B15 | 342 / 890 | 3,53 / 5,92 | 4,98 / 5,88 | 0,75 / 3,80 |
| A03 | 295 / 703 | 1,76 / 3,53 | 3,28 / 3,65 | −1,35 / 1,30 |

N merujuk pada jam asli. G adalah rata-rata Gotobi per transaksi dan Δ adalah G dikurangi rata-rata kontrol. Setiap variasi diperiksa terpisah. Tidak ada penggabungan posisi. Jadwal dibentuk sebelum harga dibaca. Tidak ada pengisian harga atau pergeseran ke menit terdekat. Transaksi dengan exit hilang tercatat sebagai dibuka tanpa hasil buatan.

## Sensitivitas waktu · eksploratif

Setiap sel menunjukkan **G / Δ** dalam pip berdasarkan Bid/Ask tanpa biaya tambahan. Pergeseran negatif menyimulasikan jam lebih awal yang ditetapkan sejak awal. Pergeseran positif menyimulasikan keterlambatan. Setiap baris hanya memakai tanggal yang valid pada skenario tersebut dan jadwal asli untuk strategi dan kelompok yang sama.

| Entry / exit (menit) | A23 | B15 | A03 |
|---|---:|---:|---:|
| 0 / 0 | 6,59 / 4,57 | 4,98 / 5,88 | 3,28 / 3,65 |
| −10 / 0 | 7,34 / 4,57 | 4,54 / 7,07 | 3,83 / 3,81 |
| 0 / −10 | 6,14 / 6,03 | 5,02 / 5,81 | 2,84 / 5,11 |
| −10 / −10 | 6,89 / 6,03 | 4,59 / 7,01 | 3,37 / 5,26 |
| −5 / 0 | 7,05 / 4,75 | 4,20 / 6,50 | 3,47 / 3,60 |
| 0 / −5 | 5,88 / 5,39 | 4,91 / 5,79 | 2,58 / 4,47 |
| −5 / −5 | 6,34 / 5,57 | 4,13 / 6,42 | 2,79 / 4,44 |
| −2 / 0 | 7,18 / 5,05 | 4,69 / 6,47 | 3,30 / 3,58 |
| 0 / −2 | 6,42 / 5,27 | 5,10 / 5,97 | 3,12 / 4,36 |
| −2 / −2 | 7,02 / 5,75 | 4,82 / 6,58 | 3,13 / 4,27 |
| −1 / 0 | 6,76 / 4,69 | 4,81 / 6,29 | 3,45 / 3,65 |
| 0 / −1 | 6,52 / 5,13 | 5,14 / 6,01 | 3,22 / 4,21 |
| −1 / −1 | 6,69 / 5,24 | 4,97 / 6,42 | 3,40 / 4,23 |
| +1 / 0 | 7,73 / 6,10 | 3,70 / 4,99 | 3,28 / 3,37 |
| 0 / +1 | 5,09 / 3,55 | 5,35 / 5,86 | 1,79 / 2,61 |
| +1 / +1 | 6,24 / 5,09 | 4,08 / 4,97 | 1,78 / 2,33 |
| +2 / 0 | 7,81 / 6,10 | 3,60 / 5,07 | 3,34 / 3,45 |
| 0 / +2 | 5,05 / 3,63 | 5,32 / 5,82 | 1,74 / 2,71 |
| +2 / +2 | 6,27 / 5,16 | 3,93 / 5,00 | 1,80 / 2,51 |
| +5 / 0 | 8,10 / 6,45 | 3,06 / 4,77 | 3,10 / 2,95 |
| 0 / +5 | 4,45 / 3,34 | 5,43 / 5,93 | 1,15 / 2,39 |
| +5 / +5 | 5,96 / 5,22 | 3,51 / 4,82 | 0,97 / 1,71 |
| +10 / 0 | 7,51 / 5,99 | 2,05 / 4,18 | 3,12 / 3,04 |
| 0 / +10 | 3,64 / 2,83 | 5,08 / 5,40 | 0,34 / 1,91 |
| +10 / +10 | 4,56 / 4,25 | 2,15 / 3,70 | 0,19 / 1,32 |

Perubahan terbesar yang relevan untuk fixing terjadi saat hanya sisi pukul 09.55 yang terlambat 10 menit. G turun 2,95 pip untuk A23 dan A03 serta 2,93 pip untuk B15. Pergeseran dua sisi dapat menyamarkan dampak ini. Sebagai contoh, menunda entry A23 saja selama 5 menit menaikkan G sebesar 1,51 pip, sementara menunda exit saja menurunkannya 2,13 pip. Ketika keduanya digeser, penurunan bersih menjadi 0,63 pip. Hasil ini tidak digunakan untuk mengganti aturan.

Maksimal 2 tanggal Gotobi dan 4 tanggal kontrol per skenario hilang dibanding jadwal asli. Pada +10 menit di kedua sisi, N Gotobi / kontrol menjadi 295 / 703 untuk A23, 342 / 889 untuk B15 dan 294 / 700 untuk A03. Kolom g_change dan delta_change mengukur perubahan terhadap acuan pada tanggal berpasangan. Selisih dua angka tabel yang dibulatkan bisa berbeda karena jumlah tanggal berubah.

### Pemeriksaan dengan sampel konstan di semua 25 skenario

| Strategi | N Gotobi / kontrol | G / Δ asli | G / Δ keduanya +10 |
|---|---:|---:|---:|
| A23 | 295 / 701 | 6,59 / 4,57 | 4,56 / 4,22 |
| B15 | 341 / 887 | 5,07 / 5,94 | 2,22 / 3,71 |
| A03 | 290 / 691 | 3,15 / 3,58 | 0,09 / 1,23 |

Pola pelemahan tetap terlihat pada kelompok tanggal yang sama di seluruh skenario. Seleksi ini hanya dipakai sebagai diagnostik setelah replay.

## Biaya transaksi · eksploratif

Pada jadwal asli, setiap sel menunjukkan **G dalam pip / win rate (%) / profit factor**. Biaya tambahan mencakup total komisi dan slippage hipotetis per transaksi pulang-pergi, di luar spread kuotasi. Satu transaksi impas tetap masuk penyebut win rate. Profit factor adalah jumlah hasil positif dibagi nilai absolut jumlah hasil negatif. Drawdown kumulatif dari hasil transaksi tertutup tersedia dalam CSV.

| Pip tambahan | A23 | B15 | A03 |
|---|---:|---:|---:|
| 0,0 | 6,59 / 58,64 / 1,55 | 4,98 / 54,39 / 1,62 | 3,28 / 62,37 / 1,45 |
| 0,5 | 6,09 / 58,31 / 1,50 | 4,48 / 53,51 / 1,54 | 2,78 / 61,02 / 1,37 |
| 1,0 | 5,59 / 57,97 / 1,45 | 3,98 / 53,22 / 1,47 | 2,28 / 60,00 / 1,30 |
| 1,5 | 5,09 / 56,95 / 1,41 | 3,48 / 51,46 / 1,40 | 1,78 / 57,97 / 1,23 |
| 2,0 | 4,59 / 56,27 / 1,36 | 2,98 / 50,00 / 1,33 | 1,28 / 55,93 / 1,16 |
| 2,5 | 4,09 / 55,59 / 1,32 | 2,48 / 49,42 / 1,27 | 0,78 / 54,92 / 1,09 |
| 3,0 | 3,59 / 54,92 / 1,27 | 1,98 / 48,83 / 1,21 | 0,28 / 54,24 / 1,03 |
| 3,5 | 3,09 / 54,24 / 1,23 | 1,48 / 47,37 / 1,15 | −0,22 / 51,86 / 0,98 |
| 4,0 | 2,59 / 53,22 / 1,19 | 0,98 / 46,49 / 1,10 | −0,72 / 50,85 / 0,92 |
| 4,5 | 2,09 / 53,22 / 1,15 | 0,48 / 44,74 / 1,05 | −1,22 / 49,49 / 0,87 |
| 5,0 | 1,59 / 52,88 / 1,11 | −0,02 / 42,69 / 1,00 | −1,72 / 47,80 / 0,82 |
| 5,5 | 1,09 / 52,54 / 1,08 | −0,52 / 40,94 / 0,95 | −2,22 / 46,44 / 0,77 |
| 6,0 | 0,59 / 52,54 / 1,04 | −1,02 / 39,47 / 0,91 | −2,72 / 45,08 / 0,73 |
| 6,5 | 0,09 / 51,86 / 1,01 | −1,52 / 38,60 / 0,87 | −3,22 / 44,41 / 0,69 |
| 7,0 | −0,41 / 51,53 / 0,97 | −2,02 / 37,43 / 0,83 | −3,72 / 42,37 / 0,65 |
| 7,5 | −0,91 / 49,49 / 0,94 | −2,52 / 36,55 / 0,79 | −4,22 / 40,00 / 0,61 |
| 8,0 | −1,41 / 49,15 / 0,91 | −3,02 / 35,67 / 0,76 | −4,72 / 37,63 / 0,58 |

| Strategi | Biaya tambahan impas, pip | Win rate impas | Profit factor impas | Impas saat keduanya +10 menit, pip |
|---|---:|---:|---:|---:|
| A23 | 6,5892 | 51,86% | 1,00 | 4,5607 |
| B15 | 4,9792 | 42,69% | 1,00 | 2,1480 |
| A03 | 3,2841 | 53,56% | 1,00 | 0,1929 |

Biaya impas adalah rata-rata Gotobi setelah spread, sebelum biaya tambahan. Nilainya dihitung dari pecahan eksak. Nilai pada tabel dibulatkan. Ketika kedua kelompok dibebani tambahan konstan k per transaksi, Δ tetap karena (G − k) − (C − k) = G − C. Δ positif dapat terjadi bersama G negatif. Biaya asimetris atau slippage yang bergantung pada kondisi pasar dapat mengubah Δ. Simulasi ini tidak mencakup pendanaan atau jaminan eksekusi riil.

## Audit dan reproduksi

54 tes lulus. Hasil 25 jadwal × 3 strategi × 1.232 tanggal mencakup 92.400 kombinasi, dengan 80.638 hasil valid dan 11.762 eksklusi. Sejumlah 11.500 terjadi saat pasar tutup, 246 karena volume entry nol dan 16 karena volume exit nol. Angka ini menghitung observasi yang berulang di beberapa skenario. Kedua run menghasilkan checksum identik. Perhitungan independen melalui SQL dan NumPy cocok untuk 450 baris waktu dan 4.050 baris biaya.

Ekstrak snapshot dan paket Phase 3B ke folder masing-masing. Jalankan dari root repo ke direktori baru.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests
python stress_q001.py incoming/v1 incoming/phase3b incoming/p4b
(cd incoming/p4b && sha256sum -c ../../reports/Q001/phase-4b/SHA256SUMS)
```

[Hasil waktu berpasangan](paired.csv), [biaya pada jam asli](baseline_costs.csv), [manifest](manifest.json) dan [checksum](SHA256SUMS) dapat diperiksa di repo. Paket lengkap memuat timing.csv untuk kedua model, costs.csv untuk gabungan waktu dan biaya serta exclusions.csv untuk alasan eksklusi. Nilai paired memakai tanggal berpasangan, common memakai tanggal yang tersedia pada semua skenario dan available memakai semua tanggal valid per skenario. Awalan g dan c menunjukkan Gotobi dan kontrol. Offset waktu dalam menit dan biaya dalam pip.
