"""
Lampiran H - Biaya preprocessing, memori, amortisasi, dan key gabungan presensi
Makalah: Presensi Mahasiswa Berbasis Hash Table dan Binary Search

Prasyarat: lampiran_trace_hash.py, uji_key_gabungan.py, presensi_lengkap.py,
           benchmark_eksperimen.py di folder yang sama.
Jalankan  : python3 benchmark_biaya.py

Keluaran  : hasil_biaya.md, data_biaya_preproses.csv, data_biaya_lookup.csv,
            data_biaya_memori.csv, data_biaya_amortisasi.csv, data_biaya_presensi.csv

Yang diukur (semua dalam Python murni, kecuali baris acuan 'dict'):
  1. Preprocessing: sorted() (Timsort), merge sort buatan sendiri, pembangunan
     HashTable buatan sendiri (N kali put), dan dict bawaan sebagai ACUAN.
  2. Lookup: waktu 100 pencarian (50 hit + 50 miss) per metode, dipisah dari preprocessing.
  3. Memori: tracemalloc pada struktur yang dibangun dari NIM yang sama
     (string NIM dihitung sekali sebagai data dasar dan tidak dihitung ulang).
  4. Amortisasi: T_total(Q) = T_preproses + Q x t_lookup, dihitung dari rata-rata terukur.
     Ini perhitungan dari hasil ukur terpisah, BUKAN pengukuran end-to-end.
  5. Key gabungan presensi: make_key, put, get hit/miss, dan latensi kirim() di dalam proses
     (tanpa jaringan, UI, atau basis data).
"""

import csv
import gc
import json
import random
import statistics
import sys
import time
import tracemalloc
from datetime import timedelta

from benchmark_eksperimen import acak_nim, biner, buat_kueri, info_lingkungan, linear, ukur
from lampiran_trace_hash import HashTable
from presensi_lengkap import HARI, Sistem, merge_sort
from uji_key_gabungan import make_key

UKURAN = (1000, 3000, 10000, 30000, 100000)
UKURAN_PRESENSI = (1000, 10000, 100000)
ULANG_LOOKUP = 10
SEED = 42
Q_LIST = (1, 10, 100, 1000, 10000, 100000)
BARIS = []


def cetak(teks=""):
    print(teks)
    BARIS.append(teks)


def stat_ms(ns):
    ms = [v / 1e6 for v in ns]
    return dict(n=len(ms), mean=statistics.mean(ms), median=statistics.median(ms),
                sd=statistics.stdev(ms) if len(ms) > 1 else 0.0, min=min(ms), max=max(ms))


def persentil(nilai, p):
    s = sorted(nilai)
    return s[min(len(s) - 1, int(round(p / 100 * (len(s) - 1))))]


def tulis_csv(nama, baris):
    with open(nama, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(baris[0]))
        w.writeheader()
        w.writerows(baris)


# --------------------------------------------------------------------------
def bangun_hash(data):
    t = HashTable(len(data))
    for k in data:
        t.put(k, k)
    return t


def bangkitkan(n):
    rnd = random.Random(SEED + n)
    data, himpunan = [], set()
    while len(data) < n:
        k = acak_nim(rnd)
        if k not in himpunan:
            himpunan.add(k)
            data.append(k)
    return rnd, data, himpunan


# ---- 1. preprocessing ------------------------------------------------------
def ukur_preproses(n, data):
    ulang = 10 if n <= 10000 else 5
    aksi = (("sort_timsort", lambda: sorted(data)),
            ("sort_merge_buatan", lambda: merge_sort(data, lambda x: x)),
            ("build_hash_buatan", lambda: bangun_hash(data)),
            ("build_dict_acuan", lambda: {k: k for k in data}))
    hasil = {}
    for nama, fn in aksi:
        fn()  # warm-up satu kali, dibuang
        obs = []
        for _ in range(ulang):
            gc.collect()
            ns, _ = ukur(fn)
            obs.append(ns)
        hasil[nama] = obs
    return hasil


