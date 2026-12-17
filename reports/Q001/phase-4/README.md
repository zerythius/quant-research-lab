# Q001 · Validasi statistik in-sample

17 Desember 2026 · USDJPY M1 · 1 Januari 2020 sampai 31 Desember 2024 JST

**A23 dan B15 belum memenuhi kedua syarat pengujian primer.** Pada A23 rata-rata Gotobi positif secara signifikan, namun keunggulan terhadap hari kontrol belum meyakinkan setelah Holm. B15 menunjukkan bukti relatif yang peka terhadap 2022. A03 adalah pembanding eksploratif. Holdout 2025–2026 tetap tertutup. Keputusan ini terbatas pada sampel penelitian, tanpa optimasi parameter.

## 1. Efek kalender

G adalah rata-rata pip Gotobi per transaksi dan C rata-rata kontrol. Δ = G − C. Model baseline memakai pergerakan Bid searah posisi setelah biaya tetap 2 pip. [Phase 3B](../phase-3b/README.md) memisahkan simulasi Bid/Ask dari baseline ini. Data harga, komisi dan biaya tidak diubah untuk pengujian.

| Strategi | N G / C | G | C | Δ | IK 95% Δ | p mentah Δ | p Holm Δ |
|---|---:|---:|---:|---:|---:|---:|---:|
| A23 | 295 / 703 | 5,18 | 0,64 | 4,54 | −0,93 hingga 9,43 | 0,0363 | 0,0726 |
| B15 | 342 / 890 | 3,53 | −2,39 | 5,92 | 0,27 hingga 11,49 | 0,0189 | 0,0567 |
| A03 | 295 / 703 | 1,76 | −1,77 | 3,53 | −0,58 hingga 8,01 | 0,0598 | — |

## 2. Rata-rata Gotobi setelah biaya tetap

| Strategi | G | IK 95% G | p mentah G | p Holm G | Keputusan per strategi |
|---|---:|---:|---:|---:|---|
| A23 | 5,18 | 0,94 hingga 9,08 | 0,0041 | **0,0164** | G lolos, Δ gagal |
| B15 | 3,53 | −1,14 hingga 8,51 | 0,0839 | 0,0839 | Keduanya gagal |
| A03 | 1,76 | −0,97 hingga 4,42 | 0,1032 | — | Tidak signifikan secara eksploratif |

[Protokol v1.0](../../../research/Q001-gotobi/PROTOCOL.md) menetapkan empat uji satu sisi, masing-masing Δ > 0 dan G > 0 untuk A23 dan B15. Untuk mendukung satu strategi, kedua estimasi harus positif dan kedua p terkoreksi Holm harus di bawah 0,05. Hanya satu dari empat hipotesis nol ditolak. Interval persentil 95% berlaku marginal per estimasi. Interval B15 untuk Δ tidak mencakup nol, tetapi koreksi atas empat pengujian membuat p melewati ambang. A03 tidak ditambahkan ke keluarga uji primer.

## 3. Bootstrap dan permutasi

Bootstrap mengambil 20 blok sepanjang tiga bulan dari 60 bulan kalender, dengan pengembalian dan putaran dari Desember 2024 ke Januari 2020. Bulan kosong tetap memiliki slot. Blok yang sama dipakai untuk semua variasi dan kelompok. Setiap transaksi memiliki bobot yang sama di dalam sampel hasil penarikan. Sebanyak 10.000 replikasi memakai NumPy PCG64 dengan seed 20261216. Batas interval adalah persentil 2,5 dan 97,5 dengan interpolasi linear. Nilai p terpusat satu sisi adalah (1 + jumlah replikasi dengan T* − T ≥ T) / 10.001.

Permutasi mengacak label pada tanggal valid per variasi dalam kelompok tahun, bulan dan hari dalam pekan yang sama. Setiap kelompok mempertahankan jumlah Gotobi semula. Nilai p adalah (1 + jumlah Δ acak ≥ Δ observasi) / 10.001. Setiap variasi memulai aliran PCG64 dari seed yang sama. Kelompok yang hanya memiliki satu jenis label dipertahankan.

| Strategi | Strata teramati | Tetap | Bisa diacak | Δ acak ≥ Δ aktual | p permutasi |
|---|---:|---:|---:|---:|---:|
| A23 | 240 | 37 | 203 | 563 | 0,0564 |
| B15 | 300 | 50 | 250 | 135 | 0,0136 |
| A03 | 240 | 37 | 203 | 692 | 0,0693 |

Pada A23 dan A03, 34 strata hanya berisi kontrol dan 3 hanya Gotobi. Pada B15, 47 strata hanya berisi kontrol dan 3 hanya Gotobi. Semua 47 Senin Gotobi dan 183 Senin kontrol gugur dari A23 dan A03 karena pasar tutup pada entry. Tidak ada pengisian observasi. Total 444 kombinasi Gotobi dan 1.631 kontrol yang gugur di Phase 3B tetap dikecualikan.

