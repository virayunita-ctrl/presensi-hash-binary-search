# Hasil eksperimen benchmark lookup

> Data di bawah berasal dari mesin yang menjalankan skrip ini. Angka makalah harus berasal dari menjalankan skrip pada perangkat penulis; jangan menyalin spesifikasi atau hasil dari run lain.

## Lingkungan

- waktu_run: 2026-12-16T23:28:54
- cpu: AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD
- jumlah_cpu_logis: 16
- governor_cpu: tidak tersedia
- ram: TIDAK TERBACA (isi manual)
- os: Windows-11-10.0.26300-SP0
- arsitektur: AMD64
- kontainer_terdeteksi: False
- python: 3.13.14
- implementasi_python: CPython
- kompiler_python: MSC v.1944 64 bit (AMD64)
- pythonhashseed: tidak diatur
- timer: time.perf_counter_ns
- timer_implementasi: QueryPerformanceCounter()
- timer_resolusi_s: 1e-07
- timer_overhead_perkiraan_ns: 108.7

## Parameter

- Ukuran: 1,000, 10,000, 100,000; 10 pengulangan; 50 hit + 50 miss; 2 putaran warm-up per ukuran; seed 42 + N.
- Observasi: 180 baris long (= 3 ukuran x 10 x 3 metode x 2 kelas), 30 baris wide.

## Validasi terhadap expected independen

- Pencarian yang dicocokkan dengan expected: 9,000 dari 9,000.
- Kegagalan oracle (set Python dan bisect terhadap query hit/miss): 0.

## Statistik waktu batch (ms), n = jumlah pengulangan

Batch 'hit' = 50 pencarian NIM ada; 'miss' = 50 pencarian NIM tidak ada; 'total' = hit + miss per pengulangan (100 pencarian; jumlah dua pengukuran terpisah).

| N | Kelas | Metode | n | Mean | Median | SD | Min | Max |
|---|---|---|---|---|---|---|---|---|
| 1,000 | hit | linear | 10 | 1.40488 | 1.37300 | 0.11937 | 1.30350 | 1.70810 |
| 1,000 | hit | binary | 10 | 0.10014 | 0.09450 | 0.01462 | 0.08790 | 0.13130 |
| 1,000 | hit | hash | 10 | 0.08458 | 0.07915 | 0.01813 | 0.07590 | 0.13580 |
| 1,000 | miss | linear | 10 | 2.95691 | 2.89650 | 0.30902 | 2.60910 | 3.50900 |
| 1,000 | miss | binary | 10 | 0.13495 | 0.10670 | 0.08277 | 0.10310 | 0.36910 |
| 1,000 | miss | hash | 10 | 0.08398 | 0.07890 | 0.01582 | 0.07380 | 0.12830 |
| 1,000 | total | linear | 10 | 4.36179 | 4.26950 | 0.35760 | 3.91570 | 4.97010 |
| 1,000 | total | binary | 10 | 0.23509 | 0.20120 | 0.09442 | 0.19310 | 0.50040 |
| 1,000 | total | hash | 10 | 0.16856 | 0.15620 | 0.03378 | 0.15380 | 0.26410 |
| 10,000 | hit | linear | 10 | 17.67957 | 16.02025 | 4.33267 | 14.27770 | 28.15020 |
| 10,000 | hit | binary | 10 | 0.18168 | 0.17145 | 0.03763 | 0.13630 | 0.25710 |
| 10,000 | hit | hash | 10 | 0.09249 | 0.08615 | 0.01769 | 0.07580 | 0.13500 |
| 10,000 | miss | linear | 10 | 37.30588 | 32.69985 | 9.56966 | 29.67720 | 60.13140 |
| 10,000 | miss | binary | 10 | 0.19787 | 0.17460 | 0.04755 | 0.15500 | 0.28970 |
| 10,000 | miss | hash | 10 | 0.09869 | 0.09010 | 0.02702 | 0.07820 | 0.14900 |
| 10,000 | total | linear | 10 | 54.98545 | 51.64875 | 10.28520 | 43.95490 | 74.49570 |
| 10,000 | total | binary | 10 | 0.37955 | 0.34055 | 0.08177 | 0.29170 | 0.54680 |
| 10,000 | total | hash | 10 | 0.19118 | 0.17695 | 0.04352 | 0.15430 | 0.28340 |
| 100,000 | hit | linear | 10 | 151.68147 | 151.60275 | 6.42929 | 142.52260 | 162.11180 |
| 100,000 | hit | binary | 10 | 0.22288 | 0.22285 | 0.01261 | 0.20730 | 0.24860 |
| 100,000 | hit | hash | 10 | 0.10399 | 0.10660 | 0.00957 | 0.08940 | 0.12240 |
| 100,000 | miss | linear | 10 | 322.49047 | 315.55540 | 26.07543 | 291.58100 | 369.33970 |
| 100,000 | miss | binary | 10 | 0.26751 | 0.25685 | 0.04057 | 0.21670 | 0.35470 |
| 100,000 | miss | hash | 10 | 0.10005 | 0.09820 | 0.01061 | 0.08780 | 0.12490 |
| 100,000 | total | linear | 10 | 474.17194 | 461.47980 | 29.08299 | 444.46060 | 528.14300 |
| 100,000 | total | binary | 10 | 0.49039 | 0.47610 | 0.03730 | 0.45220 | 0.56200 |
| 100,000 | total | hash | 10 | 0.20404 | 0.19760 | 0.01668 | 0.19180 | 0.24730 |

