# Hasil biaya preprocessing, memori, dan key gabungan

> Data berasal dari mesin yang menjalankan skrip. Angka makalah harus berasal dari run di perangkat penulis.

Lingkungan: AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD; 16 CPU logis; RAM TIDAK TERBACA (isi manual); Windows-11-10.0.26300-SP0; CPython 3.13.14; timer time.perf_counter_ns.

## 1. Biaya preprocessing (ms)

Satu kali warm-up dibuang; tahap dijalankan berurutan (tidak diacak) dengan gc.collect() sebelum tiap pengulangan.

| N | Tahap | Ulang | Mean | Median | SD | Min | Max |
|---|---|---|---|---|---|---|---|
| 1,000 | sort_timsort | 10 | 0.183 | 0.169 | 0.034 | 0.153 | 0.254 |
| 1,000 | sort_merge_buatan | 10 | 3.802 | 3.414 | 0.972 | 2.936 | 5.421 |
| 1,000 | build_hash_buatan | 10 | 1.821 | 1.627 | 0.373 | 1.576 | 2.687 |
| 1,000 | build_dict_acuan | 10 | 0.100 | 0.101 | 0.020 | 0.072 | 0.121 |
| 3,000 | sort_timsort | 10 | 0.689 | 0.707 | 0.113 | 0.522 | 0.819 |
| 3,000 | sort_merge_buatan | 10 | 14.047 | 14.081 | 2.432 | 10.332 | 17.535 |
| 3,000 | build_hash_buatan | 10 | 6.036 | 4.968 | 1.580 | 4.771 | 8.901 |
| 3,000 | build_dict_acuan | 10 | 0.338 | 0.354 | 0.049 | 0.230 | 0.408 |
| 10,000 | sort_timsort | 10 | 2.586 | 2.499 | 0.572 | 2.007 | 3.312 |
| 10,000 | sort_merge_buatan | 10 | 56.758 | 55.315 | 5.559 | 49.859 | 65.681 |
| 10,000 | build_hash_buatan | 10 | 22.671 | 23.336 | 3.261 | 17.820 | 28.669 |
| 10,000 | build_dict_acuan | 10 | 0.744 | 0.670 | 0.174 | 0.640 | 1.159 |
| 30,000 | sort_timsort | 10 | 8.637 | 8.190 | 1.420 | 7.276 | 11.241 |
| 30,000 | sort_merge_buatan | 10 | 154.709 | 151.225 | 14.951 | 133.360 | 173.463 |
| 30,000 | build_hash_buatan | 10 | 59.441 | 52.376 | 16.194 | 47.069 | 95.008 |
| 30,000 | build_dict_acuan | 10 | 2.463 | 2.484 | 0.163 | 2.236 | 2.710 |
| 100,000 | sort_timsort | 10 | 28.783 | 28.244 | 1.625 | 27.311 | 32.196 |
| 100,000 | sort_merge_buatan | 10 | 521.475 | 514.065 | 31.842 | 492.455 | 597.667 |
| 100,000 | build_hash_buatan | 10 | 201.059 | 191.478 | 40.090 | 173.976 | 312.088 |
| 100,000 | build_dict_acuan | 10 | 11.324 | 11.249 | 0.566 | 10.656 | 12.333 |

## 2. Biaya lookup terpisah dari preprocessing (mikrodetik per pencarian, campuran 50% hit dan 50% miss)

