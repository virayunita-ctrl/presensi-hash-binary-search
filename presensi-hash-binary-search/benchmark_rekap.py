"""
Lampiran E - Benchmark rekap aktual (bukan hanya lookup master NIM)
Makalah: Presensi Mahasiswa Berbasis Hash Table dan Binary Search

Prasyarat: lampiran_trace_hash.py, uji_key_gabungan.py, presensi_lengkap.py
Jalankan  : python3 benchmark_rekap.py
Keluaran  : layar dan hasil_benchmark_rekap.md

Data: A record presensi total = M mahasiswa x K=10 sesi (setiap mahasiswa hadir
di setiap sesi), dibuat lewat Sistem.kirim() sehingga record sama dengan yang
dihasilkan prototipe. NIM acak 10 digit (seed 42), urutan masuk diacak.
Per kueri: 100 NIM (50 terdaftar, 50 tidak), seperti benchmark lookup di makalah.
Waktu: time.perf_counter, rata-rata dari beberapa pengulangan (lihat kolom).
"""

import math
import platform
import random
import statistics
import sys
import time
import tracemalloc
from datetime import timedelta

from presensi_lengkap import (HARI, Sistem, cari_binary, cari_linear, cari_rentang,
                              kunci_urut, kunci_urut_rekap, merge_sort)
from uji_key_gabungan import make_key

K = 10
SEED = 42
N_KUERI = 100
UKURAN = [(1000, 10), (10000, 10), (100000, 10)]  # (A total record, pengulangan)
BARIS = []


def cetak(teks=""):
    print(teks)
    BARIS.append(teks)


def ukur(fn, ulang):
    waktu, keluaran = [], None
    for _ in range(ulang):
        t0 = time.perf_counter()
        keluaran = fn()
        waktu.append((time.perf_counter() - t0) * 1000)
    return statistics.mean(waktu), keluaran


