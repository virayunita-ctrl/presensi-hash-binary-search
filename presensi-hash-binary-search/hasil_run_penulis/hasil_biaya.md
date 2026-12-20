# Hasil biaya preprocessing, memori, dan key gabungan

> Data berasal dari mesin yang menjalankan skrip. Angka makalah harus berasal dari run di perangkat penulis.

Lingkungan: AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD; 16 CPU logis; RAM TIDAK TERBACA (isi manual); Windows-11-10.0.26300-SP0; CPython 3.13.14; timer time.perf_counter_ns.

## 1. Biaya preprocessing (ms)

Satu kali warm-up dibuang; tahap dijalankan berurutan (tidak diacak) dengan gc.collect() sebelum tiap pengulangan.

| N | Tahap | Ulang | Mean | Median | SD | Min | Max |
|---|---|---|---|---|---|---|---|
| 1,000 | sort_timsort | 10 | 0.169 | 0.150 | 0.043 | 0.144 | 0.278 |
| 1,000 | sort_merge_buatan | 10 | 3.302 | 3.198 | 0.466 | 2.902 | 4.459 |
| 1,000 | build_hash_buatan | 10 | 1.837 | 1.744 | 0.271 | 1.587 | 2.345 |
| 1,000 | build_dict_acuan | 10 | 0.069 | 0.068 | 0.002 | 0.066 | 0.072 |
| 3,000 | sort_timsort | 10 | 0.790 | 0.741 | 0.232 | 0.533 | 1.284 |
| 3,000 | sort_merge_buatan | 10 | 14.812 | 13.690 | 3.539 | 11.031 | 21.882 |
| 3,000 | build_hash_buatan | 10 | 6.279 | 6.129 | 0.533 | 5.550 | 7.196 |
| 3,000 | build_dict_acuan | 10 | 0.305 | 0.273 | 0.069 | 0.228 | 0.409 |
| 10,000 | sort_timsort | 10 | 2.363 | 2.330 | 0.232 | 2.004 | 2.789 |
| 10,000 | sort_merge_buatan | 10 | 51.050 | 51.368 | 8.936 | 40.058 | 71.685 |
| 10,000 | build_hash_buatan | 10 | 18.692 | 18.772 | 0.734 | 17.470 | 19.793 |
| 10,000 | build_dict_acuan | 10 | 0.804 | 0.663 | 0.271 | 0.644 | 1.483 |
| 30,000 | sort_timsort | 5 | 7.338 | 7.118 | 0.405 | 6.966 | 7.849 |
| 30,000 | sort_merge_buatan | 5 | 147.503 | 143.510 | 14.665 | 136.447 | 172.673 |
| 30,000 | build_hash_buatan | 5 | 52.551 | 53.265 | 2.553 | 49.168 | 55.542 |
| 30,000 | build_dict_acuan | 5 | 3.100 | 2.759 | 0.692 | 2.405 | 4.048 |
| 100,000 | sort_timsort | 5 | 28.330 | 28.241 | 0.596 | 27.607 | 29.169 |
| 100,000 | sort_merge_buatan | 5 | 591.364 | 577.163 | 47.767 | 546.610 | 672.358 |
| 100,000 | build_hash_buatan | 5 | 190.349 | 191.471 | 13.318 | 175.937 | 210.216 |
| 100,000 | build_dict_acuan | 5 | 13.119 | 13.047 | 0.264 | 12.892 | 13.544 |

## 2. Biaya lookup terpisah dari preprocessing (mikrodetik per pencarian, campuran 50% hit dan 50% miss)

| N | Metode | Mean | Median | SD | Min | Max |
|---|---|---|---|---|---|---|
| 1,000 | linear | 53.732 | 47.279 | 12.567 | 43.007 | 77.556 |
| 1,000 | binary | 2.430 | 2.157 | 0.764 | 2.083 | 4.579 |
| 1,000 | hash | 1.904 | 1.704 | 0.430 | 1.590 | 2.767 |
| 1,000 | dict_acuan | 0.159 | 0.157 | 0.031 | 0.123 | 0.216 |
| 3,000 | linear | 164.781 | 156.851 | 22.881 | 141.699 | 208.462 |
| 3,000 | binary | 3.125 | 2.806 | 0.591 | 2.650 | 4.298 |
| 3,000 | hash | 2.201 | 1.808 | 0.939 | 1.565 | 4.584 |
| 3,000 | dict_acuan | 0.308 | 0.316 | 0.039 | 0.249 | 0.360 |
| 10,000 | linear | 499.025 | 506.012 | 19.129 | 462.749 | 517.168 |
| 10,000 | binary | 3.423 | 3.292 | 0.390 | 2.994 | 4.064 |
| 10,000 | hash | 1.812 | 1.837 | 0.170 | 1.547 | 2.126 |
| 10,000 | dict_acuan | 0.356 | 0.377 | 0.048 | 0.271 | 0.412 |
| 30,000 | linear | 1521.777 | 1444.880 | 212.149 | 1367.190 | 2069.262 |
| 30,000 | binary | 3.853 | 3.853 | 0.256 | 3.502 | 4.389 |
| 30,000 | hash | 1.817 | 1.761 | 0.157 | 1.614 | 2.061 |
| 30,000 | dict_acuan | 0.396 | 0.362 | 0.080 | 0.324 | 0.547 |
| 100,000 | linear | 5130.286 | 5077.158 | 203.570 | 4893.846 | 5602.715 |
| 100,000 | binary | 5.559 | 5.415 | 0.689 | 4.681 | 6.540 |
| 100,000 | hash | 2.148 | 2.152 | 0.116 | 1.973 | 2.339 |
| 100,000 | dict_acuan | 0.504 | 0.438 | 0.143 | 0.372 | 0.772 |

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

