# Q001 · Apakah efek Gotobi bertahan pada USDJPY?

**Versi 1.0 · 16 Desember 2026 · Protokol internal sebelum analisis**

Uji dua arah perdagangan secara terpisah. Ukur apakah rata-rata pip bersih pada Gotobi melebihi hari biasa dan apakah hasilnya positif setelah biaya. [Paper Kobe](../../papers/README.md) menentukan jam dan model spread. Pemilihan uji, penanganan data kosong dan holdout merupakan keputusan proyek. [Konfigurasi](config.toml) menyimpan parameter numerik.

## 1. Sampel dan urutan analisis

Gunakan USDJPY spot M1 Dukascopy setelah cakupannya diverifikasi. Replikasi ini memakai periode dan penyedia berbeda dari GMO. Jika tersedia, ulangi GMO secara terpisah. Jangan menyambung dua feed. Jika data utama tidak tersedia, revisi protokol sebelum mengganti sumber.

- Mulai 1 Januari 2020. Tentukan batas akhir sekali dari hari JST terakhir yang sudah selesai dan tersedia saat ekstraksi, maksimal 31 Desember 2026. Catat batas dan tanggal unduh sebelum melihat return. Tandai 2026 parsial bila relevan.
- 2020–2021 berada di luar sampel asli dan mencakup waktu sebelum publikasi. Gunakan 2022–2024 untuk eksplorasi pascapublikasi.
- Kunci kode, parameter tambahan, hash data dan commit sebelum membuka hasil 2025–2026. Catat pembukaan di [log](CHANGELOG.md). Jika hasil sudah dilihat, tandai analisis yang terpengaruh sebagai eksploratif.
- Laporkan uji utama pada seluruh 2020–2026 setelah pembukaan, dengan hasil per subperiode dan per tahun. Hanya data 2025–2026 yang dapat memvalidasi modifikasi dari eksplorasi sebelumnya.

## 2. Kalender dan unit observasi

Tanggal D adalah tanggal fixing di Asia/Tokyo. Bangun kalender sebelum menggabungkan harga. Gunakan tanggal 5, 10, 15, 20, 25 dan 30 yang ada pada bulan tersebut.

| Tanggal nominal | Tanggal efektif |
|---|---|
| Hari kerja biasa | Tanggal nominal |
| Sabtu, Minggu, atau Senin libur nasional Jepang | Jumat tepat sebelumnya |
| Selasa sampai Jumat libur nasional | Abaikan tanpa pemajuan |

Catat tanggal nominal, D, alasan, status Jumat dan status pemajuan. Jika Jumat tujuan juga libur, tandai konflik dan keluarkan dari kedua kelompok tanpa memajukan lagi. Gabungkan tanggal efektif yang sama menjadi satu event. Kontrol utama mencakup seluruh Senin–Jumat lain yang bukan hari libur Jepang dengan data valid pada jam yang sama. Keluarkan tanggal konflik. Terapkan syarat kelengkapan identik di kedua kelompok.

## 3. Replikasi dasar

| Kode | Posisi | Entry JST | Exit JST | Peran |
|---|---|---|---|---|
| A23 | Long | D−1 23.00 | D 09.55 | Primer A |
| B15 | Short | D 09.55 | D 15.00 | Primer B |
| A03 | Long | D 03.00 | D 09.55 | Pembanding |

Uji juga semua jam bulat dari D−1 22.00 sampai D 09.00 untuk A dan dari D 11.00 sampai D 22.00 sebagai exit B. Total 24 variasi termasuk tiga baris di atas. Satu transaksi 1 USD per D per variasi, tanpa SL, TP atau indikator. Jangan menjumlahkan 24 variasi menjadi portofolio.