def bangun(A):
    M = A // K
    rnd = random.Random(SEED)
    pool = set()
    while len(pool) < M:
        pool.add("".join(rnd.choice("0123456789") for _ in range(10)))
    nims = sorted(pool)
    rnd.shuffle(nims)
    sesi = [{"id": f"MK001-S{j:02d}", "matkul": "Algoritma",
             "buka": HARI + timedelta(days=j, hours=8),
             "batas": HARI + timedelta(days=j, hours=8, minutes=15),
             "tutup": HARI + timedelta(days=j, hours=9)} for j in range(K)]
    s = Sistem([(n, f"Mhs {i}") for i, n in enumerate(nims)], sesi, perkiraan_presensi=A)
    berhasil = 0
    for sd in sesi:
        urutan = list(nims)
        rnd.shuffle(urutan)
        for i, nim in enumerate(urutan):
            if s.kirim(nim, sd["id"], sd["buka"] + timedelta(seconds=i % 900)).startswith("Absensi Berhasil"):
                berhasil += 1
    assert berhasil == A, (berhasil, A)
    ada = set(nims)
    kueri = rnd.sample(nims, N_KUERI // 2)
    while len(kueri) < N_KUERI:
        q = "".join(rnd.choice("0123456789") for _ in range(10))
        if q not in ada:
            kueri.append(q)
    return s, sesi, kueri


def puncak_memori_kb(fn):
    tracemalloc.start()
    dasar = tracemalloc.get_traced_memory()[0]
    tracemalloc.reset_peak()
    fn()
    puncak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    return (puncak - dasar) / 1024


def benchmark(A, ulang):
    s, sesi, kueri = bangun(A)
    sid = sesi[K // 2]["id"]
    R = A // K
    hasil = {"A": A, "R": R, "B": s.presensi.size, "ulang": ulang}

    # ---------------- rekap satu sesi (NIM unik dalam sesi) ----------------
    hasil["s_scan"], catatan = ukur(lambda: s.catatan_sesi(sid), ulang)
    hasil["s_merge"], rek_m = ukur(lambda: merge_sort(catatan, kunci_urut), ulang)
    hasil["s_tim"], rek_t = ukur(lambda: sorted(catatan, key=kunci_urut), ulang)
    assert len(rek_m) == len(rek_t) == R and all(a is b for a, b in zip(rek_m, rek_t))
    hasil["s_binary"], r_b = ukur(lambda: [cari_binary(rek_m, q) for q in kueri], ulang)
    hasil["s_linear"], r_l = ukur(lambda: [cari_linear(catatan, q) for q in kueri], ulang)
    hasil["s_hash"], r_h = ukur(lambda: [s.presensi.get(make_key(q, sid)) for q in kueri], ulang)
    assert all(b is l is h for b, l, h in zip(r_b, r_l, r_h))  # hasil identik
    hasil["s_ditemukan"] = sum(x is not None for x in r_b)

    # ---------------- rekap seluruh sesi (NIM tidak unik) -----------------
    hasil["g_scan"], semua = ukur(s.semua_catatan, ulang)
    hasil["g_merge"], rg_m = ukur(lambda: merge_sort(semua, kunci_urut_rekap), ulang)
    hasil["g_tim"], rg_t = ukur(lambda: sorted(semua, key=kunci_urut_rekap), ulang)
    assert len(rg_m) == len(rg_t) == A and all(a is b for a, b in zip(rg_m, rg_t))
    hasil["g_rentang"], r_r = ukur(lambda: [cari_rentang(rg_m, q) for q in kueri], ulang)
    hasil["g_linear"], r_gl = ukur(lambda: [[r for r in semua if r["nim"] == q] for q in kueri], ulang)
    hasil["g_hash"], r_gh = ukur(
        lambda: [[x for x in (s.presensi.get(make_key(q, sd["id"])) for sd in sesi) if x] for q in kueri], ulang)
    for a, b, c in zip(r_r, r_gl, r_gh):  # himpunan record identik
        assert {id(x) for x in a} == {id(x) for x in b} == {id(x) for x in c}
    hasil["g_cocok"] = sum(len(x) for x in r_r)

    # ---------------- memori (satu kali, dengan tracemalloc) --------------
    hasil["m_merge"] = puncak_memori_kb(lambda: merge_sort(semua, kunci_urut_rekap))
    hasil["m_tim"] = puncak_memori_kb(lambda: sorted(semua, key=kunci_urut_rekap))
    hasil["m_binary"] = puncak_memori_kb(lambda: [cari_rentang(rg_m, q) for q in kueri])
    hasil["m_daftar"] = len(semua) * 8 / 1024  # satu daftar penunjuk 8 byte
    return hasil


def jumlah_pemeriksaan(n):
    """Pemeriksaan elemen pada n NIM unik terurut: Binary (semua) dan Linear (sampel)."""
    data = [{"nim": f"{i:010d}"} for i in range(n)]
    biner_ada, biner_tak = [], []
    for i in range(n):
        h = [0]
        cari_binary(data, data[i]["nim"], h)
        biner_ada.append(h[0])
        h = [0]
        cari_binary(data, f"{i:010d}5", h)  # NIM tak ada di antara dua elemen
        biner_tak.append(h[0])
    langkah = max(1, n // 200)
    linear_ada = []
    for i in range(0, n, langkah):
        h = [0]
        cari_linear(data, data[i]["nim"], h)
        linear_ada.append(h[0])
    h = [0]
    cari_linear(data, data[-1]["nim"], h)  # terburuk NIM ada: elemen terakhir
    l_terburuk = h[0]
    h = [0]
    cari_linear(data, "x", h)
    return dict(n=n, lg=math.floor(math.log2(n)) + 1,
                b_min=min(biner_ada), b_avg=statistics.mean(biner_ada), b_max=max(biner_ada),
                bt_avg=statistics.mean(biner_tak), bt_max=max(biner_tak),
                l_min=min(linear_ada), l_avg=statistics.mean(linear_ada), l_max=l_terburuk,
                l_gagal=h[0], sampel=len(linear_ada))


def main():
    cetak("# Hasil benchmark rekap aktual")
    cetak()
    cetak(f"Python {platform.python_version()} pada {platform.system()} {platform.machine()}; "
          f"K={K} sesi; {N_KUERI} kueri (50 terdaftar, 50 tidak); seed {SEED}. "
          "Angka mutlak bergantung perangkat; yang penting adalah pola pertumbuhan.")
    cetak()

    semua_hasil = [benchmark(A, u) for A, u in UKURAN]

    cetak("## 1. Rekap satu sesi (R = A/10 record, NIM unik) - waktu dalam ms")
    cetak()
    cetak("| A total | R per sesi | ulang | Saring sesi (scan) | Merge Sort | sorted() Timsort | "
          "100x Binary | 100x Linear | 100x Hash langsung |")
    cetak("|---|---|---|---|---|---|---|---|---|")
    for h in semua_hasil:
        cetak(f"| {h['A']:,} | {h['R']:,} | {h['ulang']} | {h['s_scan']:.2f} | {h['s_merge']:.2f} | "
              f"{h['s_tim']:.2f} | {h['s_binary']:.3f} | {h['s_linear']:.2f} | {h['s_hash']:.3f} |")
    cetak()
    cetak("## 2. Rekap seluruh sesi (NIM tidak unik; urut menurut NIM, sesi) - waktu dalam ms")
    cetak()
    cetak("| A total | ulang | Kumpulkan semua | Merge Sort | sorted() Timsort | "
          "100x Rentang (2 Binary) | 100x Linear (saring) | 100x Hash (K lookup/NIM) |")
    cetak("|---|---|---|---|---|---|---|---|")
    for h in semua_hasil:
        cetak(f"| {h['A']:,} | {h['ulang']} | {h['g_scan']:.2f} | {h['g_merge']:.2f} | {h['g_tim']:.2f} | "
              f"{h['g_rentang']:.3f} | {h['g_linear']:.2f} | {h['g_hash']:.3f} |")
    cetak()
    cetak("Verifikasi hasil identik pada setiap ukuran: Binary = Linear = Hash (satu sesi) dan "
          "Rentang = Linear = Hash (seluruh sesi) lolos assertion; "
          + "; ".join(f"A={h['A']:,}: {h['s_ditemukan']} dari {N_KUERI} kueri ditemukan, "
                      f"{h['g_cocok']} record cocok pada rekap seluruh sesi" for h in semua_hasil) + ".")
    cetak()
    cetak("## 3. Ruang tambahan puncak saat mengurutkan seluruh A record (KB, tracemalloc, satu kali)")
    cetak()
    cetak("| A total | Daftar penunjuk A elemen | Merge Sort buatan sendiri | sorted() Timsort | 100x Rentang |")
    cetak("|---|---|---|---|---|")
    for h in semua_hasil:
        cetak(f"| {h['A']:,} | {h['m_daftar']:.0f} | {h['m_merge']:.0f} | {h['m_tim']:.0f} | {h['m_binary']:.1f} |")
    cetak()
    cetak("## 4. Jumlah pemeriksaan elemen pada n NIM unik terurut")
    cetak()
    cetak("| n | floor(log2 n)+1 | Binary terbaik | Binary rata-rata (ada) | Binary terburuk (ada) | "
          "Binary rata-rata (tak ada) | Binary terburuk (tak ada) | Linear terbaik | "
          "Linear rata-rata (ada, sampel) | Linear terburuk (ada) | Linear (tak ada) |")
    cetak("|---|---|---|---|---|---|---|---|---|---|---|")
    for n in (1000, 10000, 100000):
        c = jumlah_pemeriksaan(n)
        cetak(f"| {n:,} | {c['lg']} | {c['b_min']} | {c['b_avg']:.2f} | {c['b_max']} | {c['bt_avg']:.2f} | "
              f"{c['bt_max']} | {c['l_min']} | {c['l_avg']:.0f} (sampel {c['sampel']}) | {c['l_max']:,} | {c['l_gagal']:,} |")
    with open("hasil_benchmark_rekap.md", "w", encoding="utf-8") as f:
        f.write("\n".join(BARIS) + "\n")


if __name__ == "__main__":
    main()