## Rasio Linear / metode (dari rata-rata dan dari median, tanpa pembulatan sebelum akhir)

| N | Kelas | Linear/Binary (mean) | Linear/Binary (median) | Linear/Hash (mean) | Linear/Hash (median) |
|---|---|---|---|---|---|
| 1,000 | hit | 14.0 | 14.5 | 16.6 | 17.3 |
| 1,000 | miss | 21.9 | 27.1 | 35.2 | 36.7 |
| 1,000 | total | 18.6 | 21.2 | 25.9 | 27.3 |
| 10,000 | hit | 97.3 | 93.4 | 191.2 | 186.0 |
| 10,000 | miss | 188.5 | 187.3 | 378.0 | 362.9 |
| 10,000 | total | 144.9 | 151.7 | 287.6 | 291.9 |
| 100,000 | hit | 680.6 | 680.3 | 1,458.6 | 1,422.2 |
| 100,000 | miss | 1,205.5 | 1,228.6 | 3,223.3 | 3,213.4 |
| 100,000 | total | 966.9 | 969.3 | 2,323.9 | 2,335.4 |

## Faktor pertumbuhan rata-rata waktu total (N terkecil ke terbesar)

| Metode | 1,000 -> 10,000 | 10,000 -> 100,000 | 1,000 -> 100,000 |
|---|---|---|---|
| linear | 12.61x | 8.62x | 108.71x |
| binary | 1.61x | 1.29x | 2.09x |
| hash | 1.13x | 1.07x | 1.21x |

## Cuplikan data mentah wide (3 baris pertama)

| N | ulangan | linear_ns | binary_ns | hash_ns | posisi_hit_rata2 | urutan |
|---|---|---|---|---|---|---|
| 1000 | 1 | 4887000 | 193100 | 163400 | 499.9 | linear-miss>hash-miss>binary-miss>binary-hit>linear-hit>hash-hit |
| 1000 | 2 | 4970100 | 205000 | 165000 | 500.4 | linear-hit>binary-miss>hash-hit>linear-miss>binary-hit>hash-miss |
| 1000 | 3 | 3915700 | 500400 | 156300 | 499.9 | binary-miss>hash-miss>linear-miss>hash-hit>linear-hit>binary-hit |
