# Q001 · Pra-registrasi pengujian out-of-sample

**Versi 1.1.0 · 17 Desember 2026 WIB · Phase 4D · TERKUNCI**

Status saat pencatatan adalah pra-registrasi internal di repo privat. Peneliti telah melihat hasil 2020–2024. Tidak ada akses harga atau hasil kinerja 2025–2026 pada tahap ini. Dokumen ini tidak memberikan izin membuka holdout. Tidak ada perintah evaluasi Phase 5 dalam rilis ini.

## 1. Keputusan yang dikunci

Pertanyaan konfirmatori adalah apakah A23 atau B15 pada tanggal Gotobi efektif menghasilkan rata-rata positif setelah spread kuotasi dan mengungguli hari kontrol. Masing-masing strategi harus memenuhi kedua kondisi statistik dan seluruh pemeriksaan ketahanan pada bagian 6. Keputusan dibuat terpisah. A03 hanya pembanding deskriptif.

[Protokol v1.0](../PROTOCOL.md) dan [konfigurasi asal](../config.toml) tetap utuh. Dokumen ini adalah adendum prospektif untuk satu evaluasi independen. Dua perubahan penting dicatat sebelum evaluasi.

- Sampel keputusan hanya 1 Januari 2025 sampai 31 Desember 2026 JST, 24 bulan penuh. Satu kali pembacaan hasil setelah persetujuan eksplisit terpisah. Tanpa evaluasi sementara, penghentian dini, penggantian tahun atau penambahan sampel berdasarkan hasil. Jika belum lengkap, tunggu. Tidak ada kelulusan dari sampel parsial.
- Bid/Ask aktual menjadi model utama khusus keputusan baru ini. Model Bid dikurangi 2 pip tetap menjadi replikasi pembanding v1.0. Hasil 2020–2024 dan keputusan Phase 4 tetap seperti semula. Apabila hasil gabungan 2020–2026 kelak dilaporkan sesuai v1.0, labeli sebagai replikasi yang memuat data yang pernah dilihat. Hasil gabungan tidak boleh mengubah keputusan independen atau menggantikan hasil OOS yang gagal.

[LOCK.toml](LOCK.toml) mengunci parameter. Ketidaksesuaian antarberkas memblokir evaluasi. [AUDIT.md](AUDIT.md) mencatat ruang pencarian dan keputusan yang dibuat setelah hasil in-sample terlihat. Ambang operasional dalam adendum merupakan keputusan desain konservatif, bukan estimasi biaya broker, ambang dari paper atau hasil kalibrasi daya uji.

## 2. Aturan transaksi dan kalender

Semua jam memakai Asia/Tokyo. D adalah tanggal efektif fixing. Posisi 1 USD per tanggal dan strategi, terpisah, tanpa SL, TP, pembobotan, indikator, filter atau optimasi. Seluruh hari valid tetap disertakan tanpa membedakan volatilitas, hari, tanggal nominal, pemajuan, berita atau tahun.

| Kode | Peran | Arah | Masuk | Keluar |
|---|---|---|---|---|
| A23 | Primer | Long | D−1 23.00 | D 09.55 |
| B15 | Primer | Short | D 09.55 | D 15.00 |
| A03 | Pembanding | Long | D 03.00 | D 09.55 |

D−1 adalah satu hari kalender. Gunakan aturan kobe_2021 seperti Phase 3B. Bentuk semua tanggal 5, 10, 15, 20, 25 dan 30 yang ada. Sabtu, Minggu dan Senin libur nasional Jepang dimajukan ke Jumat tepat sebelumnya. Libur Selasa–Jumat gugur. Jika Jumat tujuan juga libur, keluarkan dari kedua kelompok tanpa pemajuan berikutnya. Gabungkan tanggal efektif yang sama dan pertahankan nominal pertama menurut urutan waktu. Kontrol utama mencakup semua Senin–Jumat lain yang bukan libur Jepang, event atau konflik pada jam yang sama.

