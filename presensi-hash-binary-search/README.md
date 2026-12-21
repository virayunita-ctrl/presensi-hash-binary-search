# Evaluasi empiris Hash Table dan Binary Search pada prototipe presensi mahasiswa

Skrip, data mentah, dan hasil untuk naskah **"Evaluasi Empiris Hash Table dan Binary Search pada Prototipe Presensi Mahasiswa"**
(Reuben Ezera Agoes, Vira Yunita, Riny Nurhajati; Program Studi Informatika, Universitas Pembangunan Jaya).
Penulis ketiga sekaligus dosen pengampu: Riny Nurhajati, S.T., M.T.I.
Naskah: *(tautan ditambahkan setelah naskah terbit atau diterima)*.

*English summary:* an in-memory student-attendance prototype (Python) and the scripts used to measure lookup, preprocessing,
memory, load factor, collision, and recap costs of a chained hash table, binary search, and linear search.
Raw data from the authors' run are in `hasil_run_penulis/` (Tables 4–7, 10, 11) and `hasil_run_baru/` (Revision 2 re-measurement: Tables 8, 9, 12, 13 and Fig. 1).

## Isi repositori

| Berkas | Fungsi |
|---|---|
| `lampiran_trace_hash.py` | Kelas `HashTable` (chaining, hash polinomial basis 131) dan trace pemeriksaan |
| `uji_key_gabungan.py` | Encoding key NIM + ID sesi, leading zero, collision, `put()`, simulasi interleaving |
| `presensi_lengkap.py` | Prototipe presensi: status, lampiran, verifikasi, Alpa, jendela waktu, Merge Sort, Binary Search, pencarian rentang |
| `uji_fungsional.py` | 88 kasus uji fungsional dengan waktu injeksi deterministik |
| `benchmark_eksperimen.py` | Benchmark lookup (hit/miss terpisah, warm-up, urutan acak, expected independen) |
| `benchmark_biaya.py` | Biaya preprocessing, memori, titik impas, operasi key gabungan, latensi `kirim()` |
| `eksperimen_collision.py` | Faktor muat, pola NIM, collision, pertumbuhan tanpa rehashing |
| `benchmark_rekap.py` | Biaya rekap satu sesi dan seluruh sesi |
| `buat_grafik.py` | Grafik dari CSV hasil `benchmark_biaya.py` dan `eksperimen_collision.py` |
| `hasil_run_penulis/` | Run awal penulis: sumber Table 4–7, 10, 11 dan Fig. 2–4; data biaya, rekap, dan presensi di dalamnya adalah hasil Revisi 1 |
| `hasil_run_baru/` | Pengukuran ulang Revisi 2: sumber Table 8, 9, 12, 13 dan Fig. 1 |
| `arsip_lama/` | Skrip `benchmark_biaya.py` dan `benchmark_rekap.py` versi Revisi 1 |

## Cara menjalankan

Python 3.9 atau lebih baru. Semua skrip ada di satu folder dan saling mengimpor; jalankan dari folder tersebut. Keluaran ditulis ke folder saat ini.
Grafik memerlukan `pip install matplotlib`.

```
python uji_key_gabungan.py
python presensi_lengkap.py
python uji_fungsional.py
python benchmark_eksperimen.py
python benchmark_biaya.py
python eksperimen_collision.py
python benchmark_rekap.py
python buat_grafik.py
```

`buat_grafik.py` membaca `data_biaya_*.csv`, `data_collision.csv`, dan `data_pertumbuhan.csv` dari folder saat ini. Untuk membuat ulang grafik dari data penulis
tanpa mengukur ulang, salin `data_biaya_*.csv` dari `hasil_run_baru/` serta `data_collision.csv` dan `data_pertumbuhan.csv` dari `hasil_run_penulis/` ke folder skrip, lalu jalankan `python buat_grafik.py`.
Disarankan menjalankan pengukuran di salinan folder agar `hasil_run_penulis/` dan `hasil_run_baru/` tidak tertimpa.

## Lingkungan pengukuran data penulis

