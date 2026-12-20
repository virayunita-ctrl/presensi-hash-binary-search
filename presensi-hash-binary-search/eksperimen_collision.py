"""
Lampiran I - Evaluasi collision dan skalabilitas Hash Table
Makalah: Presensi Mahasiswa Berbasis Hash Table dan Binary Search

Prasyarat: lampiran_trace_hash.py dan benchmark_eksperimen.py di folder yang sama.
Jalankan  : python3 eksperimen_collision.py
Keluaran  : hasil_collision.md, data_collision.csv, data_pertumbuhan.csv

DEFINISI (dipakai di tabel dan grafik)
  B               jumlah bucket (bilangan prima pertama >= N / alpha_target)
  alpha           N / B (faktor muat sebenarnya)
  bucket terisi   bucket dengan paling sedikit satu key
  collision       sebuah key yang, saat disisipkan, menemukan bucketnya sudah terisi.
                  Jumlah collision = N - bucket terisi (tidak bergantung urutan sisip).
                  Rasio collision = (N - bucket terisi) / N.
  panjang chain   jumlah node pada satu bucket
  pemeriksaan     jumlah perbandingan key pada antrean; berhasil = rata-rata posisi key
                  di antreannya, gagal = rata-rata panjang antrean yang ditelusuri
  Teori (simple uniform hashing): terisi = B(1 - e^-alpha); berhasil = 1 + alpha/2; gagal = alpha.

POLA NIM (10 digit; sintetis, tidak diklaim sebagai NIM nyata)
  acak        10 digit acak seragam; miss = 10 digit acak yang tidak ada.
  berurutan   2410000000 + i, i = 0..N-1; miss = bilangan berikutnya (N..N+99999).
  terstruktur AAPPUUUUUU, angkatan AA in 21..25, prodi PP in 10..19, nomor urut UUUUUU naik
              (urutan sisip: nomor urut terluar); miss = pola sama dengan nomor urut di
              atas maksimum.
"""

import csv
import gc
import math
import random
import statistics
import sys
import time
import tracemalloc

from benchmark_eksperimen import acak_nim, info_lingkungan, ukur
from lampiran_trace_hash import HashTable

UKURAN = (1000, 10000, 100000)
ALPHA = (0.5, 0.67, 1.0, 2.0)
POLA = ("acak", "berurutan", "terstruktur")
ULANG = 10
N_QUERY = 50
N_MISS_EMPIRIS = 20000
SEED = 42
CEK = (500, 1000, 2000, 4000, 8000, 16000, 32000, 64000, 100000)
BARIS = []


def cetak(teks=""):
    print(teks)
    BARIS.append(teks)


def kunci_pola(pola, n, rnd):
    if pola == "acak":
        data, s = [], set()
        while len(data) < n:
            k = acak_nim(rnd)
            if k not in s:
                s.add(k)
                data.append(k)
        return data
    if pola == "berurutan":
        return [f"{2410000000 + i}" for i in range(n)]
    out, urut = [], 1
    while len(out) < n:
        for ang in range(21, 26):
            for prodi in range(10, 20):
                out.append(f"{ang:02d}{prodi:02d}{urut:06d}")
                if len(out) == n:
                    return out
        urut += 1
    return out


def buat_miss(pola, n, rnd, himpunan, jumlah, urut_maks=None):
    hasil, dipakai = [], set()
    while len(hasil) < jumlah:
        if pola == "acak":
            q = acak_nim(rnd)
        elif pola == "berurutan":
            q = f"{2410000000 + n + rnd.randrange(100000)}"
        else:
            q = f"{rnd.randint(21, 25):02d}{rnd.randint(10, 19):02d}{urut_maks + 1 + rnd.randrange(5000):06d}"
        if q not in himpunan and q not in dipakai:
            dipakai.add(q)
            hasil.append(q)
    return hasil


def urut_maks_terstruktur(data):
    return max(int(k[4:]) for k in data)


def panjang_chain(t):
    hasil = []
    for i in range(t.size):
        c, node = 0, t.buckets[i]
        while node:
            c += 1
            node = node.next
        hasil.append(c)
    return hasil


def metrik(t, n, miss_empiris):
    pj = panjang_chain(t)
    B = t.size
    terisi = sum(1 for c in pj if c > 0)
    alpha = n / B
    gagal = statistics.mean(t.get_trace(q)[1] for q in miss_empiris)
    return dict(B=B, alpha=alpha, terisi=terisi, tabrakan=n - terisi, rasio_tabrakan=(n - terisi) / n,
                terisi_teori=B * (1 - math.exp(-alpha)), rasio_tabrakan_teori=(n - B * (1 - math.exp(-alpha))) / n,
                chain_rata_terisi=n / terisi, chain_maks=max(pj),
                sukses_rata=sum(c * (c + 1) / 2 for c in pj) / n, sukses_teori=1 + alpha / 2,
                gagal_rata=gagal, gagal_teori=alpha, bucket_chain_ge4=sum(1 for c in pj if c >= 4))


