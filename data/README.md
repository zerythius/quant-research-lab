# Kontrak data Q001

Simpan berkas asli tanpa modifikasi di raw/, hari libur [Cabinet Office Jepang](https://www8.cao.go.jp/chosei/shukujitsu/gaiyou.html) di calendar/ dan Parquet bersih di processed/. Git mengabaikan isinya. Periksa hak penggunaan dan cakupan sebelum mengunduh.

- Satu baris per (source, timestamp_utc) untuk USDJPY. Waktu menunjukkan awal menit UTC. Simpan bid_open/high/low/close dan ask_open/high/low/close sebagai desimal JPY per USD, serta spread_pips = (ask_open − bid_open) / 0.01.
- Ambil juga 31 Desember 2019 untuk entry H-1. Gunakan riwayat tambahan minimal 75 sesi jika menguji SMA. Pisahkan feed per sumber.
- Catat URL, waktu unduh UTC, zona asli, versi kalender, batas sesi, rentang, jumlah baris dan SHA-256 setiap file dalam manifest lokal. Salin ringkasan dan hash ke laporan.
- Urutkan waktu, hapus duplikat identik dan karantina konflik. Validasi harga positif, low ≤ open/close ≤ high dan ask_open ≥ bid_open. Tandai menit hilang dan sesi tutup secara terpisah. Jangan isi harga kosong.
- Audit kelengkapan per bulan, kelompok dan jam sebelum menghitung return. Simpan log penolakan per tanggal, strategi dan alasan. Jangan tampilkan hasil holdout selama audit.