Laptop, AMD Ryzen 7 7735HS with Radeon Graphics (3,20 GHz; `AMD64 Family 25 Model 68 Stepping 1`, 16 CPU logis), RAM 16 GB (15,2 GB dapat dipakai),
Windows 11 (10.0.26300), CPython 3.13.14, power mode Best performance, charger terpasang, peramban terbuka; tanpa pembaruan Windows, antivirus, atau sinkronisasi
cloud yang diketahui berjalan (dilaporkan penulis, tidak dipantau dengan alat). Detail yang dicatat otomatis ada di `hasil_run_penulis/metadata_eksperimen.json`.

## Pemetaan hasil ke naskah

| Naskah | Sumber |
|---|---|
| Table 4 | `hasil_run_penulis/trace_hash_keluaran.txt` |
| Table 5 | `hasil_run_penulis/hasil_uji_fungsional.csv`, `hasil_run_penulis/hasil_uji_fungsional.md`, `hasil_run_penulis/output_test_runner.txt` |
| Table 6, Table 7 | `hasil_run_penulis/data_mentah_long.csv`, `hasil_run_penulis/data_mentah_wide.csv`, `hasil_run_penulis/hasil_eksperimen.md` |
| Fig. 1, Table 8, Table 9 | `hasil_run_baru/data_biaya_preproses.csv`, `hasil_run_baru/data_biaya_lookup.csv`, `hasil_run_baru/data_biaya_memori.csv`, `hasil_run_baru/data_biaya_amortisasi.csv`, `hasil_run_baru/hasil_biaya.md` |
| Table 10, Fig. 2, Fig. 3 | `hasil_run_penulis/data_collision.csv`, `hasil_run_penulis/hasil_collision.md` |
| Table 11, Fig. 4 | `hasil_run_penulis/data_pertumbuhan.csv` |
| Table 12 | `hasil_run_baru/hasil_benchmark_rekap.md` |
| Table 13 | `hasil_run_baru/data_biaya_presensi.csv`, `hasil_run_baru/data_biaya_presensi_ringkas.json`, `hasil_run_baru/data_biaya_presensi_memori.json` |

Catatan pemetaan: Table 6 dan Table 7 berasal dari `benchmark_eksperimen.py` (100 pencarian, 50 hit dan 50 miss dengan batch hit dan miss terpisah, 10 pengulangan).
Table 8, Table 9, dan Fig. 1 berasal dari `benchmark_biaya.py` (query yang sama dibangkitkan ulang tiap pengulangan, tetapi hit dan miss digabung dalam satu batch yang diacak).
Karena dua percobaan terpisah, waktu per pencarian tidak identik; bandingkan Table 6 (ms per 100 pencarian, bagi 100 lalu kali 1.000 untuk µs) dengan Table 8 (µs per pencarian).
Revisi 2: pengukuran preprocessing, lookup (`benchmark_biaya.py`), rekap (`benchmark_rekap.py`), dan `put()` key gabungan memakai 10 pengulangan pada setiap ukuran.
Kasus regresi ID sesi `None` adalah `VL-3` (`uji_fungsional.py` baris 208; baris hasil di `hasil_uji_fungsional.csv`).


## Catatan dan batasan

- NIM pada eksperimen bersifat sintetis (acak, berurutan, dan terstruktur); bukan NIM nyata.
- Seluruh struktur diimplementasikan dalam Python murni (in-memory); `dict` bawaan hanya dipakai sebagai acuan.
- Angka mutlak bergantung perangkat; hasil Anda akan berbeda. Yang dibandingkan adalah pola pertumbuhannya.
- Hasil tidak membuktikan latensi presensi end-to-end maupun ketahanan akses serentak. Autentikasi, penyimpanan permanen, dan pencegahan titip absen di luar cakupan.

## Lisensi

*Belum ditentukan.* Tanpa lisensi, hak cipta tetap pada penulis dan orang lain tidak berhak memakai ulang kode. Pilih lisensi (misalnya MIT untuk kode dan CC BY 4.0 untuk data)
setelah berdiskusi dengan dosen pembimbing, lalu tambahkan berkas `LICENSE`.
