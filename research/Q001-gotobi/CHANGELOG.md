# Riwayat keputusan

## 2026-12-16 · v1.0

Aturan awal ditetapkan sebelum pengumpulan data Q001. Commit pertama yang berisi protokol dan konfigurasi v1.0 menjadi acuan. Belum ada akses hasil holdout dalam proyek.

Untuk setiap perubahan, tambahkan tanggal, versi, commit sebelumnya, alasan, parameter lama dan baru, periode hasil yang sudah dilihat serta dampak terhadap status konfirmatori. Catat juga pembukaan holdout pertama.

## 2026-12-16 · Dataset v1.0.0

Setelah commit 8f7fce401bdaed32545cba1e8d786d7b085facd2, pemulihan empat arsip UTC yang mengalami HTTP 503 menuntaskan 5.580 menit sesi berstatus unknown. [Snapshot 2020–2024](../../reports/Q001/v1.0.0/README.md) mempertahankan protokol v1.0, parameter kalender dan filter kualitas semula. Pemeriksaan terbatas pada kualitas serta ketersediaan timestamp. Tidak ada hasil strategi yang diperiksa dan holdout tetap tertutup.

## 2026-12-16 · Phase 3B sebelum baseline

Acuan 7ad6e51e4beaaddf93e76ac79131b9810ae47825. Kode menjalankan 24 variasi pada 2020–2024 dengan kontrol dan kalender v1.0 tanpa perubahan parameter. Baseline memakai selisih Bid dikurangi 2 pip. Simulasi Bid/Ask memakai komisi pulang-pergi 0 pip sebagai asumsi karena tarif broker belum diketahui. Skenario tambahan 0, 0,5, 1, 2 dan 3 pip berlaku pada simulasi Bid/Ask. Pendanaan dan slippage belum tersedia. Tidak ada hasil strategi yang diperiksa sebelum pencatatan ini. Hasil tahap ini deskriptif, holdout 2025–2026 tertutup.

## 2026-12-16 · Hasil baseline 2020–2024

Kode bbd5959a98d9999b9610c5c634458cbeacd03b63 dijalankan setelah 43 tes lulus. [Hasil deskriptif](../../reports/Q001/phase-3b/README.md) untuk seluruh 24 variasi 2020–2024 kini telah dihitung. Tidak ada perubahan parameter. Pengembangan berikutnya berdasarkan hasil ini bersifat eksploratif. Holdout 2025–2026 belum dibuka.

## 2026-12-17 · Phase 4, in-sample

Acuan 8d976fa9dbc8afb54e8d5f7544a8e30db99f4459. [Validasi statistik](../../reports/Q001/phase-4/README.md) menggunakan hasil baseline tetap seluruh variasi 2020–2024. Parameter lama dipertahankan. NumPy PCG64 dan interpolasi linear dipilih untuk reproduksi. Empat uji primer mengikuti protokol v1.0. A03, sisa variasi, pengeluaran transaksi ekstrem dan pengeluaran tahun merupakan analisis eksploratif. Kedua strategi primer belum memenuhi kedua syarat. Holdout 2025–2026 belum dibuka. Inferensi ini tidak menggantikan pengujian sampel penuh setelah pembukaan sesuai protokol.

## 2026-12-17 · Phase 4B, eksploratif

Acuan 4c7a4e2af1346e9f3986c747e95ed1c150f7bce5. [Stres eksekusi](../../reports/Q001/phase-4b/README.md) dilakukan setelah baseline dan inferensi 2020–2024 terlihat. Pemeriksaan tambahan menggunakan offset ±1, ±2, ±5, ±10 menit pada entry, exit dan keduanya serta biaya tambahan 0 hingga 8 pip dengan langkah 0,5 pip dan titik impas eksak. Kalender, protokol, strategi dan aturan biaya baseline tidak berubah. Tidak ada optimasi atau penggantian keputusan Phase 4. Holdout 2025–2026 tetap tertutup.

## 2026-12-17 · Phase 4C, eksploratif

Acuan ab7e4bdcb5b236dc0127399ba9b3fc30fe7adf2e. [Rezim, kalender dan stabilitas](../../reports/Q001/phase-4c/README.md) dihitung sesudah hasil 2020–2024 diketahui. Digunakan volatilitas 20 return sebelum entry, ambang tertil historis 60–252 observasi dan jendela 12 bulan. Tidak ada optimasi, perubahan aturan baseline atau pembukaan holdout. Hasil eksploratif tidak menggantikan keputusan Phase 4.

## 2026-12-17 · Phase 4D · Pra-registrasi internal v1.1.0

Acuan d192c4df1791a08e5bf27dde055d6cb722bbccb5. Sebelum membuka harga atau performa holdout, [adendum v1.1.0](phase-4d/PREREGISTRATION.md) menetapkan satu evaluasi 2025–2026 dengan Bid/Ask sebagai model utama dan fixed 2 pip sebagai pembanding sesuai permintaan. Replikasi v1.0, aturan A23/B15/A03 dan hasil 2020–2024 tidak berubah. Sampel penuh tidak dapat mengesahkan ulang modifikasi setelah eksplorasi. Gerbang IK, kualitas, biaya, delay, sensitivitas ekstrem dan S1 Jumat A23 adalah keputusan baru setelah hasil 2020–2024 terlihat. [Audit](phase-4d/AUDIT.md) mengungkapkan risiko seleksi. Phase 5 belum disetujui dan tidak dijalankan. Holdout terkunci.