| N | Metode | Mean | Median | SD | Min | Max |
|---|---|---|---|---|---|---|
| 1,000 | linear | 55.127 | 47.721 | 15.533 | 40.759 | 84.205 |
| 1,000 | binary | 3.033 | 2.571 | 0.957 | 2.168 | 4.746 |
| 1,000 | hash | 2.435 | 2.323 | 0.781 | 1.591 | 3.729 |
| 1,000 | dict_acuan | 0.278 | 0.239 | 0.077 | 0.199 | 0.426 |
| 3,000 | linear | 187.292 | 182.668 | 23.392 | 153.994 | 224.456 |
| 3,000 | binary | 3.906 | 4.288 | 0.925 | 2.506 | 4.872 |
| 3,000 | hash | 2.735 | 2.915 | 0.553 | 1.715 | 3.269 |
| 3,000 | dict_acuan | 0.376 | 0.379 | 0.075 | 0.281 | 0.510 |
| 10,000 | linear | 524.376 | 540.039 | 59.937 | 423.948 | 598.437 |
| 10,000 | binary | 3.788 | 3.433 | 0.907 | 2.841 | 5.542 |
| 10,000 | hash | 1.918 | 1.798 | 0.421 | 1.546 | 3.011 |
| 10,000 | dict_acuan | 0.404 | 0.394 | 0.077 | 0.303 | 0.531 |
| 30,000 | linear | 1328.796 | 1327.622 | 32.778 | 1265.287 | 1378.362 |
| 30,000 | binary | 3.555 | 3.536 | 0.250 | 3.188 | 4.005 |
| 30,000 | hash | 1.849 | 1.875 | 0.200 | 1.573 | 2.161 |
| 30,000 | dict_acuan | 0.390 | 0.378 | 0.069 | 0.313 | 0.556 |
| 100,000 | linear | 4694.975 | 4469.356 | 482.754 | 4283.214 | 5537.158 |
| 100,000 | binary | 4.965 | 4.746 | 0.950 | 4.147 | 7.415 |
| 100,000 | hash | 2.058 | 1.989 | 0.205 | 1.793 | 2.522 |
| 100,000 | dict_acuan | 0.443 | 0.441 | 0.059 | 0.374 | 0.538 |

## 3. Memori (tracemalloc, satu kali)

'data_dasar' = daftar NIM beserta string-nya (dipakai bersama oleh semua metode). Struktur lain hanya dihitung tambahannya. Linear Search tidak menambah memori.

| N | data_dasar (KB) | salinan_terurut (KB) | hash_table_buatan (KB) | di antaranya array bucket (KB) | hash byte/elemen | dict_acuan (KB) |
|---|---|---|---|---|---|---|
| 1,000 | 58 | 8 | 106 | 12 | 108.4 | 25 |
| 3,000 | 175 | 23 | 317 | 35 | 108.1 | 101 |
| 10,000 | 581 | 78 | 1,055 | 117 | 108.0 | 203 |
| 30,000 | 1,735 | 234 | 3,164 | 352 | 108.0 | 939 |
| 100,000 | 5,763 | 781 | 10,547 | 1,172 | 108.0 | 3,755 |

## 4. Total T_preproses + Q x t_lookup (ms), dihitung dari rata-rata terukur

Ini hasil perhitungan dari pengukuran terpisah (bukan pengukuran end-to-end). Beban kueri diasumsikan 50% hit dan 50% miss. 'dict_acuan' adalah dict bawaan (implementasi C) hanya sebagai pembanding konstanta implementasi.

**N = 1,000** (t_lookup rata-rata, mikrodetik: linear 55.128, binary 3.033, hash 2.435, dict_acuan 0.278)

| Metode | Q=1 | Q=10 | Q=100 | Q=1,000 | Q=10,000 | Q=100,000 |
|---|---|---|---|---|---|---|
| linear | 0.055 | 0.551 | 5.513 | 55.128 | 551.275 | 5,512.750 |
| binary_sorted | 0.187 | 0.214 | 0.487 | 3.217 | 30.515 | 303.503 |
| binary_merge_buatan | 3.805 | 3.832 | 4.105 | 6.835 | 34.134 | 307.122 |
| hash_buatan | 1.823 | 1.845 | 2.064 | 4.255 | 26.167 | 245.281 |
| dict_acuan | 0.100 | 0.102 | 0.127 | 0.377 | 2.878 | 27.880 |

**N = 3,000** (t_lookup rata-rata, mikrodetik: linear 187.292, binary 3.906, hash 2.735, dict_acuan 0.376)