# ---- 2. lookup -------------------------------------------------------------
def ukur_lookup(n, data, himpunan, rnd):
    terurut = sorted(data)
    tabel = bangun_hash(data)
    d = {k: k for k in data}
    f = {"linear": lambda qs: [linear(data, q) is not None for q in qs],
         "binary": lambda qs: [biner(terurut, q) is not None for q in qs],
         "hash": lambda qs: [tabel.get(q) is not None for q in qs],
         "dict_acuan": lambda qs: [d.get(q) is not None for q in qs]}
    hw, mw, _ = buat_kueri(rnd, data, himpunan, n)
    for _ in range(2):
        for m in f:
            f[m](hw + mw)
    baris = []
    for ulang in range(1, ULANG_LOOKUP + 1):
        hit, miss, _ = buat_kueri(rnd, data, himpunan, n)
        qs = hit + miss
        rnd.shuffle(qs)
        harapan = [q in himpunan for q in qs]  # expected independen (set Python)
        urutan = list(f)
        rnd.shuffle(urutan)
        gc.collect()
        for m in urutan:
            ns, res = ukur(lambda: f[m](qs))
            assert res == harapan, f"hasil {m} tidak sama dengan expected (N={n})"
            baris.append(dict(N=n, metode=m, ulangan=ulang, batch_ns=ns, jumlah_query=len(qs)))
    return baris


# ---- 3. memori --------------------------------------------------------------
def ukur_memori(n, data):
    hasil = {"data_dasar": sys.getsizeof(data) + sum(sys.getsizeof(k) for k in data)}
    tracemalloc.start()
    a = tracemalloc.get_traced_memory()[0]
    terurut = sorted(data)
    hasil["salinan_terurut"] = tracemalloc.get_traced_memory()[0] - a
    del terurut
    a = tracemalloc.get_traced_memory()[0]
    t = bangun_hash(data)
    hasil["hash_table_buatan"] = tracemalloc.get_traced_memory()[0] - a
    hasil["hash_bucket_array"] = sys.getsizeof(t.buckets)
    del t
    a = tracemalloc.get_traced_memory()[0]
    d = {k: k for k in data}
    hasil["dict_acuan"] = tracemalloc.get_traced_memory()[0] - a
    del d
    tracemalloc.stop()
    return hasil


# ---- 4. amortisasi ----------------------------------------------------------
def amortisasi(n, pre, lk):
    t = {m: statistics.mean(r["batch_ns"] for r in lk if r["metode"] == m) / lk[0]["jumlah_query"] / 1e6
         for m in ("linear", "binary", "hash", "dict_acuan")}  # ms per query
    T = {k: statistics.mean(v) / 1e6 for k, v in pre.items()}  # ms
    garis = {"linear": (0.0, t["linear"]),
             "binary_sorted": (T["sort_timsort"], t["binary"]),
             "binary_merge_buatan": (T["sort_merge_buatan"], t["binary"]),
             "hash_buatan": (T["build_hash_buatan"], t["hash"]),
             "dict_acuan": (T["build_dict_acuan"], t["dict_acuan"])}
    baris = [dict(N=n, Q=q, metode=m, total_ms=p + q * u) for m, (p, u) in garis.items() for q in Q_LIST]
    impas = {}
    for m in ("binary_sorted", "binary_merge_buatan", "hash_buatan", "dict_acuan"):
        p, u = garis[m]
        impas[m] = p / (t["linear"] - u) if t["linear"] > u else float("inf")
    if t["binary"] > t["hash"]:
        impas["hash_vs_binary_sorted"] = (garis["hash_buatan"][0] - garis["binary_sorted"][0]) / (t["binary"] - t["hash"])
    return t, T, baris, impas


# ---- 5. key gabungan presensi --------------------------------------------------
def siapkan_presensi(A):
    K = 10
    M = A // K
    rnd = random.Random(SEED + A + 1)
    nims, seen = [], set()
    while len(nims) < M:
        k = acak_nim(rnd)
        if k not in seen:
            seen.add(k)
            nims.append(k)
    sesi = [{"id": f"MK001-S{j:02d}", "matkul": "Algoritma",
             "buka": HARI + timedelta(days=j, hours=8),
             "batas": HARI + timedelta(days=j, hours=8, minutes=15),
             "tutup": HARI + timedelta(days=j, hours=9)} for j in range(K)]
    return rnd, nims, seen, sesi


