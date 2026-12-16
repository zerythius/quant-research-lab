# Q001 · Phase 3B · Baseline 2020–2024

Eksperimen deskriptif 16 Desember 2026, terbatas pada data in-sample. [Kode sebelum eksperimen](https://github.com/zerythius/quant-research-lab/commit/bbd5959a98d9999b9610c5c634458cbeacd03b63) memakai [protokol v1.0](../../../research/Q001-gotobi/PROTOCOL.md) dan [dataset v1.0.0](../v1.0.0/README.md). Holdout 2025–2026 belum dibuka. Tidak ada uji signifikansi atau pemilihan variasi terbaik pada tahap ini.

## Rata-rata pip per transaksi

Δ merupakan rata-rata Gotobi dikurangi rata-rata kontrol. Pembulatan dilakukan setelah perhitungan. Kolom Bid/Ask memakai spread pada kuotasi open dan asumsi komisi 0 pip. Tarif broker, pendanaan, slippage dan latensi belum tersedia.

| Strategi | N Gotobi / kontrol | Baseline Gotobi | Baseline kontrol | Δ baseline | Bid/Ask Gotobi | Bid/Ask kontrol | Δ Bid/Ask |
|---|---:|---:|---:|---:|---:|---:|---:|
| A23 primer | 295 / 703 | 5,18 | 0,64 | 4,54 | 6,59 | 2,02 | 4,57 |
| B15 primer | 342 / 890 | 3,53 | −2,39 | 5,92 | 4,98 | −0,90 | 5,88 |
| A03 pembanding | 295 / 703 | 1,76 | −1,77 | 3,53 | 3,28 | −0,37 | 3,65 |

[Hasil lengkap 24 variasi](comparison.csv) meliputi dua model. Setiap variasi berdiri sendiri, satu unit USD per tanggal dan variasi. Jangan menjumlahkan hasil antarkolom atau antarvariasi sebagai portofolio.

### Stabilitas baseline Gotobi

| Periode JST | A23 | B15 | A03 |
|---|---:|---:|---:|
| 2020 | 6,02 | 0,26 | 1,39 |
| 2021 | 7,47 | −0,89 | 3,56 |
| 2022 | 10,58 | 15,33 | 5,00 |
| 2023 | −3,87 | −4,71 | −2,09 |
| 2024 | 5,36 | 7,84 | 0,74 |
| 2020–2021 | 6,75 | −0,32 | 2,47 |
| 2022–2024 | 4,14 | 6,10 | 1,28 |

Tahun 2022 menyumbang 1.042,7 dari 1.207,4 pip kumulatif B15 (86,4%). Satu transaksi pada 20 Desember 2022 menghasilkan 433,6 pip. Bila transaksi terbesar dihapus untuk melihat sensitivitas, rata-rata B15 turun dari 3,53 ke 2,27 pip. Untuk A23, rata-rata turun dari 5,18 ke 4,74 pip. Hasil resmi mempertahankan semua observasi valid. Kedua strategi primer negatif selama 2023, termasuk setelah memakai spread kuotasi.

## Kalender, eksekusi dan eksklusi

- Kalender ditetapkan sebelum membaca harga. Dari 355 tanggal nominal, 242 reguler dan 100 pemajuan sah membentuk 342 event. Ada 6 hari libur langsung dan 7 konflik Jumat. Kelompok kontrol memuat 890 hari kerja Jepang lain. Fixing tersedia untuk seluruh event pada 09.55 JST.
- A23 long dari hari kalender sebelumnya pukul 23.00, A03 long dari hari yang sama pukul 03.00. Keduanya keluar pada fixing. B15 short dari fixing sampai pukul 15.00. Semua jam menggunakan JST.
- Baseline menghitung pergerakan Bid searah posisi dibagi 0,01 lalu mengurangi 2 pip. Model Bid/Ask membeli pada Ask dan menjual pada Bid. Long menanggung spread masuk relatif terhadap Bid, short menanggung spread keluar. Komisi pulang-pergi dipotong satu kali. Tidak ada pengurangan tambahan 2 pip pada model ini.
- Skenario tambahan 0 / 0,5 / 1 / 2 / 3 pip per transaksi dikenakan setelah komisi model Bid/Ask. Pada tambahan 3 pip, rata-rata Gotobi menjadi 3,59 untuk A23, 1,98 untuk B15 dan 0,28 untuk A03. Harga open M1 pada dua sisi tidak menjamin kuotasi simultan atau harga eksekusi riil.
- Mesin memakai urutan waktu dan pencocokan menit persis. Hanya kolom open yang masuk ke simulasi. Audit membandingkan seluruh 8.208 jendela dengan berkas beku. Mesin tidak menerima hasil kelayakan saat membuka posisi. Tidak ada pengisian, pergeseran waktu atau substitusi Jumat.
- Sebanyak 7.764 dari 8.208 kombinasi Gotobi dan 19.729 dari 21.360 kontrol valid. Di Gotobi, 392 entry jatuh saat pasar tutup, 33 entry dan 19 exit bervolume nol. Pada kontrol, jumlahnya masing-masing 1.528, 101 dan 2. Klasifikasi volume nol didasarkan pada audit v1.0.0 yang membuktikan tidak ada menit sesi lain yang hilang. Kelayakan hanya mensyaratkan kedua ujung jendela.
- Semua 47 Senin Gotobi serta 183 Senin kontrol gugur untuk A23 dan A03 akibat sesi tutup, sementara B15 memuat semuanya. Hasil long tidak mewakili hari Senin. Posisi dengan exit hilang tetap tercatat sebagai dibuka, tanpa hasil buatan. Estimasi berbasis pasangan lengkap dapat mengandung bias seleksi.
- Win rate memakai hasil positif dibagi semua transaksi valid termasuk impas. Drawdown dihitung dari puncak kumulatif pip transaksi yang telah ditutup dengan nilai awal nol. Tidak ada estimasi intratrade atau leverage.

## Reproduksi

Dari root repo, ekstrak ZIP riset ke incoming/v1. Gunakan Python 3.12.16 dan DuckDB 1.4.4. Eksperimen ini deterministik tanpa seed.

```sh
python -m pip install -r requirements.txt
python backtest_q001.py incoming/v1 incoming/phase3b --commission-pips 0
(cd incoming/phase3b && sha256sum -c ../../reports/Q001/phase-3b/SHA256SUMS)
```

CLI menjalankan seluruh tes sebelum membaca snapshot. Gunakan folder baru untuk setiap run. Untuk tarif komisi lain, ubah parameter dalam pip pulang-pergi. Biaya tetap protokol tidak berubah. Gunakan checksum internal output untuk skenario berbeda.

Sebanyak 16 tes sintetis baru dan 27 tes lama lulus. Dua run menghasilkan file identik. Perhitungan SQL terpisah dari kalender dan Parquet cocok untuk 27.493 pasangan valid dan 2.075 eksklusi. [Manifest](manifest.json) memuat hash kode, kalender, konfigurasi dan dataset. [Checksum](SHA256SUMS) berlaku untuk enam file keluaran mesin.

Paket hasil privat memuat trades.csv dengan harga dan hasil per transaksi, exclusions.csv dengan status tiap ujung, coverage.csv menurut bulan, tahun dan hari, summary.csv menurut periode, costs.csv untuk biaya tambahan, serta manifest dan checksum. Dalam output, baseline adalah model tetap dan net adalah model Bid/Ask setelah komisi yang diasumsikan. Kolom mean_quote_spread_pips menunjukkan spread kuotasi pada sisi beli untuk perbandingan di kedua model. Berkas comparison_periods.csv menambahkan selisih rata-rata antargrup.

Uji bootstrap blok, koreksi Holm dan placebo belum dilakukan. Keputusan atas hipotesis menunggu tahap inferensi sesuai protokol.