| Metode | Q=1 | Q=10 | Q=100 | Q=1,000 | Q=10,000 | Q=100,000 |
|---|---|---|---|---|---|---|
| linear | 0.187 | 1.873 | 18.729 | 187.292 | 1,872.924 | 18,729.240 |
| binary_sorted | 0.693 | 0.728 | 1.080 | 4.595 | 39.753 | 391.329 |
| binary_merge_buatan | 14.051 | 14.086 | 14.438 | 17.953 | 53.111 | 404.687 |
| hash_buatan | 6.039 | 6.064 | 6.310 | 8.771 | 33.381 | 279.486 |
| dict_acuan | 0.338 | 0.341 | 0.375 | 0.713 | 4.096 | 37.918 |

**N = 10,000** (t_lookup rata-rata, mikrodetik: linear 524.376, binary 3.788, hash 1.918, dict_acuan 0.404)

| Metode | Q=1 | Q=10 | Q=100 | Q=1,000 | Q=10,000 | Q=100,000 |
|---|---|---|---|---|---|---|
| linear | 0.524 | 5.244 | 52.438 | 524.376 | 5,243.761 | 52,437.610 |
| binary_sorted | 2.589 | 2.623 | 2.964 | 6.374 | 40.470 | 381.426 |
| binary_merge_buatan | 56.761 | 56.795 | 57.136 | 60.546 | 94.642 | 435.598 |
| hash_buatan | 22.673 | 22.690 | 22.863 | 24.589 | 41.850 | 214.461 |
| dict_acuan | 0.744 | 0.748 | 0.784 | 1.148 | 4.787 | 41.174 |

**N = 30,000** (t_lookup rata-rata, mikrodetik: linear 1328.795, binary 3.555, hash 1.849, dict_acuan 0.390)

| Metode | Q=1 | Q=10 | Q=100 | Q=1,000 | Q=10,000 | Q=100,000 |
|---|---|---|---|---|---|---|
| linear | 1.329 | 13.288 | 132.880 | 1,328.795 | 13,287.955 | 132,879.550 |
| binary_sorted | 8.641 | 8.673 | 8.993 | 12.192 | 44.188 | 364.147 |
| binary_merge_buatan | 154.712 | 154.744 | 155.064 | 158.264 | 190.260 | 510.219 |
| hash_buatan | 59.443 | 59.460 | 59.626 | 61.290 | 77.929 | 244.321 |
| dict_acuan | 2.464 | 2.467 | 2.502 | 2.853 | 6.363 | 41.463 |

**N = 100,000** (t_lookup rata-rata, mikrodetik: linear 4694.975, binary 4.965, hash 2.058, dict_acuan 0.443)

| Metode | Q=1 | Q=10 | Q=100 | Q=1,000 | Q=10,000 | Q=100,000 |
|---|---|---|---|---|---|---|
| linear | 4.695 | 46.950 | 469.498 | 4,694.975 | 46,949.752 | 469,497.520 |
| binary_sorted | 28.788 | 28.833 | 29.279 | 33.748 | 78.431 | 525.263 |
| binary_merge_buatan | 521.480 | 521.525 | 521.972 | 526.440 | 571.123 | 1,017.955 |
| hash_buatan | 201.061 | 201.080 | 201.265 | 203.117 | 221.636 | 406.829 |
| dict_acuan | 11.324 | 11.328 | 11.368 | 11.767 | 15.751 | 55.594 |

Titik impas Q* = T_preproses / (t_linear - t_metode): jumlah query agar metode itu mengungguli Linear.

| N | Binary + sorted() | Binary + merge sort buatan | Hash buatan | dict acuan | Hash vs Binary+sorted() |
|---|---|---|---|---|---|
| 1,000 | 3.5 | 73.0 | 34.5 | 1.8 | 2,734.8 |
| 3,000 | 3.8 | 76.6 | 32.7 | 1.8 | 4,562.9 |
| 10,000 | 5.0 | 109.0 | 43.4 | 1.4 | 10,737.8 |
| 30,000 | 6.5 | 116.7 | 44.8 | 1.9 | 29,774.5 |
| 100,000 | 6.1 | 111.2 | 42.8 | 2.4 | 59,260.6 |

