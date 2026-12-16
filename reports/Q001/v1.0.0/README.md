# Q001 · USDJPY M1 · Snapshot in-sample v1.0.0

Tanggal pembekuan 16 Desember 2026. Periode 1 Januari 2020 pukul 00.00 sampai 31 Desember 2024 pukul 23.59 JST. Kolom timestamp_utc menyimpan waktu dalam UTC. Parquet berisi OHLC Bid dan Ask serta spread pembukaan. Data penelitian tersimpan dalam ZIP privat di Library. Repo ini menyimpan kode dan ringkasan audit.

SHA-256 untuk Q001_USDJPY_M1_2020-2024_JST_v1.0.0.parquet

```text
e53c28bc2d1dee6ec654fad531021191714a252e646c5e78cdb125832e63d63a
```

## Hasil audit

[Run tahunan](https://github.com/zerythius/quant-research-lab/actions/runs/49708752711) menyisakan 5.580 menit sesi yang belum dapat diperiksa. [Run pemulihan](https://github.com/zerythius/quant-research-lab/actions/runs/49816473687) mengunduh arsip Bid dan Ask hanya untuk 30 April 2021, 4 September 2023, 8 dan 9 November 2023 UTC. Delapan file sumber lolos pemeriksaan. Dari 5.760 menit kalender, 180 berada di luar sesi pada 30 April UTC, 5.541 valid dan 39 bervolume nol. Sesi mengikuti Minggu hingga Jumat pukul 17.00 New York dengan penyesuaian DST.

[Audit tahunan](annual.csv) mencatat 1.861.975 timestamp unik yang valid dari 1.879.200 menit sesi (99,08339%). Sebanyak 17.225 menit bervolume nol dikeluarkan. Tidak ada raw_missing, rejected atau unknown. Semua 1.856.434 baris lama dalam periode tetap sama. Sebanyak 1.433 baris penyangga dari 2019 JST dikeluarkan. Tidak ada pengisian candle. Holdout 2025–2026 dikecualikan dari seluruh proses pemulihan dan pembekuan.

Dari 355 tanggal nominal, 342 efektif memiliki fixing 09.55 JST. Kedua titik waktu tersedia untuk 295 A23, 295 A03 dan 342 B15. Dari 8.208 kombinasi, 7.764 memenuhi syarat. Sebanyak 392 tidak memenuhi syarat karena pasar tutup dan 52 karena volume nol. Ketersediaan ini hanya menguji titik masuk dan keluar.

## Verifikasi dan reproduksi

Setelah mengekstrak ZIP, jalankan `sha256sum -c SHA256SUMS` di direktori hasil ekstraksi. Dua pembuatan terpisah menghasilkan file yang identik. Gunakan versi baru untuk setiap perubahan dataset.

Untuk membangun ulang selama artefak tersedia, cocokkan SHA-256 ZIP setiap artefak dengan [inputs.json](inputs.json). Ekstrak masing-masing ke incoming/ dengan nama artefak sebagai subdirektori. Dari root repo, gunakan DuckDB 1.4.4 sesuai requirements.txt dan direktori tujuan baru.

```sh
python -m pip install -r requirements.txt
python freeze_q001.py incoming incoming/q001-recovery-1 incoming/v1
(cd incoming/v1 && sha256sum -c ../../reports/Q001/v1.0.0/SHA256SUMS)
```

[Ringkasan](summary.json) mencatat kondisi sebelum dan sesudah pemulihan. [Rincian UTC](recovery.csv) mencatat checksum tiap partisi harian. Saat audit tahunan berikutnya berjalan, collect_quality.py menggunakan research_qc.json untuk memperbarui salinan QC 2021 dan 2023 hanya jika kedua hash file sumber masing-masing tahun cocok. Arsip asli tidak diubah.
