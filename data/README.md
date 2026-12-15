# Kontrak data Q001

Simpan berkas asli tanpa modifikasi di raw/, hari libur [Cabinet Office Jepang](https://www8.cao.go.jp/chosei/shukujitsu/gaiyou.html) di calendar/ dan Parquet bersih di processed/. Git mengabaikan isinya. Periksa hak penggunaan dan cakupan sebelum mengunduh.

- Satu baris per (source, timestamp_utc) untuk USDJPY. Waktu menunjukkan awal menit UTC. Simpan bid_open/high/low/close dan ask_open/high/low/close sebagai desimal JPY per USD, serta spread_pips = (ask_open − bid_open) / 0.01.
- Ambil juga 31 Desember 2019 untuk entry H-1. Gunakan riwayat tambahan minimal 75 sesi jika menguji SMA. Pisahkan feed per sumber.
- Catat URL, waktu unduh UTC, zona asli, versi kalender, batas sesi, rentang, jumlah baris dan SHA-256 setiap file dalam manifest lokal. Salin ringkasan dan hash ke laporan.
- Urutkan waktu, hapus duplikat identik dan karantina konflik. Validasi harga positif, low ≤ open/close ≤ high dan ask_open ≥ bid_open. Tandai menit hilang dan sesi tutup secara terpisah. Jangan isi harga kosong.
- Audit kelengkapan per bulan, kelompok dan jam sebelum menghitung return. Simpan log penolakan per tanggal, strategi dan alasan. Jangan tampilkan hasil holdout selama audit.

## Fase 2 · Mengambil USDJPY M1

Dari root repo, gunakan satu proses per direktori data. Python 3.11–3.12, DuckDB dan pustaka standar sudah cukup.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python fetch_usdjpy.py --start 2024-03-05 --end 2024-03-05
python fetch_usdjpy.py
```

Tanpa argumen, rentang mencakup 31 Desember 2019 JST sebagai penyangga A23 hingga tanggal UTC kemarin, maksimum 31 Desember 2026. Penundaan konservatif memastikan arsip UTC sudah selesai. Ulangi setelah pergantian hari UTC untuk memperbarui 2026. Untuk sampel penelitian batasi tanggal fixing mulai 1 Januari 2020. Tidak ada perhitungan return.

### Cara menjalankan di GitHub

Jika workflow tersedia, buka **Actions → USDJPY M1 → Run workflow**. Mulai dengan tanggal contoh. Pilih tanggal awal dan akhir inklusif dalam JST. Jalankan per bulan atau tahun agar batas waktu dan kuota Actions terkontrol. Unduh artefak privat dalam tujuh hari. Ekstrak folder raw dan processed ke data/ untuk melanjutkan secara lokal. Runner baru tidak mewarisi cache sebelumnya. Penggunaan runner dan penyimpanan mengikuti kuota akun. Jangan publikasikan data vendor.

### Sumber dan pemulihan

- Default `--format bi5` mengambil dua arsip LZMA per hari UTC dari datafeed.dukascopy.com. Bulan mulai 00. Rekaman big-endian berisi detik, open, close, low, high dan volume. Skala USDJPY 1000 unit per yen.
- `--format json` memakai API candle menit jetta.dukascopy.com, bulan mulai 1, waktu milidetik dan perubahan harga kumulatif. Simpan kedua format terpisah. Cocokkan sampel dengan ekspor JForex sebelum memakai hasil penelitian. Referensi implementasi [dukascopy-node](https://www.npmjs.com/package/dukascopy-node) versi 1.39.0 dan 1.52.0.
- HTTP 401, 403 atau respons 202 menghentikan unduhan. Ikuti Retry-After dan aturan penyedia. Jangan mencoba melewati pembatasan. Kesalahan jaringan sementara dan 5xx mendapat maksimal empat percobaan. Tiga kegagalan harian berturut-turut menghentikan proses. Jeda default 5 detik. HTTP 429 menunggu 30, 60 dan 120 detik ditambah jitter 0–3 detik. Retry-After (detik atau tanggal HTTP) menjadi batas bawah. Jika melebihi 600 detik proses berhenti, tunggu sesuai instruksi server sebelum melanjutkan. [Dokumentasi Dukascopy](https://wiki.dukascopy.com/en/development/data-export/) juga menjelaskan S3 Requester Pays. Program ini tidak menggunakan AWS atau kredensial.
- Jalankan ulang perintah yang sama untuk resume. SHA-256 memeriksa kedua file mentah dan Parquet. Jika hash mentah berbeda, pindahkan file beserta .meta untuk diperiksa lalu unduh ulang. Untuk menghasilkan Parquet ulang dari cache gunakan `--offline --rebuild`. Arsip lokal tanpa metadata ditandai local dengan waktu unduh tidak diketahui. Catat asalnya secara terpisah.
- Contoh jalur impor untuk 5 Maret 2024 UTC ialah `data/raw/bi5/USDJPY/2024/02/05/BID_candles_min_1.bi5` dan ASK dengan pola sama. Siapkan juga 4 Maret UTC untuk awal hari JST. Gunakan `--root` untuk lokasi data lain.

### Pemeriksaan hasil

Di bawah `data/processed/<format>/` tersedia:

| Lokasi | Isi |
|---|---|
| bars/YYYY/YYYY-MM-DD.parquet | Partisi harian UTC berisi menit dengan dua sisi valid, TIMESTAMPTZ, harga DECIMAL dan spread pip |
| manifest/YYYY-MM-DD.json | Status harian, informasi input saat berhasil, hash, jumlah baris, alasan penolakan per detik UTC sejak tengah malam |
| run-*.json | Rentang JST, status, galat dan months_jst berurutan sebagai bulan, jumlah menit, menit unik dan jumlah fixing 09.55 |

Kode keluar 1 menandai run tidak lengkap. Status processed berarti partisi diproses, tanpa jaminan setiap menit tersedia. Periksa juga missing, no_volume, konflik dan spread negatif. Sabtu UTC diasumsikan tutup. Angka unpaired_or_absent mencakup waktu tutup lainnya. Audit kalender dan sesi rinci masuk fase 3. Tidak ada forward fill. Batas awal dan akhir partisi dapat mencakup jam di luar rentang JST. Gunakan hanya tanggal UTC berstatus paired di laporan run yang dipilih, lalu filter JST. Contoh cek jumlah untuk sampel satu hari dari root:

```python
import duckdb
db = duckdb.connect()
db.execute("SET TimeZone='UTC'")
print(db.execute("""
    SELECT count(*), count(DISTINCT timestamp_utc), min(spread_pips)
    FROM read_parquet('data/processed/bi5/bars/2024/2024-03-0[45].parquet')
    WHERE timestamp_utc >= TIMESTAMPTZ '2024-03-05 00:00:00+09'
      AND timestamp_utc <  TIMESTAMPTZ '2024-03-06 00:00:00+09'
""").fetchone())
```

### Validasi 5 Maret 2024 JST

Jalankan `python fetch_usdjpy.py --start 2024-03-05 --end 2024-03-05` lalu `python audit_sample.py`. Gunakan format yang sama di kedua perintah. Actions menjalankan audit otomatis untuk rentang satu hari ini dan menulis ringkasan ke Summary serta `audit-2024-03-05.json` ke artefak. Hanya satu job unduhan berjalan per repo. Push ke main yang mengubah audit_sample.py dan mencantumkan penanda `[audit-usdjpy]` dalam pesan commit juga menjalankan sampel BI5.

- Dua arsip UTC per sisi diperlukan. Jendela sampel dimulai 4 Maret pukul 15.00 UTC dan berakhir 5 Maret pukul 14.59 UTC. Fixing 00.55 UTC ditampilkan sebagai [bid, ask, spread dalam pip].
- `passed` memerlukan 1.440 menit unik tepat pada grid, OHLC valid pada kisaran kasar 140–160 JPY khusus tanggal ini, spread nonnegatif sesuai selisih open dibagi 0,01 dan minimal satu spread positif. Bandingkan juga nilai fixing dengan ekspor vendor. Uji skala hanya mendeteksi kesalahan besar.
- `review` menandai gap atau anomali yang perlu diperiksa. Periksa missing_jst dan manifest. Jangan isi gap. `unavailable` berarti pengumpulan gagal. Status ini tidak membuktikan data historis kosong.