**N = 1,000** (t_lookup rata-rata, mikrodetik: linear 53.732, binary 2.430, hash 1.904, dict_acuan 0.159)

| Metode | Q=1 | Q=10 | Q=100 | Q=1,000 | Q=10,000 | Q=100,000 |
|---|---|---|---|---|---|---|
| linear | 0.054 | 0.537 | 5.373 | 53.732 | 537.317 | 5,373.170 |
| binary_sorted | 0.171 | 0.193 | 0.412 | 2.599 | 24.473 | 243.209 |
| binary_merge_buatan | 3.304 | 3.326 | 3.545 | 5.732 | 27.606 | 246.342 |
| hash_buatan | 1.839 | 1.857 | 2.028 | 3.741 | 20.874 | 192.207 |
| dict_acuan | 0.069 | 0.070 | 0.084 | 0.228 | 1.662 | 15.999 |

**N = 3,000** (t_lookup rata-rata, mikrodetik: linear 164.781, binary 3.125, hash 2.201, dict_acuan 0.308)

| Metode | Q=1 | Q=10 | Q=100 | Q=1,000 | Q=10,000 | Q=100,000 |
|---|---|---|---|---|---|---|
| linear | 0.165 | 1.648 | 16.478 | 164.781 | 1,647.811 | 16,478.110 |
| binary_sorted | 0.793 | 0.821 | 1.102 | 3.915 | 32.040 | 313.290 |
| binary_merge_buatan | 14.815 | 14.843 | 15.125 | 17.937 | 46.062 | 327.312 |
| hash_buatan | 6.281 | 6.301 | 6.499 | 8.479 | 28.287 | 226.359 |
| dict_acuan | 0.306 | 0.309 | 0.336 | 0.613 | 3.383 | 31.085 |

**N = 10,000** (t_lookup rata-rata, mikrodetik: linear 499.025, binary 3.423, hash 1.812, dict_acuan 0.356)

| Metode | Q=1 | Q=10 | Q=100 | Q=1,000 | Q=10,000 | Q=100,000 |
|---|---|---|---|---|---|---|
| linear | 0.499 | 4.990 | 49.903 | 499.025 | 4,990.252 | 49,902.520 |
| binary_sorted | 2.366 | 2.397 | 2.705 | 5.786 | 36.592 | 344.653 |
| binary_merge_buatan | 51.054 | 51.085 | 51.393 | 54.473 | 85.279 | 393.340 |
| hash_buatan | 18.693 | 18.710 | 18.873 | 20.503 | 36.808 | 199.852 |
| dict_acuan | 0.804 | 0.808 | 0.840 | 1.160 | 4.367 | 36.434 |

**N = 30,000** (t_lookup rata-rata, mikrodetik: linear 1521.777, binary 3.853, hash 1.817, dict_acuan 0.396)

| Metode | Q=1 | Q=10 | Q=100 | Q=1,000 | Q=10,000 | Q=100,000 |
|---|---|---|---|---|---|---|
| linear | 1.522 | 15.218 | 152.178 | 1,521.777 | 15,217.771 | 152,177.710 |
| binary_sorted | 7.342 | 7.377 | 7.724 | 11.191 | 45.867 | 392.628 |
| binary_merge_buatan | 147.506 | 147.541 | 147.888 | 151.355 | 186.032 | 532.793 |
| hash_buatan | 52.553 | 52.569 | 52.733 | 54.368 | 70.721 | 234.251 |
| dict_acuan | 3.101 | 3.104 | 3.140 | 3.496 | 7.058 | 42.680 |

**N = 100,000** (t_lookup rata-rata, mikrodetik: linear 5130.286, binary 5.559, hash 2.148, dict_acuan 0.504)