Gunakan bid open pada menit tepat. D−1 berarti hari kalender sebelumnya. Jika salah satu harga tidak tersedia, keluarkan pasangan D dan variasi tersebut saja. Misalnya A23 pada Senin sering kehilangan entry Minggu malam. Jangan menggantinya dengan harga Jumat. Laporkan jumlah gugur per hari dalam seminggu dan dampaknya pada keterwakilan Senin. Ikuti [audit data](../../data/README.md).

- A = (bid keluar − bid masuk) / 0,01 − 2 pip.
- B = (bid masuk − bid keluar) / 0,01 − 2 pip.
- Menang jika hasil > 0. Impas masuk penyebut. Contoh sintetis A dari 150,00 ke 150,06 menghasilkan +4 pip bersih.

## 4. Inferensi yang ditetapkan di muka

Untuk A23 dan B15, hitung Δ = rata-rata pip Gotobi dikurangi rata-rata pip kontrol. H1 menguji Δ A23 > 0 dan H2 menguji Δ B15 > 0. Uji pula rata-rata pip Gotobi > 0 untuk masing-masing strategi. Keempat hipotesis nol menyatakan nilai ≤ 0. Koreksi Holm pada empat nilai p satu sisi dengan tingkat kesalahan keluarga 5%.

1. Susun bulan kalender berurutan termasuk bulan tanpa transaksi. Ambil blok tiga bulan berturut-turut secara melingkar dengan pengembalian hingga sepanjang sampel, lalu pangkas ke jumlah bulan semula. Gunakan blok sama untuk semua strategi dan kelompok agar ketergantungan terjaga.
2. Dengan seed 20261216, buat 10.000 replikasi dan hitung ulang statistik dari transaksi dalam bulan terpilih. Laporkan interval persentil marginal 95%. Hitung p bootstrap terpusat sebagai (1 + jumlah estimasi bootstrap dikurangi estimasi observasi yang ≥ estimasi observasi) / 10.001. Jika kelompok kosong, laporkan uji tak terestimasi dan jangan klaim dukungan.
3. Nyatakan dukungan per strategi hanya bila Δ dan rata-rata Gotobi positif serta kedua p terkoreksi < 0,05. Laporkan juga hasil yang tidak meyakinkan. Uji sekunder tidak dapat menggantikan kegagalan uji utama.

Sebagai pemeriksaan sensitivitas, acak label 10.000 kali dalam strata tahun-bulan dan hari dalam seminggu, pertahankan jumlah event dan gunakan tanggal valid per variasi. Laporkan proporsi Δ placebo ≥ Δ aktual dengan koreksi tambah satu. Laporkan strata yang tidak dapat diacak. Uji ini memerlukan pertukaran label yang masuk akal dalam strata.

## 5. Biaya aktual dan eksplorasi

Pada tanggal dengan bid dan ask lengkap, hitung ulang baseline dan bandingkan dengan A = (bid keluar − ask masuk) / 0,01 dan B = (bid masuk − ask keluar) / 0,01. Kurangi komisi dan biaya pendanaan bersih dalam pip bila tersedia. Nyatakan komponen yang tidak diketahui. Jangan kurangi spread tetap lagi. Uji tambahan biaya 0, 0,5, 1, 2 dan 3 pip per transaksi pulang-pergi. Harga open tidak menjamin eksekusi.

Analisis sekunder meliputi 22 variasi lain, Jumat alami dan hasil pemajuan, tanggal nominal 10/15/20, pergeseran entry dan exit +1 atau +5 menit, kalender hari kerja sebelumnya, serta SMA25/75 dari penutupan harian yang sudah tersedia saat entry. Untuk gabungan A23 dan B15, ambil hanya tanggal lengkap dan jumlahkan kedua hasil setelah dua biaya transaksi. Laporkan semua variasi sebagai eksplorasi.

## 6. Publikasi

Isi [laporan Q001](../../reports/Q001/README.md) dan simpan hasil negatif. Pisahkan bukti efek kalender, profit model tetap dan kelayakan setelah biaya. Jika efek bertahan, langkah berikutnya simulasi prospektif. Tidak ada order riil.
