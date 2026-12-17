# Q001 · Phase 4C · Rezim, kalender dan stabilitas

**Eksploratif · USDJPY M1 · 2020–2024 JST · 17 Desember 2026**

Rata-rata Gotobi ketiga strategi paling tinggi pada rezim volatilitas tinggi selama sampel penuh. Polanya tidak berlaku setiap tahun. Kelemahan 2023 berbeda waktunya untuk tiap strategi dan ketiganya kembali positif pada 2024. [Keputusan statistik Phase 4](../phase-4/README.md) tetap berlaku. Tidak ada optimasi, penyaringan ulang transaksi, perubahan jam atau pembukaan holdout 2025–2026.

## Cara membaca

G adalah rata-rata pip per transaksi Gotobi. C adalah rata-rata kontrol. Δ = G − C. Win G menghitung persentase hasil Gotobi di atas nol termasuk impas dalam penyebut. Acuan utama menggunakan Ask saat membeli dan Bid saat menjual pada pembukaan menit tepat. Spread sudah tercakup, komisi diasumsikan nol, sedangkan slippage dan pendanaan belum dimodelkan. Kolom tetap memakai selisih Bid dikurangi 2 pip. Tidak ada penjumlahan hasil antarstrategi.

## 1. Volatilitas sebelum entry

| Strategi | Rezim | N G / C | G | C | Δ | Win G | G tetap 2 pip |
|---|---:|---:|---:|---:|---:|---:|---:|
| A23 | Rendah | 84 / 187 | 3,49 | −0,32 | 3,81 | 58,33% | 1,97 |
| A23 | Sedang | 84 / 210 | 2,87 | 1,03 | 1,83 | 55,95% | 1,48 |
| A23 | Tinggi | 111 / 260 | 11,05 | 4,63 | 6,42 | 61,26% | 9,75 |
| A23 | Riwayat belum cukup | 16 / 46 | 11,43 | 1,19 | 10,23 | 56,25% | 9,83 |
| B15 | Rendah | 96 / 236 | 0,79 | −0,50 | 1,29 | 55,21% | −0,77 |
| B15 | Sedang | 98 / 271 | 0,62 | −3,16 | 3,78 | 51,02% | −0,87 |
| B15 | Tinggi | 128 / 326 | 13,38 | −1,64 | 15,03 | 58,59% | 12,07 |
| B15 | Riwayat belum cukup | 20 / 57 | −7,32 | 12,53 | −19,84 | 40,00% | −8,91 |
| A03 | Rendah | 84 / 187 | 2,12 | −0,18 | 2,30 | 65,48% | 0,59 |
| A03 | Sedang | 84 / 210 | 2,28 | −0,96 | 3,24 | 59,52% | 0,71 |
| A03 | Tinggi | 111 / 260 | 4,15 | −0,30 | 4,45 | 63,06% | 2,67 |
| A03 | Riwayat belum cukup | 16 / 46 | 8,67 | 1,17 | 7,50 | 56,25% | 7,04 |

Penutupan harian adalah rata-rata bid_close dan ask_close lilin 16.59 JST yang selesai pukul 17.00 JST. Volatilitas merupakan simpangan baku sampel 20 return log harian valid terakhir dikali √252. Return diambil antara dua hari kerja Senin–Jumat berturutan, termasuk Jumat ke Senin. Jika penutupan hari kerja hilang, kedua pasangan yang memerlukannya dilewati tanpa interpolasi.

Batas sepertiga dan dua pertiga memakai kuantil linear maksimal 252 estimasi volatilitas harian sebelumnya, minimal 60, tanpa menyertakan estimasi saat ini. Setiap entry menerima label terakhir yang sudah tersedia secara ketat sebelum entry. Label dihitung dari seri harian, terlepas dari kelompok Gotobi dan kontrol. Ambang berubah mengikuti riwayat, sehingga jumlah transaksi tiap rezim dapat berbeda. Pilihan metodologis ini bersifat eksploratif. Label pertama tersedia 23 April 2020 pukul 17.00 JST. Masa awal tanpa label dipisahkan dan tetap masuk semua hasil kalender dan rolling.

B15 paling berbeda antarrezim. Pada volatilitas rendah dan sedang, rata-rata menjadi negatif dalam model tetap. Pada volatilitas tinggi, transaksi 20 Desember 2022 menyumbang 434,1 pip Bid/Ask. Jika hanya observasi itu dilepas untuk diagnosis, rata-ratanya turun dari 13,38 menjadi 10,07 pip (127 observasi). B15 rezim tinggi menghasilkan −0,12 pip pada 2023 (13), sedangkan A23 dan A03 rezim tinggi menghasilkan −4,27 dan −7,20 pip pada 2024 (22 masing-masing). Hasil agregat belum cukup untuk menetapkan filter.

