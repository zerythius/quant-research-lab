# Q001 · Audit eksplorasi dan risiko seleksi

**Phase 4D · 17 Desember 2026 · Hanya 2020–2024 JST**

Audit ini mencatat peluang seleksi yang sudah tercipta. [EXPOSURE.csv](EXPOSURE.csv) menghitung hasil yang tersedia pada arsip beku. Jumlah klik, inspeksi manual, ide yang dibuang dan banyaknya uji independen tidak dapat direkonstruksi. Angka di bawah tidak boleh dipakai sebagai estimasi jumlah uji independen atau sebagai alasan mengoreksi ulang hasil lama sampai lolos.

## 1. Inventaris yang dapat diverifikasi

| Tahap | Ruang analisis | Jumlah yang tercatat | Interpretasi |
|---|---|---:|---|
| 3B | 12 jam A + 12 jam B pada 342 event | 8.208 kombinasi, 7.764 valid dan 444 gugur | 24 variasi termasuk dua primer asal. Ada 19.729 pasangan kontrol valid dan 1.631 gugur. |
| 3B | 24 variasi × 2 kelompok × 2 model × 8 periode | 768 baris | Periode penuh, dua subperiode dan lima tahun saling bertumpang tindih. |
| 3B | 24 variasi × 2 kelompok × 5 biaya tambahan | 240 baris | Biaya nol mengulang acuan kuotasi. |
| 4 | 24 variasi × 2 uji bootstrap + 24 placebo | 72 p mentah | Empat primer lama dikoreksi Holm. Sisanya mencakup pembanding dan sensitivitas. |
| 4 | 3 strategi × 7 periode × 2 statistik | 42 p mentah | Sampel tahunan dan subperiode bukan replikasi independen. |
| 4 | 3 strategi × 2 ekstrem × 3 uji | 18 p mentah | Enam skenario, ditambah 15 ringkasan tanpa satu tahun, tanpa p baru untuk 15 itu. |
| 4B | 3 strategi × 25 jam relatif × 3 sampel × 2 model | 450 baris | 75 jadwal termasuk 3 acuan. Delapan pergeseran diterapkan masing-masing pada entry, exit dan keduanya. |
| 4B | 3 × 25 × 3 × (17 tingkat biaya + impas) | 4.050 baris | 3.825 sel pada grid dan 225 titik impas hasil hitung. |
| 4C | 3 strategi × 2 model × 3 periode × 4 label | 72 baris | Tiga rezim dan satu masa awal tanpa klasifikasi. |
| 4C | 3 × 2 × 3 × 17 kategori kalender | 306 baris | 5 hari, 2 Jumat/lain, 2 reguler/pemajuan, 2 tipe Jumat, 6 nominal. |
| 4C | 3 × 2 × 5 tahun × 4 label × 3 jenis | 360 baris | Semua, reguler dan pemajuan dalam tahun dan rezim. |
| 4C | 3 × 2 × (8 periode + 60 bulan + 20 kuartal + 49 jendela) | 822 baris | 48, 360, 120 dan 294 baris. Banyak observasi dipakai berulang. |

Gabungan 3B dan 4B memberi **96 pasangan waktu-arah unik** (24 + 3 × 24 pergeseran baru). Model biaya dan pilihan sampel tidak dihitung sebagai jam baru. Pada Phase 4 tercatat **132 nilai p mentah** (72 + 42 + 18). Empat p Holm utama dan delapan p Holm diagnostik merupakan transformasi, bukan uji baru. Replikasi Monte Carlo dan pemeriksaan ulang SQL tidak menambah hipotesis. Tiga peluang ekor permutasi eksak yang dihitung sebagai pemeriksaan numerik tidak dihitung lagi.

Phase 4B memeriksa 92.400 kombinasi tanggal dan jadwal termasuk kontrol. Sebanyak 80.638 valid dan 11.762 dikeluarkan. Tiga sampel mencakup irisan acuan-skenario, tanggal valid tiap skenario dan tanggal konstan semua skenario. Phase 4C mencakup 1.560 baris ringkasan di tujuh tabel, termasuk 1.470 Δ biasa dan 1.440 Δ dengan komposisi hari disamakan. Beberapa sel kosong atau berulang. Tabel turunan, grafik, rincian transaksi dan kuantil harian tidak dihitung kembali.

## 2. Risiko menurut temuan

Semua angka dalam pip per transaksi pada Bid/Ask kecuali bila disebut lain. Peringkat kualitatif menyatakan risiko apabila hasil dipakai untuk memilih aturan setelah inspeksi. **Sedang** untuk transformasi mekanis dengan pilihan interpretasi, **tinggi** untuk pencarian banyak irisan berhubungan, **sangat tinggi** untuk seleksi pemenang, interaksi sempit atau pencilan. Label tidak menyatakan probabilitas.

