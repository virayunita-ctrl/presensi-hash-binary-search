# Hasil benchmark rekap aktual

Python 3.13.14 pada Windows AMD64; K=10 sesi; 100 kueri (50 terdaftar, 50 tidak); seed 42. Angka mutlak bergantung perangkat; yang penting adalah pola pertumbuhan.

## 1. Rekap satu sesi (R = A/10 record, NIM unik) - waktu dalam ms

| A total | R per sesi | ulang | Saring sesi (scan) | Merge Sort | sorted() Timsort | 100x Binary | 100x Linear | 100x Hash langsung |
|---|---|---|---|---|---|---|---|---|
| 1,000 | 100 | 10 | 1.05 | 0.25 | 0.02 | 0.144 | 0.44 | 0.318 |
| 10,000 | 1,000 | 10 | 22.23 | 3.40 | 0.27 | 0.248 | 5.53 | 0.495 |
| 100,000 | 10,000 | 10 | 126.59 | 47.80 | 3.86 | 0.337 | 65.44 | 0.316 |

## 2. Rekap seluruh sesi (NIM tidak unik; urut menurut NIM, sesi) - waktu dalam ms

| A total | ulang | Kumpulkan semua | Merge Sort | sorted() Timsort | 100x Rentang (2 Binary) | 100x Linear (saring) | 100x Hash (K lookup/NIM) |
|---|---|---|---|---|---|---|---|
| 1,000 | 10 | 0.83 | 3.90 | 0.39 | 0.634 | 4.80 | 3.281 |
| 10,000 | 10 | 15.11 | 78.45 | 10.74 | 0.786 | 96.87 | 4.856 |
| 100,000 | 10 | 105.12 | 801.97 | 87.84 | 0.823 | 2621.64 | 3.932 |

Verifikasi hasil identik pada setiap ukuran: Binary = Linear = Hash (satu sesi) dan Rentang = Linear = Hash (seluruh sesi) lolos assertion; A=1,000: 50 dari 100 kueri ditemukan, 500 record cocok pada rekap seluruh sesi; A=10,000: 50 dari 100 kueri ditemukan, 500 record cocok pada rekap seluruh sesi; A=100,000: 50 dari 100 kueri ditemukan, 500 record cocok pada rekap seluruh sesi.

## 3. Ruang tambahan puncak saat mengurutkan seluruh A record (KB, tracemalloc, satu kali)

| A total | Daftar penunjuk A elemen | Merge Sort buatan sendiri | sorted() Timsort | 100x Rentang |
|---|---|---|---|---|
| 1,000 | 8 | 18 | 23 | 6.0 |
| 10,000 | 78 | 166 | 672 | 6.1 |
| 100,000 | 781 | 1687 | 7703 | 6.1 |

## 4. Jumlah pemeriksaan elemen pada n NIM unik terurut

| n | floor(log2 n)+1 | Binary terbaik | Binary rata-rata (ada) | Binary terburuk (ada) | Binary rata-rata (tak ada) | Binary terburuk (tak ada) | Linear terbaik | Linear rata-rata (ada, sampel) | Linear terburuk (ada) | Linear (tak ada) |
|---|---|---|---|---|---|---|---|---|---|---|
| 1,000 | 10 | 1 | 8.99 | 10 | 9.98 | 10 | 1 | 498 (sampel 200) | 1,000 | 1,000 |
| 10,000 | 14 | 1 | 12.36 | 14 | 13.36 | 14 | 1 | 4976 (sampel 200) | 10,000 | 10,000 |
| 100,000 | 17 | 1 | 15.69 | 17 | 16.69 | 17 | 1 | 49751 (sampel 200) | 100,000 | 100,000 |