def ukur_presensi(A):
    rnd, nims, seen, sesi = siapkan_presensi(A)
    s = Sistem([(n, f"Mhs {i}") for i, n in enumerate(nims)], sesi, perkiraan_presensi=A)
    lat, pasangan = [], []
    for sd in sesi:  # GC tetap menyala: ini latensi pemanggilan yang realistis
        urutan = list(nims)
        rnd.shuffle(urutan)
        for i, nim in enumerate(urutan):
            w = sd["buka"] + timedelta(seconds=i % 900)
            t0 = time.perf_counter_ns()
            pesan = s.kirim(nim, sd["id"], w)
            lat.append(time.perf_counter_ns() - t0)
            assert pesan.startswith("Absensi Berhasil")
            pasangan.append((nim, sd["id"]))
    blok = min(1000, A // 10)
    n_uji = min(1000, A)

    dup = []
    for nim, sid in rnd.sample(pasangan, n_uji):
        t0 = time.perf_counter_ns()
        pesan = s.kirim(nim, sid, sesi[0]["buka"])
        dup.append(time.perf_counter_ns() - t0)
        assert pesan.startswith("Anda Sudah")
    tak = []
    for _ in range(n_uji):
        q = acak_nim(rnd)
        while q in seen:
            q = acak_nim(rnd)
        t0 = time.perf_counter_ns()
        pesan = s.kirim(q, sesi[0]["id"], sesi[0]["buka"])
        tak.append(time.perf_counter_ns() - t0)
        assert pesan == "NIM Tidak Terdaftar"

    def ringkas(ns):
        us = [v / 1000 for v in ns]
        return dict(n=len(us), mean_us=statistics.mean(us), median_us=statistics.median(us),
                    p95_us=persentil(us, 95), p99_us=persentil(us, 99), max_us=max(us))

    hasil = {"kirim_sukses_awal": ringkas(lat[:blok]), "kirim_sukses_akhir": ringkas(lat[-blok:]),
             "kirim_duplikat": ringkas(dup), "kirim_nim_tak_terdaftar": ringkas(tak)}

    # operasi dasar pada key gabungan
    keys = [make_key(n, sid) for n, sid in pasangan]
    mk = []
    for _ in range(5):
        gc.disable()
        t0 = time.perf_counter_ns()
        for n, sid in pasangan:
            make_key(n, sid)
        mk.append((time.perf_counter_ns() - t0) / A)
        gc.enable()
    recs = [{"nim": n, "sesi": sid} for n, sid in pasangan]
    puts = []
    for _ in range(3 if A >= 100000 else 5):
        t2 = HashTable(A)
        gc.collect()
        gc.disable()
        t0 = time.perf_counter_ns()
        for k, r in zip(keys, recs):
            t2.put(k, r)
        puts.append((time.perf_counter_ns() - t0) / A)
        gc.enable()
    hasil["make_key_ns_per_panggilan"] = statistics.mean(mk)
    hasil["put_ns_per_insert"] = dict(mean=statistics.mean(puts), min=min(puts), n=len(puts))
    hit_us, miss_us, hit_mk_us = [], [], []
    for _ in range(10):
        hq = [keys[i] for i in rnd.sample(range(A), 50)]
        mq = [make_key(rnd.choice(nims), "MK001-S99") for _ in range(50)]
        for kelas, qs, simpan in (("hit", hq, hit_us), ("miss", mq, miss_us)):
            ns, res = ukur(lambda: [s.presensi.get(q) for q in qs])
            assert all((r is not None) == (kelas == "hit") for r in res)
            simpan.append(ns / len(qs) / 1000)
        pq = [pasangan[i] for i in rnd.sample(range(A), 50)]
        ns, _ = ukur(lambda: [s.presensi.get(make_key(n, sid)) for n, sid in pq])
        hit_mk_us.append(ns / 50 / 1000)
    f = lambda v: dict(mean_us=statistics.mean(v), sd_us=statistics.stdev(v), n=len(v))
    hasil["get_hit_us"], hasil["get_miss_us"] = f(hit_us), f(miss_us)
    hasil["get_hit_termasuk_make_key_us"] = f(hit_mk_us)
    hasil["alpha_presensi"] = A / s.presensi.size
    hasil["bucket_presensi"] = s.presensi.size
    return hasil


def ukur_memori_presensi(A):
    rnd, nims, seen, sesi = siapkan_presensi(A)
    mhs = [(n, f"Mhs {i}") for i, n in enumerate(nims)]
    jadwal = []
    for sd in sesi:
        urutan = list(nims)
        rnd.shuffle(urutan)
        jadwal.append(urutan)
    tracemalloc.start()
    a = tracemalloc.get_traced_memory()[0]
    s = Sistem(mhs, sesi, perkiraan_presensi=A)
    b = tracemalloc.get_traced_memory()[0]
    for sd, urutan in zip(sesi, jadwal):
        for i, nim in enumerate(urutan):
            s.kirim(nim, sd["id"], sd["buka"] + timedelta(seconds=i % 900))
    c = tracemalloc.get_traced_memory()[0]
    tracemalloc.stop()
    return dict(kerangka_bytes=b - a, record_total_bytes=c - b, bytes_per_record=(c - b) / A,
                bucket_array_bytes=sys.getsizeof(s.presensi.buckets))


# --------------------------------------------------------------------------
def main():
    meta = info_lingkungan()
    cetak("# Hasil biaya preprocessing, memori, dan key gabungan")
    cetak()
    cetak("> Data berasal dari mesin yang menjalankan skrip. Angka makalah harus berasal dari run di perangkat penulis.")
    cetak()
    cetak(f"Lingkungan: {meta['cpu']}; {meta['jumlah_cpu_logis']} CPU logis; RAM {meta['ram']}; {meta['os']}; "
          f"{meta['implementasi_python']} {meta['python']}; timer time.perf_counter_ns.")
    cetak()

    pre_all, lk_all, mem_all, am_all, impas_all, T_all, t_all = {}, [], {}, [], {}, {}, {}
    pre_rows, mem_rows = [], []
    for n in UKURAN:
        rnd, data, himpunan = bangkitkan(n)
        pre = ukur_preproses(n, data)
        lk = ukur_lookup(n, data, himpunan, rnd)
        mem = ukur_memori(n, data)
        t, T, am, impas = amortisasi(n, pre, lk)
        pre_all[n], mem_all[n], impas_all[n], T_all[n], t_all[n] = pre, mem, impas, T, t
        lk_all += lk
        am_all += am
        for nama, obs in pre.items():
            for u, ns in enumerate(obs, 1):
                pre_rows.append(dict(N=n, tahap=nama, ulangan=u, waktu_ns=ns))
        for nama, b in mem.items():
            mem_rows.append(dict(N=n, struktur=nama, bytes=b, bytes_per_elemen=round(b / n, 2)))
    tulis_csv("data_biaya_preproses.csv", pre_rows)
    tulis_csv("data_biaya_lookup.csv", lk_all)
    tulis_csv("data_biaya_memori.csv", mem_rows)
    tulis_csv("data_biaya_amortisasi.csv", am_all)

    cetak("## 1. Biaya preprocessing (ms)")
    cetak()
    cetak("Satu kali warm-up dibuang; tahap dijalankan berurutan (tidak diacak) dengan gc.collect() sebelum tiap pengulangan.")
    cetak()
    cetak("| N | Tahap | Ulang | Mean | Median | SD | Min | Max |")
    cetak("|---|---|---|---|---|---|---|---|")
    for n in UKURAN:
        for nama, obs in pre_all[n].items():
            s = stat_ms(obs)
            cetak(f"| {n:,} | {nama} | {s['n']} | {s['mean']:.3f} | {s['median']:.3f} | {s['sd']:.3f} | "
                  f"{s['min']:.3f} | {s['max']:.3f} |")
    cetak()
    cetak("## 2. Biaya lookup terpisah dari preprocessing (mikrodetik per pencarian, campuran 50% hit dan 50% miss)")
    cetak()
    cetak("| N | Metode | Mean | Median | SD | Min | Max |")
    cetak("|---|---|---|---|---|---|---|")
    for n in UKURAN:
        for m in ("linear", "binary", "hash", "dict_acuan"):
            v = [r["batch_ns"] / r["jumlah_query"] / 1000 for r in lk_all if r["N"] == n and r["metode"] == m]
            cetak(f"| {n:,} | {m} | {statistics.mean(v):.3f} | {statistics.median(v):.3f} | "
                  f"{statistics.stdev(v):.3f} | {min(v):.3f} | {max(v):.3f} |")
    cetak()
    cetak("## 3. Memori (tracemalloc, satu kali)")
    cetak()
    cetak("'data_dasar' = daftar NIM beserta string-nya (dipakai bersama oleh semua metode). Struktur lain hanya "
          "dihitung tambahannya. Linear Search tidak menambah memori.")
    cetak()
    cetak("| N | data_dasar (KB) | salinan_terurut (KB) | hash_table_buatan (KB) | di antaranya array bucket (KB) | "
          "hash byte/elemen | dict_acuan (KB) |")
    cetak("|---|---|---|---|---|---|---|")
    for n in UKURAN:
        m = mem_all[n]
        cetak(f"| {n:,} | {m['data_dasar'] / 1024:,.0f} | {m['salinan_terurut'] / 1024:,.0f} | "
              f"{m['hash_table_buatan'] / 1024:,.0f} | {m['hash_bucket_array'] / 1024:,.0f} | "
              f"{m['hash_table_buatan'] / n:.1f} | {m['dict_acuan'] / 1024:,.0f} |")
    cetak()
    cetak("## 4. Total T_preproses + Q x t_lookup (ms), dihitung dari rata-rata terukur")
    cetak()
    cetak("Ini hasil perhitungan dari pengukuran terpisah (bukan pengukuran end-to-end). Beban kueri diasumsikan "
          "50% hit dan 50% miss. 'dict_acuan' adalah dict bawaan (implementasi C) hanya sebagai pembanding konstanta implementasi.")
    cetak()
    for n in UKURAN:
        sub = [r for r in am_all if r["N"] == n]
        cetak(f"**N = {n:,}** (t_lookup rata-rata, mikrodetik: "
              + ", ".join(f"{m} {t_all[n][m] * 1000:.3f}" for m in ("linear", "binary", "hash", "dict_acuan")) + ")")
        cetak()
        cetak("| Metode | " + " | ".join(f"Q={q:,}" for q in Q_LIST) + " |")
        cetak("|---|" + "---|" * len(Q_LIST))
        for m in ("linear", "binary_sorted", "binary_merge_buatan", "hash_buatan", "dict_acuan"):
            vals = {r["Q"]: r["total_ms"] for r in sub if r["metode"] == m}
            cetak(f"| {m} | " + " | ".join(f"{vals[q]:,.3f}" for q in Q_LIST) + " |")
        cetak()
    cetak("Titik impas Q* = T_preproses / (t_linear - t_metode): jumlah query agar metode itu mengungguli Linear.")
    cetak()
    cetak("| N | Binary + sorted() | Binary + merge sort buatan | Hash buatan | dict acuan | Hash vs Binary+sorted() |")
    cetak("|---|---|---|---|---|---|")
    for n in UKURAN:
        i = impas_all[n]
        fmt = lambda x: "tidak tercapai" if x is None or x == float("inf") else f"{x:,.1f}"
        cetak(f"| {n:,} | {fmt(i.get('binary_sorted'))} | {fmt(i.get('binary_merge_buatan'))} | "
              f"{fmt(i.get('hash_buatan'))} | {fmt(i.get('dict_acuan'))} | {fmt(i.get('hash_vs_binary_sorted'))} |")
    cetak()
    cetak("### Ilustrasi dari angka Table 7 makalah (bukan pengukuran): N = 100.000, 100 query")
    cetak()
    cetak("- Binary + sorting = 53,96 + 0,538 = **54,498 ms** dibanding Linear 309,95 ms, rasio "
          f"**{309.95 / 54.498:.2f}x** (bukan 576x). Hash tidak dapat dihitung karena T_build tidak diukur di makalah.")
    cetak()

    cetak("## 5. Key gabungan presensi (NIM + ID sesi)")
    cetak()
    cetak("A = jumlah record = M mahasiswa x 10 sesi; tabel presensi dibuat dengan kapasitas A (faktor muat akhir ~0,67). "
          "Latensi kirim() diukur per panggilan dengan GC menyala, di dalam proses (tanpa jaringan, UI, atau basis data).")
    cetak()
    pres, pres_rows = {}, []
    for A in UKURAN_PRESENSI:
        pres[A] = ukur_presensi(A)
        mm = ukur_memori_presensi(A)
        pres[A]["memori"] = mm
    cetak("| A | alpha akhir | make_key (ns) | put (ns/insert, mean dari ulang) | get hit (us) | get miss (us) | get hit + make_key (us) |")
    cetak("|---|---|---|---|---|---|---|")
    for A, p in pres.items():
        cetak(f"| {A:,} | {p['alpha_presensi']:.3f} | {p['make_key_ns_per_panggilan']:.0f} | "
              f"{p['put_ns_per_insert']['mean']:.0f} | {p['get_hit_us']['mean_us']:.3f} +- {p['get_hit_us']['sd_us']:.3f} | "
              f"{p['get_miss_us']['mean_us']:.3f} +- {p['get_miss_us']['sd_us']:.3f} | "
              f"{p['get_hit_termasuk_make_key_us']['mean_us']:.3f} +- {p['get_hit_termasuk_make_key_us']['sd_us']:.3f} |")
    cetak()
    cetak("Latensi kirim() per panggilan (mikrodetik):")
    cetak()
    cetak("| A | Jalur | n panggilan | Mean | Median | P95 | P99 | Max |")
    cetak("|---|---|---|---|---|---|---|---|")
    nama_jalur = {"kirim_sukses_awal": "sukses, tabel hampir kosong", "kirim_sukses_akhir": "sukses, tabel hampir penuh",
                  "kirim_duplikat": "ditolak: duplikat (P4)", "kirim_nim_tak_terdaftar": "ditolak: NIM tak terdaftar (P3)"}
    for A, p in pres.items():
        for kunci, nama in nama_jalur.items():
            r = p[kunci]
            cetak(f"| {A:,} | {nama} | {r['n']} | {r['mean_us']:.2f} | {r['median_us']:.2f} | {r['p95_us']:.2f} | "
                  f"{r['p99_us']:.2f} | {r['max_us']:.2f} |")
            pres_rows.append(dict(A=A, jalur=kunci, **r))
    cetak()
    cetak("Memori DataPresensi (record lengkap: key, dict record, objek waktu):")
    cetak()
    cetak("| A | Byte per record | Total record (KB) | Array bucket (KB) | Kerangka tabel master+sesi (KB) |")
    cetak("|---|---|---|---|---|")
    for A, p in pres.items():
        m = p["memori"]
        cetak(f"| {A:,} | {m['bytes_per_record']:.0f} | {m['record_total_bytes'] / 1024:,.0f} | "
              f"{m['bucket_array_bytes'] / 1024:,.0f} | {m['kerangka_bytes'] / 1024:,.0f} |")
        pres_rows.append(dict(A=A, jalur="memori", **m))
    tulis_csv("data_biaya_presensi.csv", [{k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()}
                                          for r in pres_rows if r["jalur"] != "memori"])
    with open("data_biaya_presensi_memori.json", "w", encoding="utf-8") as f:
        json.dump({str(A): p["memori"] for A, p in pres.items()}, f, indent=2)
    with open("data_biaya_presensi_ringkas.json", "w", encoding="utf-8") as f:
        json.dump({str(A): {k: v for k, v in p.items() if k != "memori"} for A, p in pres.items()}, f, indent=2)
    with open("hasil_biaya.md", "w", encoding="utf-8") as f:
        f.write("\n".join(BARIS) + "\n")


if __name__ == "__main__":
    main()