def waktu_query(t, data, miss_pool, rnd):
    hit_us, miss_us = [], []
    qs0 = rnd.sample(data, N_QUERY)
    ms0 = rnd.sample(miss_pool, N_QUERY)
    for _ in range(2):  # warm-up
        [t.get(q) for q in qs0]
        [t.get(q) for q in ms0]
    for _ in range(ULANG):
        hq, mq = rnd.sample(data, N_QUERY), rnd.sample(miss_pool, N_QUERY)
        for kelas, qs, simpan in (("hit", hq, hit_us), ("miss", mq, miss_us)):
            gc.collect()
            ns, res = ukur(lambda: [t.get(q) for q in qs])
            assert all((r is not None) == (kelas == "hit") for r in res)
            simpan.append(ns / N_QUERY / 1000)
    return hit_us, miss_us


def memori_tabel(data, factor):
    tracemalloc.start()
    a = tracemalloc.get_traced_memory()[0]
    t = HashTable(len(data), factor)
    for k in data:
        t.put(k, k)
    total = tracemalloc.get_traced_memory()[0] - a
    tracemalloc.stop()
    return total, sys.getsizeof(t.buckets)


def main():
    meta = info_lingkungan()
    cetak("# Hasil evaluasi collision dan skalabilitas")
    cetak()
    cetak("> Data berasal dari mesin yang menjalankan skrip. Angka makalah harus berasal dari run di perangkat penulis.")
    cetak()
    cetak(f"Lingkungan: {meta['cpu']}; {meta['jumlah_cpu_logis']} CPU logis; RAM {meta['ram']}; {meta['os']}; "
          f"{meta['implementasi_python']} {meta['python']}; timer time.perf_counter_ns. "
          f"Per konfigurasi: {ULANG} pengulangan x {N_QUERY} hit dan {N_QUERY} miss, 2 putaran warm-up, seed {SEED} + N.")
    cetak()
    cetak("Definisi: collision = key yang menemukan bucket sudah terisi saat disisipkan; jumlah = N - bucket terisi. "
          "Teori (simple uniform hashing): bucket terisi = B(1 - e^-alpha), pemeriksaan berhasil = 1 + alpha/2, gagal = alpha.")
    cetak()

    baris = []
    for pola in POLA:
        for n in UKURAN:
            rnd = random.Random(SEED + n)
            data = kunci_pola(pola, n, rnd)
            himpunan = set(data)
            um = urut_maks_terstruktur(data) if pola == "terstruktur" else None
            miss_pool = buat_miss(pola, n, rnd, himpunan, max(N_MISS_EMPIRIS, 2000), um)
            for a in ALPHA:
                faktor = 1.0 / a
                t = HashTable(n, faktor)
                for k in data:
                    t.put(k, k)
                m = metrik(t, n, miss_pool)
                hit_us, miss_us = waktu_query(t, data, miss_pool, rnd)
                mem_total = mem_bucket = ""
                if pola == "acak":
                    mem_total, mem_bucket = memori_tabel(data, faktor)
                baris.append(dict(pola=pola, N=n, alpha_target=a, **{k: (round(v, 4) if isinstance(v, float) else v)
                                                                  for k, v in m.items()},
                                  hit_us_mean=round(statistics.mean(hit_us), 4), hit_us_sd=round(statistics.stdev(hit_us), 4),
                                  miss_us_mean=round(statistics.mean(miss_us), 4), miss_us_sd=round(statistics.stdev(miss_us), 4),
                                  memori_total_bytes=mem_total, memori_bucket_bytes=mem_bucket))
    with open("data_collision.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(baris[0]))
        w.writeheader()
        w.writerows(baris)

    cetak("## 1. Faktor muat dan pola NIM")
    cetak()
    for n in UKURAN:
        cetak(f"**N = {n:,}**")
        cetak()
        cetak("| Pola | alpha target | B | alpha | Bucket terisi (teori) | Collision (rasio; teori) | Chain rata-rata (terisi) | "
              "Chain maks | Pemeriksaan berhasil (teori) | Pemeriksaan gagal (teori) | Hit us/query | Miss us/query |")
        cetak("|---|---|---|---|---|---|---|---|---|---|---|---|")
        for r in [r for r in baris if r["N"] == n]:
            cetak(f"| {r['pola']} | {r['alpha_target']} | {r['B']:,} | {r['alpha']:.3f} | "
                  f"{r['terisi']:,} ({r['terisi_teori']:,.0f}) | {r['tabrakan']:,} ({r['rasio_tabrakan']:.3f}; {r['rasio_tabrakan_teori']:.3f}) | "
                  f"{r['chain_rata_terisi']:.2f} | {r['chain_maks']} | {r['sukses_rata']:.3f} ({r['sukses_teori']:.3f}) | "
                  f"{r['gagal_rata']:.3f} ({r['gagal_teori']:.3f}) | {r['hit_us_mean']:.3f} +- {r['hit_us_sd']:.3f} | "
                  f"{r['miss_us_mean']:.3f} +- {r['miss_us_sd']:.3f} |")
        cetak()
    cetak("## 2. Memori tabel menurut faktor muat (pola acak, tracemalloc, satu kali)")
    cetak()
    cetak("| N | alpha target | Total (KB) | Array bucket (KB) | Node (KB) | Byte per elemen |")
    cetak("|---|---|---|---|---|---|")
    for r in [r for r in baris if r["pola"] == "acak"]:
        cetak(f"| {r['N']:,} | {r['alpha_target']} | {r['memori_total_bytes'] / 1024:,.0f} | "
              f"{r['memori_bucket_bytes'] / 1024:,.0f} | {(r['memori_total_bytes'] - r['memori_bucket_bytes']) / 1024:,.0f} | "
              f"{r['memori_total_bytes'] / r['N']:.1f} |")
    cetak()

    # ---- pertumbuhan tanpa rehashing ----
    rnd = random.Random(SEED + 7)
    semua = kunci_pola("acak", max(CEK), rnd)
    himp = set(semua)
    miss_pool = buat_miss("acak", max(CEK), rnd, himp, 20000)
    tetap = HashTable(1000)
    terpasang = 0
    tumbuh = []
    for cp in CEK:
        for k in semua[terpasang:cp]:
            tetap.put(k, k)
        terpasang = cp
        data = semua[:cp]
        build = []
        for _ in range(3):
            gc.collect()
            ns, prop = ukur(lambda: _bangun(data))
            build.append(ns / 1e6)
        for nama, t in (("kapasitas_tetap", tetap), ("kapasitas_proporsional", prop)):
            m = metrik(t, cp, miss_pool)
            hit_us, miss_us = waktu_query(t, data, miss_pool, rnd)
            tumbuh.append(dict(A=cp, tabel=nama, B=m["B"], alpha=round(m["alpha"], 4), chain_maks=m["chain_maks"],
                               sukses_rata=round(m["sukses_rata"], 4), gagal_rata=round(m["gagal_rata"], 4),
                               hit_us_mean=round(statistics.mean(hit_us), 4), hit_us_sd=round(statistics.stdev(hit_us), 4),
                               miss_us_mean=round(statistics.mean(miss_us), 4), miss_us_sd=round(statistics.stdev(miss_us), 4),
                               rebuild_ms=round(statistics.mean(build), 3) if nama == "kapasitas_proporsional" else ""))
    with open("data_pertumbuhan.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(tumbuh[0]))
        w.writeheader()
        w.writerows(tumbuh)
    cetak("## 3. Pertumbuhan riwayat: kapasitas tetap (dibuat untuk 1.000 data, tanpa rehashing) vs proporsional (alpha ~ 0,67)")
    cetak()
    cetak("| A | Tabel | B | alpha | Chain maks | Pemeriksaan berhasil | Pemeriksaan gagal | Hit us/query | Miss us/query | Bangun ulang (ms) |")
    cetak("|---|---|---|---|---|---|---|---|---|---|")
    for r in tumbuh:
        cetak(f"| {r['A']:,} | {r['tabel']} | {r['B']:,} | {r['alpha']:.2f} | {r['chain_maks']} | {r['sukses_rata']:.2f} | "
              f"{r['gagal_rata']:.2f} | {r['hit_us_mean']:.3f} +- {r['hit_us_sd']:.3f} | "
              f"{r['miss_us_mean']:.3f} +- {r['miss_us_sd']:.3f} | {r['rebuild_ms']} |")
    cetak()
    with open("hasil_collision.md", "w", encoding="utf-8") as f:
        f.write("\n".join(BARIS) + "\n")


def _bangun(data):
    t = HashTable(len(data))
    for k in data:
        t.put(k, k)
    return t


if __name__ == "__main__":
    main()
