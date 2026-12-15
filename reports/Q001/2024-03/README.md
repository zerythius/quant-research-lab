# Q001 · Pilot USDJPY M1, 1–31 Maret 2024 JST

**30.560 dari 30.660 menit sesi lolos (99,674%).** Semua 100 menit yang tersaring memiliki volume nol pada Bid dan Ask. Tidak ada pengisian harga. Seluruh fixing Gotobi tersedia. Gunakan pemeriksaan tambahan untuk analisis intratrade.

## Akuisisi dan validasi

[Run awal](https://github.com/zerythius/quant-research-lab/actions/runs/49618002296) berhenti karena gangguan jaringan lalu HTTP 503. [Run lanjutan](https://github.com/zerythius/quant-research-lab/actions/runs/49619586774) memakai kembali satu file Bid 29 Februari UTC, memakai koneksi TLS berulang dan menyelesaikan unduhan setelah satu timeout. Tidak ada 429 pada pengambilan aktual di run lanjutan. Artefak 16917448194 berisi 54 arsip BI5 dan 27 partisi Parquet. SHA-256 ZIP sebelum ekstraksi:

```text
8819cf632bcf0c5e0bccf778917c9c8a0a758daf0dae76c8391ae21ad86b7207
```

Audit hanya mencakup 29 Februari 15.00 UTC sampai 31 Maret 15.00 UTC eksklusif. Hash setiap BI5 dan Parquet diperiksa terhadap manifest. Semua OHLC Parquet yang lolos cocok dengan nilai mentah dibagi 1.000. Spread open = (Ask − Bid) / 0,01 JPY per pip. Rebuild offline menghasilkan tabel per jam, gap dan Gotobi yang sama.

[Jadwal Dukascopy](https://www.dukascopy.com/swiss/english/forex/forex-trading-accounts/link/) dan [perubahan DST 10 Maret](https://www.dukascopy.com/swiss/english/about/ournews/daylight-saving-time-2024-in-the-us/) menentukan sesi Minggu 17.00 sampai Jumat 17.00 New York, batas akhir eksklusif. Dari 44.640 menit kalender, 13.980 berada di luar sesi. Di antaranya 6.780 berupa pasangan volume nol dan 7.200 berasal dari Sabtu UTC yang dilewati. Keduanya dikeluarkan dari penyebut frekuensi nol. Dalam sesi ada 100/30.660 menit nol (0,326%), seluruhnya pada kedua sisi. [Daftar semua gap](gaps.csv).

## Distribusi spread open

Satuan pip. Median keseluruhan 0,5, mean 0,6958, P95 1,6 dan P99 4,4. Maksimum 25,5 pada 11 Maret 06.04 JST. Jam 06 dan 07 JST mencakup 78% menit nol. Setiap menit valid memiliki bobot sama. Persentil memakai interpolasi linear. Kolom nol menghitung menit volume nol selama sesi. WIB dua jam lebih awal, termasuk hari sebelumnya pada jam 00 dan 01 JST. [CSV](hourly.csv).

| JST | WIB | Valid | Mean | Median | P95 | P99 | Maks | Nol |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 00 | 22 | 1320 | 0,512 | 0,5 | 0,900 | 1,681 | 4,4 | 0 |
| 01 | 23 | 1320 | 0,583 | 0,5 | 0,800 | 3,781 | 6,3 | 0 |
| 02 | 00 | 1319 | 0,623 | 0,5 | 1,000 | 3,700 | 7,4 | 1 |
| 03 | 01 | 1319 | 0,545 | 0,5 | 0,900 | 2,756 | 5,0 | 1 |
| 04 | 02 | 1314 | 0,585 | 0,5 | 0,900 | 3,374 | 3,9 | 6 |
| 05 | 03 | 1312 | 0,768 | 0,5 | 1,345 | 6,600 | 10,3 | 8 |
| 06 | 04 | 1266 | 2,586 | 1,9 | 8,300 | 13,735 | 25,5 | 54 |
| 07 | 05 | 1236 | 1,520 | 1,0 | 3,825 | 7,730 | 16,4 | 24 |
| 08 | 06 | 1258 | 0,687 | 0,7 | 1,100 | 1,443 | 2,7 | 2 |
| 09 | 07 | 1260 | 0,568 | 0,6 | 0,900 | 1,000 | 1,2 | 0 |
| 10 | 08 | 1260 | 0,534 | 0,5 | 0,800 | 1,000 | 2,1 | 0 |
| 11 | 09 | 1259 | 0,571 | 0,6 | 0,900 | 1,400 | 4,1 | 1 |
| 12 | 10 | 1259 | 0,602 | 0,6 | 1,100 | 1,600 | 2,2 | 1 |
| 13 | 11 | 1260 | 0,555 | 0,5 | 0,900 | 1,200 | 2,6 | 0 |
| 14 | 12 | 1260 | 0,547 | 0,5 | 0,800 | 1,100 | 1,5 | 0 |
| 15 | 13 | 1260 | 0,555 | 0,6 | 0,900 | 1,200 | 1,8 | 0 |
| 16 | 14 | 1260 | 0,546 | 0,5 | 0,900 | 1,600 | 3,0 | 0 |
| 17 | 15 | 1260 | 0,522 | 0,5 | 0,900 | 1,100 | 1,5 | 0 |
| 18 | 16 | 1259 | 0,521 | 0,5 | 0,900 | 1,500 | 2,0 | 1 |
| 19 | 17 | 1260 | 0,523 | 0,5 | 0,900 | 1,541 | 4,0 | 0 |
| 20 | 18 | 1260 | 0,546 | 0,5 | 0,900 | 2,300 | 3,7 | 0 |
| 21 | 19 | 1260 | 0,600 | 0,5 | 1,000 | 3,900 | 11,4 | 0 |
| 22 | 20 | 1260 | 0,599 | 0,5 | 1,000 | 3,800 | 7,5 | 0 |
| 23 | 21 | 1259 | 0,533 | 0,5 | 0,900 | 1,642 | 4,4 | 1 |

## Kelengkapan Gotobi

[Kalender 2024 Jepang](https://www.jica.go.jp/Resource/english/our_work/types_of_assistance/tech/acceptance/training/c8h0vm0000011i07-att/guide_2024_en.pdf#page=55) mencatat libur 20 Maret, Rabu. Protokol Kobe mengabaikannya. Tanggal 10 dan 30 maju ke Jumat sebelumnya. Tabel menyatakan ketersediaan kedua ujung transaksi. Angka dalam kurung adalah jumlah menit sesi tersaring sepanjang interval inklusif untuk pasangan yang tersedia.

| Nominal | Efektif | Spread 09.55 JST | A23 | A03 | B15 |
|---:|---:|---:|---|---|---|
| 5 | 5 | 0,5 | Ya (1) | Ya (1) | Ya (1) |
| 10 | 8 | 0,5 | Ya (4) | Ya (4) | Ya (0) |
| 15 | 15 | 0,8 | Ya (4) | Ya (4) | Ya (0) |
| 25 | 25 | 0,9 | Tutup | Tutup | Ya (0) |
| 30 | 29 | 0,6 | Ya (2) | Ya (1) | Ya (0) |

[Dari 120 kombinasi](gotobi.csv), 111 memiliki kedua ujung valid dan 56 memiliki seluruh menit lengkap. Pada 25 Maret, A22 dan A23 malam sebelumnya serta A00–A05 jatuh di luar sesi. A06 tepat saat buka tersaring karena volume nol. Jangan mengganti jam masuk. Jangan hitung MAE/MFE lengkap untuk interval dengan gap. Tidak ada return yang dihitung.

## Estimasi kapasitas

[Ringkasan mesin](summary.json). Run lanjutan memerlukan 375,4 detik untuk tahap pengumpulan, termasuk satu retry dan satu file cache. Dua upaya gagal sebelumnya memakan sekitar 5 menit tambahan pada tahap pengumpulan. Proyeksi linear mengasumsikan karakteristik Maret berulang, tanpa setup runner, antrean, gangguan panjang atau duplikasi antar-batch. Untuk 30 Desember 2019 UTC (buffer) hingga 31 Desember 2026 UTC ada 2.194 hari selain Sabtu atau 4.388 file. Faktor skala 2.194 / 27.

| Ukuran | Pilot | Proyeksi |
|---|---:|---:|
| Waktu pengumpulan | 6 menit 15 detik | 8,47 jam |
| BI5 | 555.302 B | 43,0 MiB |
| Parquet | 496.695 B | 38,5 MiB |
| Metadata, manifest dan log | 452.661 B | 35,1 MiB |
| Total hasil ekstraksi | 1.504.658 B | 116,6 MiB |
| ZIP terpisah | 1.109.432 B | 86,0 MiB |

Jeda 5 detik saja memerlukan 6,09 jam untuk 4.388 permintaan. Bagi per tahun karena timeout workflow 330 menit. Cadangan operasional 12–15 jam dan 300 MiB untuk ZIP serta hasil ekstraksi adalah skenario perencanaan. Jika terjadi pembatasan akses, waktu bisa lebih panjang. Rentang penuh mencakup hari 2026 yang belum selesai pada saat audit.

## Reproduksi

Ekstrak raw/ dan processed/ dari ZIP ke data/ lalu jalankan perintah berikut dari root. Jalankan audit sebelum rebuild agar durasi asli tetap tersedia. Gunakan salinan terpisah untuk rebuild.

```sh
python -m pip install -r requirements.txt
python audit_march.py --root data --out reports/Q001/2024-03
```

Script khusus Maret 2024. Hanya ringkasan yang disimpan di Git. Untuk akuisisi ulang gunakan workflow manual BI5 dengan rentang yang sama. Opsi CLI --reuse-connection memerlukan jaringan langsung dengan TLS, sementara transport default mempertahankan pengaturan proxy sistem.