| Temuan yang terlihat | Risiko overfitting | Risiko multipengujian | Keputusan freeze |
|---|---|---|---|
| 3B–4. A23 G positif setelah Holm, Δ gagal. B15 gagal dua syarat, walaupun placebo menarik. A03 pembanding. | Tinggi | Tinggi | Pertahankan seluruh hasil termasuk negatif. Jangan mengganti primer dengan pemenang dari 24 jam. |
| 4B. Entry A23 +5 menit memberi 8,10 vs 6,59. Entry B15 +10 turun ke 2,05. Exit A23 dan A03 +10 turun sekitar 2,95 pip. | Sangat tinggi | Tinggi | Tidak memilih jam alternatif. Pemeriksaan ketahanan jam ditetapkan seragam. |
| 4B. Kedua sisi +10 menit memberi G 4,56 / 2,15 / 0,19 dan Δ 4,25 / 3,70 / 1,32 untuk A23 / B15 / A03. Pada tanggal konstan G 4,56 / 2,22 / 0,09. | Tinggi | Tinggi | Tiga definisi sampel saling terkait. Gunakan tanggal berpasangan per guncangan. |
| 4B. Biaya impas 6,5892 / 4,9792 / 3,2841. Biaya konstan menggeser G dan C sama besar. Setelah 3 pip, PF 1,272 / 1,208 / 1,033. | Sedang | Sedang | Titik impas adalah transformasi mean. Jangan memperlakukannya sebagai toleransi biaya broker yang terjamin. |
| 4B. Delay dua sisi +10 dan biaya 3 pip menyisakan G 1,56 / −0,85 / −2,81. A03 pada biaya 4 pip masih menang 50,85% dengan PF 0,920. | Tinggi | Tinggi | Tidak memilih A23 saja, tidak memilih biaya per strategi dan tidak memakai win rate sebagai syarat lolos. |
| 4C. Volatilitas tinggi memberi G 11,05 / 13,38 / 4,15. Tahun 2024 A23 dan A03 pada rezim itu negatif. B15 rendah dan sedang negatif dengan biaya tetap. | Sangat tinggi | Tinggi | Tidak ada filter volatilitas. Batas bergerak dan pencilan 2022 membuat interpretasi sensitif. |
| 4C. G reguler 8,49 / 4,81 / 4,89 dan pemajuan 2,88 / 5,39 / 0,15. Jumat memberi 5,69 / 5,65 / 2,57, hari lain 7,51 / 4,46 / 4,01. | Tinggi | Tinggi | Seratus pemajuan semuanya Jumat. Komposisi hari memengaruhi perbandingan. Senin hilang di A23 dan A03. |
| 4C. Jumat reguler (49) vs pemajuan (100) memberi 11,42 vs 2,88 pada A23, 6,19 vs 5,39 pada B15 dan 7,52 vs 0,15 pada A03. | Sangat tinggi | Tinggi | Hanya kontras A23 menjadi S1 kondisional. A23 telah menjadi primer sebelum eksplorasi dan mencakup periode pra-fixing. Tidak menghilangkan tanggal lain dari P1/P2. |
| 4C. Nominal 20 menonjol pada A23 dan B15, 15 pada A03. Nominal 5 dan 30 berlawanan arah antara long dan short. B15 tanggal 20 turun dari 13,79 ke 6,41 tanpa satu transaksi. | Sangat tinggi | Sangat tinggi | Enam nominal, 46–60 observasi per sel penuh. Tidak ada seleksi tanggal ataupun penghapusan pencilan di hasil utama. |
| 4C. G positif pada 41 / 40 / 47 dari 49 jendela 12 bulan. Δ positif pada 45 / 40 / 40. Ketiga G melemah pada 2023 lalu positif lagi pada 2024. | Tinggi | Tinggi | Sebelas bulan tumpang tindih antarjendela bertetangga. Tidak ada aturan berhenti atau pergantian periode. |
| 4C. Kerugian A23 terkumpul pada semester II, B15 pada Q2 dan A03 pada Q1 tahun 2023. Delapan pemajuan rezim sedang menyumbang −368,5 pip A23 dan −182,6 A03. B15 rezim rendah menyumbang −193,6. | Sangat tinggi | Sangat tinggi | Irisan bulan, kuartal, hari, nominal dan rezim memuat transaksi sama. Hanya 4–6 event per bulan. Tidak ada pengecualian 2023 atau hipotesis pascahoc tambahan. |
| 4C. Penyesuaian bobot hari mengubah Δ 2023 A23 dari 2,27 ke −1,15 dan B15 dari −0,47 ke 1,27. | Tinggi | Tinggi | Pertahankan Δ tanpa bobot sebagai estimand primer. Analisis berbobot hanya diagnostik in-sample. |

Tidak ada p in-sample hasil irisan 4B/4C yang diangkat menjadi bukti konfirmatori. Seluruh seleksi S1 harus diungkapkan pada publikasi. Mengubah model biaya untuk OOS setelah melihat in-sample juga merupakan keputusan desain yang harus diungkapkan. Tidak ada evaluasi bertahap, penyesuaian kriteria setelah melihat harga, atau penggunaan hasil gabungan untuk menggantikan kegagalan OOS.

## 3. Bukti dan batas audit

- [Phase 3B](../../../reports/Q001/phase-3b/README.md) dan [Phase 4](../../../reports/Q001/phase-4/README.md) mencatat eksperimen baseline dan inferensi.
- [Phase 4B](../../../reports/Q001/phase-4b/README.md) dan [Phase 4C](../../../reports/Q001/phase-4c/README.md) memuat hasil rinci, termasuk kelompok yang tidak menguntungkan.
- Uji SMA, kalender alternatif dan gabungan A23/B15 disebut sebagai kemungkinan pada protokol asal. Arsip hasil yang diperiksa tidak menunjukkan keluaran tersebut. Tidak dihitung sebagai pengujian yang sudah dilakukan dan tidak ditambahkan ke pra-registrasi ini.
- Skrip audit hanya menghitung sel keluaran dari paket 2020–2024 yang telah lolos checksum. Daftar ini bukan catatan semua hipotesis yang pernah terpikir atau semua tampilan interaktif yang pernah dibuka.