Sumber hari libur adalah kalender resmi [Cabinet Office Jepang](https://www8.cao.go.jp/chosei/shukujitsu/gaiyou.html), termasuk libur pengganti. Setelah izin terpisah, arsipkan file sumber, tanggal, SHA-256 dan kalender turunan sebelum menghitung hasil. Kalender disusun tanpa harga. Jangan mengganti hari karena kondisi pasar. Tidak ada kalender 2025–2026 yang dimuat saat pencatatan ini.

Gunakan Dukascopy USDJPY M1 dengan aturan ketat v1.0.0, timestamp UTC yang dikonversi ke JST, OHLC sah, volume positif pada kedua sisi, Ask open ≥ Bid open. Kedua ujung harus tersedia persis. Jadwal dibuat sebelum harga. Masuk hanya dengan quote open saat itu. Jika exit tidak tersedia, catat posisi tersensor dan keluarkan pasangan tersebut saja. Tanpa interpolasi, harga terdekat, penggantian entry Minggu ke Jumat, atau pemilihan entry berdasarkan ketersediaan exit di masa depan. Terapkan simetris pada Gotobi dan kontrol. Laporkan alasan per kelompok, tahun dan hari, termasuk kehilangan Senin untuk A23/A03. Harga open bukan jaminan fill.

## 3. Estimand dan biaya

Satu pip = 0,01 JPY per USD. Setiap observasi memiliki bobot sama. G adalah rata-rata pip Gotobi valid, C rata-rata kontrol valid dan Δ = G − C. N dilaporkan terpisah. Angka sebelum pembulatan menentukan seluruh keputusan.

| Model | Long | Short |
|---|---|---|
| Utama | (Bid keluar − Ask masuk) / 0,01 | (Bid masuk − Ask keluar) / 0,01 |
| Pembanding | (Bid keluar − Bid masuk) / 0,01 − 2 | (Bid masuk − Bid keluar) / 0,01 − 2 |

Pada model utama spread kuotasi sudah termasuk. Komisi, pendanaan, latensi dan slippage yang tidak diketahui diasumsikan nol dalam estimasi utama. Ini tidak menyatakan keuntungan riil setelah seluruh beban broker. Pada jam asli, laporkan juga pengurangan konstan 0, 0,5, 1, 2, dan 3 pip pulang-pergi dari hasil Bid/Ask setiap transaksi kedua kelompok. Tidak ada pengurangan spread kedua. Δ tidak berubah oleh biaya konstan simetris, sedangkan G dan profit factor berubah.

## 4. Keluarga hipotesis dan multiplicity

| ID | Statistik | H0 | H1 | Peran |
|---|---|---|---|---|
| P1 | Δ A23 | ≤ 0 | > 0 | Keunggulan relatif sebelum fixing |
| P2 | G A23 | ≤ 0 | > 0 | Hasil absolut sebelum fixing |
| P3 | Δ B15 | ≤ 0 | > 0 | Keunggulan relatif setelah fixing |
| P4 | G B15 | ≤ 0 | > 0 | Hasil absolut setelah fixing |
| S1 | G A23 Jumat reguler − G A23 Jumat pemajuan | ≤ 0 | > 0 | Sekunder kondisional |

Satu keluarga primer terdiri tepat dari P1–P4. Gunakan Holm satu sisi pada α keluarga 0,05. Urutkan p menaik dan pecahkan seri menurut ID. Untuk peringkat i dari 1 sampai 4, p tersesuaikan adalah nilai maksimum (5−j)p(j) untuk j ≤ i, dibatasi 1. Kembalikan ke ID asli. Ambang ketat p Holm < 0,05. Jika salah satu uji primer tidak dapat diestimasi, jangan mengecilkan keluarga atau menyatakan kelulusan.

Hanya satu hipotesis sekunder dipilih dari Phase 4C. S1 membandingkan dua jenis Jumat efektif dalam A23, dengan waktu eksekusi dan hari dalam pekan yang sama. Jumat reguler memiliki nominal pada Jumat itu sendiri. Jumat pemajuan berasal dari akhir pekan atau Senin libur. Tidak ada kontrol hari lain dalam S1. Selisih ini juga sama dengan selisih dua Δ yang menggunakan kontrol Jumat yang identik.

**Dasar ekonomi dan batas bukti.** [Ito & Yamada (2016), NBER 22820](https://doi.org/10.3386/w22820) mendokumentasikan ketidakseimbangan permintaan valuta asing nasabah di sekitar fixing Tokyo dan adanya efek kalender. [櫻場正悟 & 芦谷政浩 (2021), Kobe](https://doi.org/10.24546/E0042579) adalah acuan desain Gotobi. Hipotesis proyek adalah permintaan USD menjelang pukul 09.55 JST lebih terkonsentrasi ketika tanggal nominal pembayaran jatuh pada Jumat itu sendiri. Pemajuan berpotensi menyebarkan hedging ke beberapa hari. Dugaan khusus ini dipilih sesudah eksplorasi. Harga saja tidak mengidentifikasi pesanan importir atau sebab perubahan kurs. A23 mencakup pergerakan semalam, sehingga S1 hanya menguji perbedaan harga. Volatilitas tinggi, tanggal 20, pengecualian 2023 dan perubahan jam tidak diangkat menjadi hipotesis tambahan.

**Pengujian berurutan.** S1 dibuka untuk inferensi hanya bila kedua strategi primer berstatus PASS, sehingga semua empat hipotesis nol primer telah ditolak. Bila gerbang gagal, catat S1 sebagai NOT_TESTED, tanpa p inferensial atau klaim dukungan. Bila terbuka, wajib ada minimal 10 Jumat valid di setiap kelompok S1. Uji selisih dengan bootstrap yang sama, memakai dua kelompok Jumat sebagai G dan C. Koreksi Holm keluarga satu uji berarti p tersesuaikan = p mentah. Perlu estimasi > 0, batas bawah IK 95% > 0 dan p < 0,05. Sampel atau replikasi kosong berarti INCONCLUSIVE. Urutan ini menjaga keluarga sekunder tetap berada di belakang seluruh uji primer. S1 tidak dapat menyelamatkan strategi primer.

## 5. Inferensi yang dikunci

1. Gunakan sumbu 24 bulan JST berurutan, termasuk bulan tanpa observasi. Setiap transaksi masuk bulan D. Ambil 8 titik awal blok independen seragam dari indeks 0–23 dengan pengembalian dan perluas masing-masing menjadi tiga bulan berturutan modulo 24. Buat satu matriks yang dibagikan semua strategi, kelompok dan S1. Gunakan NumPy 2.3.5, PCG64, seed 20261216 dan 10.000 replikasi sesuai kode resampling beku.
2. Hitung ulang statistik dari semua transaksi pada bulan yang terambil, termasuk pengulangan, tanpa menyamakan bobot tiap bulan. Laporkan interval kepercayaan (IK) marginal dua sisi 95% dari persentil 2,5 dan 97,5 dengan interpolasi linear. Interval bukan interval simultan. Jangan membuang replikasi kosong atau mengambil ulang.
3. Nilai p terpusat satu sisi = (1 + banyaknya T* − T ≥ T) / 10.001. Sertakan seri. Gunakan kesetaraan eksak dalam persepuluhan pip sebagaimana kode beku. Laporkan p mentah, p Holm dan interval untuk semua uji yang bisa diestimasi. Kedua syarat IK dan Holm wajib dipenuhi. Tidak ada pergantian ke uji dua sisi atau pilihan panjang blok setelah melihat hasil.
4. Sebagai diagnostik terpisah, acak label Gotobi 10.000 kali dalam strata tahun-bulan × hari dalam pekan pada tanggal valid, pertahankan jumlah event tiap strata, seed yang sama dimulai ulang per strategi. Laporkan strata tetap dan (1 + jumlah Δ acak ≥ Δ observasi) / 10.001. Bukan kriteria pengganti. Jangan gunakan permutasi untuk memilih strategi, subgroup atau biaya.

## 6. Aturan keputusan mekanis

**Prasyarat sebelum melihat hasil.** Perlu persetujuan eksplisit pengguna untuk Phase 5, verifikasi manifest, file harga periode penuh yang telah diisolasi, SHA-256 sumber dan data turunan OOS, kalender dan rencana eksekusi tercatat sebelum evaluasi. Kode saat ini hanya mendukung penelitian 2020–2024. Setelah izin, adaptor OOS dan pemetaan kalender wajib ditinjau dan dipatok dengan commit dan tes sintetis sebelum evaluasi. Perubahan desain berarti versi baru dengan jejak audit. Tanda waktu dan commit pembukaan pertama harus dicatat. Tidak ada hak akses otomatis dengan berlalunya waktu.

**Kelayakan data.** Tanpa izin atau saat hash menyimpang, status LOCKED atau BLOCKED, tanpa pembacaan hasil. Untuk dua strategi primer, gunakan 24 bulan penuh, nol menit sesi berstatus unknown, nol konflik timestamp atau duplikat yang belum selesai, minimal 100 Gotobi dan 200 kontrol valid per strategi, sekurangnya satu observasi tiap kelompok tiap bulan dan cakupan ≥ 95% per kelompok. Penyebut cakupan adalah jumlah hari kalender yang memenuhi syarat dan kedua ujungnya dalam sesi FX Minggu 17.00 sampai Jumat 17.00 waktu New York dengan DST. Pembilang adalah pasangan endpoint valid dalam penyebut itu. Penutupan terjadwal dikeluarkan dari penyebut dan dilaporkan. Volume nol, raw_missing dan rejected tetap mengurangi cakupan. Jika salah satu strategi primer atau distribusi bootstrap primer tak layak, seluruh keluarga primer INCONCLUSIVE, tanpa klaim PASS.

Sesudah semua prasyarat terpenuhi, nilai masing-masing strategi primer sendiri. Semua baris berikut wajib lolos.

| Gerbang | Ketentuan PASS |
|---|---|
| Statistik | G > 0 dan Δ > 0. Untuk keduanya batas bawah IK 95% > 0 dan p Holm < 0,05. |
| Ketahanan biaya | Pada jam asli dengan tambahan 1 pip pulang-pergi, G > 0, Δ > 0 dan profit factor Gotobi > 1. |
| Ketahanan waktu | Ulangi syarat biaya yang sama pada empat pasangan keterlambatan dalam menit (entry, exit) yaitu (1,0), (0,1), (1,1) dan (5,5). Masing-masing menggunakan irisan tanggal valid jadwal asli dan skenario itu per kelompok. Retensi setiap kelompok wajib ≥ 95% dari N asli. |
| Pengaruh transaksi ekstrem | Mulai ulang dari Bid/Ask asli tanpa biaya tambahan. Jalankan tiga diagnosis terpisah dengan mengeluarkan satu Gotobi terbaik, satu kontrol terburuk, kemudian keduanya sekaligus. Jika seri pilih D paling awal. G dan Δ harus tetap > 0 pada setiap diagnosis. Tidak ada penghapusan di uji utama. |

Profit factor = jumlah pip positif dibagi nilai absolut jumlah pip negatif. Jika tidak ada rugi dan ada laba, tetapkan +∞. Jika semuanya impas, gagal karena G = 0. Win rate adalah proporsi > 0 dengan impas dalam penyebut, tanpa ambang seleksi. Retensi yang kurang dari 95% dianggap kegagalan ketahanan eksekusi setelah sampel utama layak. Kondisi yang tepat sama dengan batas ketat dianggap gagal. Jangan mengulang Holm, memilih nilai p terkecil atau mencari jam alternatif pada skenario sensitivitas.

- **PASS** hanya untuk strategi yang lolos semuanya. **FAIL** jika data layak tetapi satu atau lebih syarat gagal. Laporkan alasan per gerbang. Satu strategi lulus tidak mengesahkan strategi lainnya. Tidak ada portofolio gabungan.
- **INCONCLUSIVE** berarti data atau estimasi tidak memadai. Tidak boleh disebut lolos. **DESCRIPTIVE** untuk A03, model tetap dan diagnostik lain. Laporkan metrik yang sama sejauh tersedia tanpa keputusan konfirmatori tambahan.
- Sesudah satu evaluasi, laporkan semua hasil termasuk yang negatif, ukuran sampel, eksklusi, biaya, win rate, profit factor, drawdown, stabilitas tahunan dan pengaruh ekstrem. Tidak ada revisi pada data yang sudah dibuka untuk mendapat kesempatan kedua. PASS penelitian tidak mengizinkan perdagangan nyata.

## 7. Batas freeze

Manifest mengikat seluruh berkas repo pada commit sumber dan enam paket riset yang namanya dibatasi secara eksplisit. SHA-256 tiap anggota ZIP disimpan. Commit publikasi internal selanjutnya hanya menambahkan manifest dan checksum-nya. Gunakan hash eksternal dari tanda terima untuk mendeteksi penggantian keduanya. Ini penguncian versi dan prosedur aplikasi, bukan enkripsi vault, perubahan hak akses GitHub atau registrasi publik pihak ketiga.

Tidak ada pembacaan atau penghitungan hash harga holdout di Phase 4D. Hash OOS sengaja belum ada. Alur akuisisi/QC terpisah yang sudah dijadwalkan tidak dipicu, diubah atau dianggap sebagai izin pengujian. Verifikator tidak mempunyai perintah untuk membuka holdout, membaca vault atau memulai Phase 5. **Hentikan proses di sini sampai pengguna menyetujui Phase 5 secara eksplisit.**