Permutasi mendukung efek relatif B15 jika label dapat dipertukarkan dalam strata. Hasil ini tidak menguji G > 0 dan tidak menggantikan keputusan primer. Pemeriksaan independen lewat konvolusi distribusi diskret per strata menghasilkan probabilitas ekor sekitar 0,0526 untuk A23, 0,0140 untuk B15 dan 0,0646 untuk A03. Selisih kecil terhadap simulasi berasal dari pengambilan sampel acak.

## 4. Sensitivitas transaksi ekstrem

Tiap skenario mengeluarkan satu transaksi Gotobi dari strategi bersangkutan. Kontrol dan transaksi strategi lain tetap. Seluruh observasi valid dipertahankan pada hasil utama.

| Strategi | Terbaik, pip | G tanpa terbaik | Δ tanpa terbaik | Terburuk, pip | G tanpa terburuk | Δ tanpa terburuk |
|---|---:|---:|---:|---:|---:|---:|
| A23 | 136,1 | 4,74 | 4,10 | −176,9 | 5,80 | 5,16 |
| B15 | 433,6 | 2,27 | 4,66 | −146,4 | 3,97 | 6,36 |
| A03 | 106,9 | 1,40 | 3,17 | −85,1 | 2,05 | 3,82 |

**B15 pada 20 Desember 2022** menyumbang 433,6 dari total 1.207,4 pip atau 35,9%. Tanpa transaksi tersebut, N Gotobi menjadi 341. IK 95% Δ berubah dari [0,27 hingga 11,49] ke [−0,44 hingga 9,66]. Jika keluarga empat uji dihitung kembali sebagai diagnostik, p Holm Δ naik dari 0,0567 menjadi 0,1041 dan p Holm G dari 0,0839 menjadi 0,1488. Nilai p permutasi menjadi 0,0487. Jika seluruh 2022 dikeluarkan dari kedua kelompok, G B15 tinggal 0,60 dan Δ 2,43 pip.

## 5. Stabilitas antarperiode

Setiap sel memuat G / Δ dalam pip. Analisis subperiode bersifat deskriptif dan eksploratif, tanpa memilih tahun atau parameter untuk memperbaiki hasil. Sampel satu tahun hanya memuat empat blok per replikasi.

| Periode | A23 | B15 | A03 |
|---|---:|---:|---:|
| 2020–2021 | 6,75 / 6,98 | −0,32 / −1,49 | 2,47 / 3,47 |
| 2022–2024 | 4,14 / 2,93 | 6,10 / 10,85 | 1,28 / 3,56 |
| 2020 | 6,02 / 8,74 | 0,26 / −2,97 | 1,39 / 4,84 |
| 2021 | 7,47 / 5,19 | −0,89 / 0,02 | 3,56 / 2,09 |
| 2022 | 10,58 / 1,26 | 15,33 / 19,95 | 5,00 / 1,15 |
| 2023 | −3,87 / 2,23 | −4,71 / −0,32 | −2,09 / 6,07 |
| 2024 | 5,36 / 4,70 | 7,84 / 13,06 | 0,74 / 3,07 |

A23 memiliki Δ positif pada kelima tahun, tetapi estimasi subperiode turun dari 6,98 ke 2,93 pip. B15 berbalik dari Δ negatif ke positif, dengan 86,4% total pip baseline Gotobi berasal dari 2022. Pada 2023 seluruh G negatif. Rata-rata kontrol A23 dan A03 lebih rendah lagi, masing-masing −6,09 dan −8,17 pip. Kontrol B15 sebesar −4,39 pip. Semua IK 95% Δ tahun itu mencakup nol. Data ini belum menetapkan penyebab perubahan atau membuktikan pembalikan efek.

## 6. Reproduksi dan data

[Dataset v1.0.0](../v1.0.0/README.md) dan hasil Phase 3B pada [commit 8d976fa](https://github.com/zerythius/quant-research-lab/commit/8d976fa9dbc8afb54e8d5f7544a8e30db99f4459) telah diverifikasi dengan SHA-256. Pengulangan Phase 3B menghasilkan enam keluaran identik. Dua kali validasi menghasilkan berkas identik. Pemeriksaan bobot per transaksi mereproduksi seluruh 10.000 estimasi G dan Δ untuk ketiga strategi fokus. Seluruh 49 tes lulus.

Ekstrak paket v1.0.0 ke incoming/v1 dan paket baseline ke incoming/phase3b. Jalankan dari root repo dengan Python 3.12.16.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python validate_q001.py incoming/v1 incoming/phase3b incoming/phase4
(cd incoming/phase4 && sha256sum -c ../../reports/Q001/phase-4/SHA256SUMS)
```

[Hasil 24 variasi](tests.csv) memuat dua strategi primer dan 22 eksploratif. Kolom supported kosong untuk seluruh pembanding. [Rincian subperiode](subperiods.csv) mencakup interval dan p mentah. [Skenario ekstrem](outliers.csv) serta [pengeluaran tiap tahun](leave_year_out.csv) mencatat sensitivitas. [Manifest](manifest.json) dan [checksum](SHA256SUMS) mengidentifikasi masukan dan keluaran. Paket lengkap memuat strata.csv dan replications.csv. Kolom placebo menggunakan pengacakan terpisah dari penarikan blok bootstrap.