| Metode | Q=1 | Q=10 | Q=100 | Q=1,000 | Q=10,000 | Q=100,000 |
|---|---|---|---|---|---|---|
| linear | 5.130 | 51.303 | 513.029 | 5,130.286 | 51,302.858 | 513,028.580 |
| binary_sorted | 28.335 | 28.385 | 28.886 | 33.889 | 83.917 | 584.200 |
| binary_merge_buatan | 591.369 | 591.419 | 591.920 | 596.923 | 646.951 | 1,147.234 |
| hash_buatan | 190.351 | 190.370 | 190.564 | 192.497 | 211.829 | 405.149 |
| dict_acuan | 13.119 | 13.124 | 13.169 | 13.622 | 18.157 | 63.499 |

Titik impas Q* = T_preproses / (t_linear - t_metode): jumlah query agar metode itu mengungguli Linear.

| N | Binary + sorted() | Binary + merge sort buatan | Hash buatan | dict acuan | Hash vs Binary+sorted() |
|---|---|---|---|---|---|
| 1,000 | 3.3 | 64.4 | 35.5 | 1.3 | 3,167.7 |
| 3,000 | 4.9 | 91.6 | 38.6 | 1.9 | 5,939.1 |
| 10,000 | 4.8 | 103.0 | 37.6 | 1.6 | 10,134.0 |
| 30,000 | 4.8 | 97.2 | 34.6 | 2.0 | 22,207.7 |
| 100,000 | 5.5 | 115.4 | 37.1 | 2.6 | 47,503.2 |

### Ilustrasi dari angka Table 7 makalah (bukan pengukuran): N = 100.000, 100 query

- Binary + sorting = 53,96 + 0,538 = **54,498 ms** dibanding Linear 309,95 ms, rasio **5.69x** (bukan 576x). Hash tidak dapat dihitung karena T_build tidak diukur di makalah.

## 5. Key gabungan presensi (NIM + ID sesi)

A = jumlah record = M mahasiswa x 10 sesi; tabel presensi dibuat dengan kapasitas A (faktor muat akhir ~0,67). Latensi kirim() diukur per panggilan dengan GC menyala, di dalam proses (tanpa jaringan, UI, atau basis data).

| A | alpha akhir | make_key (ns) | put (ns/insert, mean dari ulang) | get hit (us) | get miss (us) | get hit + make_key (us) |
|---|---|---|---|---|---|---|
| 1,000 | 0.662 | 447 | 3933 | 3.387 +- 0.471 | 3.048 +- 0.075 | 3.537 +- 0.121 |
| 10,000 | 0.666 | 317 | 3965 | 3.877 +- 0.873 | 3.631 +- 1.260 | 3.923 +- 0.675 |
| 100,000 | 0.667 | 329 | 3871 | 3.735 +- 0.246 | 3.404 +- 0.210 | 4.067 +- 0.376 |

Latensi kirim() per panggilan (mikrodetik):

| A | Jalur | n panggilan | Mean | Median | P95 | P99 | Max |
|---|---|---|---|---|---|---|---|
| 1,000 | sukses, tabel hampir kosong | 100 | 53.10 | 49.60 | 88.40 | 125.80 | 167.50 |
| 1,000 | sukses, tabel hampir penuh | 100 | 37.45 | 29.65 | 71.40 | 247.20 | 254.70 |
| 1,000 | ditolak: duplikat (P4) | 1000 | 26.28 | 21.70 | 43.00 | 58.20 | 185.20 |
| 1,000 | ditolak: NIM tak terdaftar (P3) | 1000 | 3.30 | 3.20 | 3.90 | 6.30 | 14.80 |
| 10,000 | sukses, tabel hampir kosong | 1000 | 43.05 | 33.35 | 93.80 | 186.30 | 312.00 |
| 10,000 | sukses, tabel hampir penuh | 1000 | 33.53 | 30.55 | 51.90 | 91.50 | 188.90 |
| 10,000 | ditolak: duplikat (P4) | 1000 | 28.01 | 26.10 | 40.30 | 70.80 | 161.30 |
| 10,000 | ditolak: NIM tak terdaftar (P3) | 1000 | 3.94 | 3.40 | 4.10 | 7.30 | 341.80 |
| 100,000 | sukses, tabel hampir kosong | 1000 | 28.12 | 25.70 | 46.80 | 62.60 | 128.20 |
| 100,000 | sukses, tabel hampir penuh | 1000 | 27.02 | 26.30 | 29.50 | 36.70 | 107.50 |
| 100,000 | ditolak: duplikat (P4) | 1000 | 22.86 | 22.20 | 24.70 | 40.80 | 93.70 |
| 100,000 | ditolak: NIM tak terdaftar (P3) | 1000 | 3.70 | 3.50 | 4.40 | 7.40 | 12.00 |

Memori DataPresensi (record lengkap: key, dict record, objek waktu):

| A | Byte per record | Total record (KB) | Array bucket (KB) | Kerangka tabel master+sesi (KB) |
|---|---|---|---|---|
| 1,000 | 491 | 480 | 12 | 24 |
| 10,000 | 474 | 4,630 | 117 | 225 |
| 100,000 | 472 | 46,114 | 1,172 | 2,228 |