### Ilustrasi dari angka Table 7 makalah (bukan pengukuran): N = 100.000, 100 query

- Binary + sorting = 53,96 + 0,538 = **54,498 ms** dibanding Linear 309,95 ms, rasio **5.69x** (bukan 576x). Hash tidak dapat dihitung karena T_build tidak diukur di makalah.

## 5. Key gabungan presensi (NIM + ID sesi)

A = jumlah record = M mahasiswa x 10 sesi; tabel presensi dibuat dengan kapasitas A (faktor muat akhir ~0,67). Latensi kirim() diukur per panggilan dengan GC menyala, di dalam proses (tanpa jaringan, UI, atau basis data).

| A | alpha akhir | make_key (ns) | put (ns/insert, mean dari ulang) | get hit (us) | get miss (us) | get hit + make_key (us) |
|---|---|---|---|---|---|---|
| 1,000 | 0.662 | 532 | 3851 | 3.088 +- 0.090 | 3.074 +- 0.351 | 3.635 +- 0.434 |
| 10,000 | 0.666 | 299 | 3436 | 3.500 +- 0.309 | 3.305 +- 0.319 | 4.047 +- 0.497 |
| 100,000 | 0.667 | 340 | 3677 | 3.829 +- 0.406 | 3.412 +- 0.107 | 4.248 +- 0.703 |

Latensi kirim() per panggilan (mikrodetik):

| A | Jalur | n panggilan | Mean | Median | P95 | P99 | Max |
|---|---|---|---|---|---|---|---|
| 1,000 | sukses, tabel hampir kosong | 100 | 29.27 | 26.95 | 43.40 | 79.70 | 87.40 |
| 1,000 | sukses, tabel hampir penuh | 100 | 59.93 | 47.85 | 144.50 | 348.90 | 554.60 |
| 1,000 | ditolak: duplikat (P4) | 1000 | 38.43 | 22.80 | 72.90 | 183.90 | 1773.70 |
| 1,000 | ditolak: NIM tak terdaftar (P3) | 1000 | 4.88 | 5.50 | 6.70 | 7.60 | 28.70 |
| 10,000 | sukses, tabel hampir kosong | 1000 | 28.75 | 25.70 | 50.30 | 67.00 | 282.80 |
| 10,000 | sukses, tabel hampir penuh | 1000 | 35.74 | 27.40 | 62.10 | 107.00 | 673.00 |
| 10,000 | ditolak: duplikat (P4) | 1000 | 23.55 | 21.70 | 37.10 | 55.10 | 103.30 |
| 10,000 | ditolak: NIM tak terdaftar (P3) | 1000 | 3.89 | 3.50 | 6.50 | 8.80 | 14.20 |
| 100,000 | sukses, tabel hampir kosong | 1000 | 25.57 | 25.20 | 26.40 | 34.40 | 77.10 |
| 100,000 | sukses, tabel hampir penuh | 1000 | 29.67 | 26.80 | 44.60 | 75.10 | 181.90 |
| 100,000 | ditolak: duplikat (P4) | 1000 | 28.83 | 22.40 | 55.90 | 130.00 | 319.70 |
| 100,000 | ditolak: NIM tak terdaftar (P3) | 1000 | 3.50 | 3.40 | 4.20 | 5.30 | 12.90 |

Memori DataPresensi (record lengkap: key, dict record, objek waktu):

| A | Byte per record | Total record (KB) | Array bucket (KB) | Kerangka tabel master+sesi (KB) |
|---|---|---|---|---|
| 1,000 | 491 | 479 | 12 | 24 |
| 10,000 | 474 | 4,630 | 117 | 225 |
| 100,000 | 472 | 46,114 | 1,172 | 2,228 |