## 2. Kalender

Setiap sel memuat **N Gotobi / G / Δ**. Tanggal nominal adalah tanggal kalender asli sebelum pemajuan. Tanggal efektif menentukan hari dalam pekan. Untuk reguler, dimajukan dan nominal, C mencakup seluruh kontrol valid pada periode yang sama. Kelompok Jumat, non-Jumat dan hari spesifik memakai kontrol dalam kelompok itu. Kolom weekday_weighted_delta di CSV juga menyamakan komposisi hari kontrol dengan Gotobi bila cakupan memungkinkan.

| Kelompok | A23 | B15 | A03 |
|---|---:|---:|---:|
| Reguler | 195 / 8,49 / 6,47 | 242 / 4,81 / 5,71 | 195 / 4,89 / 5,26 |
| Dimajukan | 100 / 2,88 / 0,87 | 100 / 5,39 / 6,28 | 100 / 0,15 / 0,52 |
| Jumat | 149 / 5,69 / 9,01 | 149 / 5,65 / 6,48 | 149 / 2,57 / 4,67 |
| Selain Jumat | 146 / 7,51 / 4,61 | 193 / 4,46 / 5,36 | 146 / 4,01 / 4,09 |
| Jumat reguler | 49 / 11,42 / 14,74 | 49 / 6,19 / 7,02 | 49 / 7,52 / 9,61 |
| Jumat pemajuan | 100 / 2,88 / 6,21 | 100 / 5,39 / 6,22 | 100 / 0,15 / 2,24 |
| Nominal 5 | 46 / −1,49 / −3,51 | 54 / 5,15 / 6,04 | 46 / −4,43 / −4,06 |
| Nominal 10 | 55 / 8,27 / 6,25 | 60 / −3,11 / −2,21 | 55 / 4,88 / 5,25 |
| Nominal 15 | 52 / 12,09 / 10,07 | 60 / −2,48 / −1,59 | 52 / 8,85 / 9,22 |
| Nominal 20 | 49 / 18,74 / 16,72 | 58 / 13,79 / 14,68 | 49 / 5,93 / 6,30 |
| Nominal 25 | 47 / 7,66 / 5,64 | 56 / 6,28 / 7,18 | 47 / 4,08 / 4,45 |
| Nominal 30 | 46 / −7,59 / −9,60 | 54 / 11,28 / 12,17 | 46 / −0,84 / −0,47 |

Seluruh 100 pemajuan jatuh pada Jumat. Bandingkan 49 Jumat reguler dengan 100 Jumat pemajuan menggunakan 100 Jumat kontrol yang sama. Semua strategi memiliki G lebih tinggi pada Jumat reguler. Pada B15 perbandingan ini berbalik bila seluruh hari reguler digabungkan, sehingga komposisi hari perlu diperhatikan. A23 dan A03 tidak memiliki entry sah untuk 47 Senin Gotobi maupun 183 Senin kontrol. Tanggal nominal 20 B15 turun dari 13,79 menjadi 6,41 pip (57 observasi) bila 20 Desember 2022 dilepas sebagai diagnosis.

## 3. Stabilitas

49 jendela 12 bulan kalender bergerak satu bulan sekali dari akhir Desember 2020 sampai akhir Desember 2024. Semua transaksi berbobot sama. Jendela bertetangga berbagi 11 bulan sehingga hitungan positif bersifat deskriptif, bukan jumlah uji independen.

| Strategi | G positif | Δ positif | Keduanya positif | G terendah, akhir jendela | G tertinggi, akhir jendela |
|---|---:|---:|---:|---|---|
| A23 | 41/49 | 45/49 | 38/49 | −3,46 Feb 2024 | 14,04 Jul 2022 |
| B15 | 40/49 | 40/49 | 35/49 | −3,89 Jan 2024 | 16,65 Des 2022 |
| A03 | 47/49 | 40/49 | 38/49 | −0,89 Nov 2023 | 6,43 Des 2022 |

Posisi pada akhir Desember setiap tahun, **N Gotobi / G / Δ**.

| Kelompok | A23 | B15 | A03 |
|---|---:|---:|---:|
| 2020 | 59 / 7,68 / 8,74 | 68 / 1,89 / −3,02 | 59 / 3,04 / 4,83 |
| 2021 | 59 / 9,20 / 5,24 | 69 / 0,81 / 0,03 | 59 / 5,28 / 2,14 |
| 2022 | 61 / 11,96 / 1,36 | 68 / 16,65 / 19,95 | 61 / 6,43 / 1,32 |
| 2023 | 58 / −2,61 / 2,27 | 69 / −3,48 / −0,47 | 58 / −0,69 / 6,14 |
| 2024 | 58 / 6,38 / 4,66 | 68 / 9,22 / 13,04 | 58 / 2,17 / 3,41 |

G A23 dan A03 pada 2024 lebih rendah daripada 2020. B15 bergerak dari puncak 2022 ke hasil negatif pada 2023 dan pulih sebagian pada 2024. Tidak ada penurunan monoton. Pergeseran akhir 2023 pada B15 juga bertepatan dengan keluarnya transaksi ekstrem Desember 2022 dari jendela.

## 4. Bedah 2023

Semua tabel di bagian ini memakai **N Gotobi / G / Δ**. Kelompok dapat tumpang tindih. Jangan menjumlahkan dampak bulan, hari, pemajuan atau rezim yang memuat transaksi sama.

| Kelompok | A23 | B15 | A03 |
|---|---:|---:|---:|
| Q1 | 14 / 3,55 / 7,81 | 17 / −4,60 / 2,62 | 14 / −10,10 / −1,92 |
| Q2 | 14 / 10,84 / 9,30 | 17 / −17,62 / −13,32 | 14 / 4,64 / 8,07 |
| Q3 | 16 / −12,24 / −14,85 | 18 / 0,65 / −1,77 | 16 / −1,93 / −4,11 |
| Q4 | 14 / −11,22 / 8,20 | 17 / 7,39 / 10,33 | 14 / 4,81 / 22,67 |

| Kelompok | A23 | B15 | A03 |
|---|---:|---:|---:|
| 2023-01 | 5 / 20,26 / 31,26 | 6 / −11,17 / 1,18 | 5 / −2,36 / 13,57 |
| 2023-02 | 4 / 18,68 / 34,80 | 5 / −9,04 / −5,52 | 4 / −10,38 / −1,22 |
| 2023-03 | 5 / −25,26 / −37,28 | 6 / 5,67 / 11,64 | 5 / −17,62 / −17,41 |
| 2023-04 | 5 / −18,72 / −20,56 | 6 / −13,55 / −4,43 | 5 / −6,52 / −3,00 |
| 2023-05 | 4 / 13,68 / 4,37 | 5 / −19,64 / −21,98 | 4 / −7,23 / −9,29 |
| 2023-06 | 5 / 38,14 / 43,41 | 6 / −20,00 / −13,71 | 5 / 25,28 / 33,29 |
| 2023-07 | 5 / −24,06 / −6,91 | 6 / 3,97 / −0,85 | 5 / −4,56 / 7,57 |
| 2023-08 | 6 / −12,00 / −28,97 | 6 / 3,02 / 6,02 | 6 / 3,58 / −4,03 |
| 2023-09 | 5 / −0,72 / −7,07 | 6 / −5,03 / −11,25 | 5 / −5,92 / −15,80 |
| 2023-10 | 5 / −3,72 / 6,13 | 6 / 4,12 / 13,60 | 5 / −3,10 / −8,00 |
| 2023-11 | 4 / −19,05 / −4,32 | 5 / 17,50 / 22,53 | 4 / −3,60 / 10,88 |
| 2023-12 | 5 / −12,46 / 22,53 | 6 / 2,25 / −3,46 | 5 / 19,46 / 65,84 |

| Kelompok | A23 | B15 | A03 |
|---|---:|---:|---:|
| Senin | 0 / — / — | 11 / 15,65 / 21,43 | 0 / — / — |
| Selasa | 9 / 7,03 / 12,73 | 9 / −6,09 / −4,63 | 9 / 1,40 / 7,74 |
| Rabu | 11 / −22,71 / −21,46 | 11 / −8,49 / −0,49 | 11 / 1,31 / −2,19 |
| Kamis | 9 / 26,66 / 38,21 | 9 / −13,92 / −18,81 | 9 / −0,51 / 21,07 |
| Jumat | 29 / −7,07 / −9,98 | 29 / −4,79 / 2,36 | 29 / −2,15 / −3,14 |
| Reguler | 38 / 8,43 / 13,31 | 49 / −3,24 / −0,23 | 38 / 4,74 / 11,58 |
| Dimajukan | 20 / −23,60 / −18,72 | 20 / −4,08 / −1,06 | 20 / −11,02 / −4,18 |
| Jumat reguler | 9 / 29,67 / 26,76 | 9 / −6,38 / 0,77 | 9 / 17,54 / 16,56 |
| Jumat pemajuan | 20 / −23,60 / −26,51 | 20 / −4,08 / 3,07 | 20 / −11,02 / −12,00 |
| Nominal 5 | 9 / 3,34 / 8,22 | 10 / −4,34 / −1,33 | 9 / −14,71 / −7,88 |
| Nominal 10 | 10 / −7,39 / −2,51 | 12 / −25,34 / −22,33 | 10 / 1,24 / 8,07 |
| Nominal 15 | 11 / 10,85 / 15,72 | 12 / −6,64 / −3,63 | 11 / 12,71 / 19,54 |
| Nominal 20 | 9 / 3,08 / 7,96 | 12 / 18,96 / 21,97 | 9 / −5,60 / 1,23 |
| Nominal 25 | 10 / 0,58 / 5,46 | 12 / −2,51 / 0,51 | 10 / −2,67 / 4,16 |
| Nominal 30 | 9 / −28,94 / −24,07 | 11 / −0,95 / 2,06 | 9 / 1,92 / 8,75 |

| Kelompok | A23 | B15 | A03 |
|---|---:|---:|---:|
| Rendah | 31 / −0,16 / 0,81 | 36 / −5,38 / −5,57 | 31 / 2,91 / 3,64 |
| Sedang | 16 / −31,73 / −34,95 | 20 / −2,26 / 7,68 | 16 / −17,40 / −14,51 |
| Tinggi | 11 / 32,85 / 60,72 | 13 / −0,12 / 0,42 | 11 / 13,48 / 42,72 |

- A23 kehilangan 353,0 pip pada Juli–Desember (30 transaksi), setelah +201,5 pip pada semester pertama. Rabu menyumbang −249,8 pip dari 11 transaksi. Dua puluh tanggal pemajuan menghasilkan −471,9 pip. Delapan di antaranya berada di rezim sedang dengan total −368,5 pip. Pada 8 Desember, pemajuan dari 10 Desember, satu transaksi menghasilkan −175,6 pip. Tanpa hasil terburuk itu, G setahun menjadi +0,42 pip.
- B15 kehilangan 299,5 pip pada kuartal kedua (17 transaksi). Juni rata-rata −20,00 pip (6). Rezim rendah menyumbang −193,6 pip (36) dari total tahunan −240,3 pip. Hari Kamis rata-rata −13,92 pip (9), sedangkan Jumat lebih negatif secara kumulatif karena jumlah transaksi lebih besar. Tanggal nominal 10 menghasilkan −304,1 pip (12). Tanpa transaksi terburuk pada 15 Juni, G setahun tetap −2,13 pip.
- A03 kehilangan 141,4 pip pada Q1 (14 transaksi), termasuk −88,1 pada Maret (5). Seluruh Jumat menyumbang −62,4 pip (29). Delapan pemajuan di rezim sedang menghasilkan −182,6 pip. Tanpa transaksi terburuk 18 Agustus, G setahun berubah menjadi +0,51 pip.

Pada 2023, A23 dan A03 masih memiliki Δ positif meskipun G negatif. Sensitivitas terhadap komposisi hari terlihat pada A23, yang berubah dari Δ +2,27 menjadi −1,15 pip saat kontrol diberi bobot sesuai komposisi hari Gotobi. B15 berubah dari −0,47 menjadi +1,27 pip. Ini diagnostik terpisah dari definisi utama. Angka bulanan hanya memiliki 4–6 observasi, sehingga analisis tersebut tidak mengidentifikasi sebab ekonomi.

## 5. Reproduksi

[Snapshot v1.0.0](../v1.0.0/README.md) dan [hasil Phase 3B](../phase-3b/README.md) sudah dicocokkan dengan SHA-256. Pengulangan baseline dan dua validasi menghasilkan file identik. Semua 62 tes lulus. SQL independen mereproduksi label dan waktu informasi untuk 3.228 observasi serta ukuran utama pada 1.200 baris tabel rezim, kalender, periode, bulanan, kuartalan dan rolling.

Ekstrak kedua paket ke incoming/v1 dan incoming/phase3b. Dari root repo jalankan perintah berikut ke folder keluaran baru.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests
python regime_q001.py incoming/v1 incoming/phase3b incoming/phase4c
(cd incoming/phase4c && sha256sum -c ../../reports/Q001/phase-4c/SHA256SUMS)
```

[Rezim](regime.csv), [kalender](calendar_full_period.csv), [rolling](rolling_bid_ask.csv), [periode](periods.csv), [manifest](manifest.json) dan [checksum](SHA256SUMS) tersedia di repo. Paket lengkap memuat kedua model, seluruh baris kalender dan rolling, rincian tahun menurut rezim, bulan, kuartal, estimasi harian dan waktu informasi tiap observasi. Kolom kosong berarti tidak ada estimasi yang sah.
