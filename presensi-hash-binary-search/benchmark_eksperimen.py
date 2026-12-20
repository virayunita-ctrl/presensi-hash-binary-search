"""
Lampiran G - Desain eksperimen benchmark lookup (fairness dan data mentah)
Makalah: Presensi Mahasiswa Berbasis Hash Table dan Binary Search

Prasyarat: lampiran_trace_hash.py di folder yang sama.

  python3 benchmark_eksperimen.py
      Menjalankan eksperimen, lalu menulis:
        metadata_eksperimen.json   spesifikasi mesin dan parameter (dibaca otomatis)
        data_mentah_long.csv       180 observasi: 3 ukuran x 10 ulang x 3 metode x {hit, miss}
        data_mentah_wide.csv       30 baris: tiga kolom waktu batch (hit+miss) + rincian
        hasil_eksperimen.md        statistik, rasio, validasi

  python3 benchmark_eksperimen.py --ringkas data_mentah_long.csv
      Meringkas data mentah milik Anda (format long yang sama) tanpa menjalankan ulang.

DESAIN
  Data      : N NIM unik, 10 digit acak (random.Random(42 + N)), disimpan menurut urutan
              pembangkitan (acak). Linear memakai daftar ini; Binary memakai salinan terurut;
              Hash memakai HashTable(N) buatan sendiri (nilai = NIM). Ketiganya dibangun
              di luar pengukuran dan semuanya Python murni (tanpa list.index/in/dict).
  Hit       : 50 NIM. Daftar tak terurut dibagi 50 strata sama lebar; satu posisi acak per
              strata, jadi posisi rata-rata hit mendekati N/2 pada setiap pengulangan.
              Posisi tercatat (posisi_hit_rata2).
  Miss      : 50 string 10 digit acak yang ditolak bila ada di himpunan NIM atau sudah
              dipakai di batch miss yang sama (rejection sampling).
  Query     : hit dan miss dibangkitkan baru tiap pengulangan; daftar query YANG SAMA
              diberikan ke ketiga metode.
  Pengukuran: time.perf_counter_ns, GC dimatikan selama satu unit, gc.collect() sebelum
              tiap pengulangan. Satu unit = satu metode pada satu kelas (50 pencarian).
  Urutan    : 6 unit (3 metode x {hit, miss}) diacak per pengulangan; posisi tercatat
              di kolom urutan_ke.
  Warm-up   : 2 putaran penuh (semua metode, hit dan miss) pada query terpisah, tidak dicatat.
  Validasi  : expected independen = himpunan Python (set) dan bisect_left, dibuat dari data
              pembangkit, bukan dari ketiga metode. Setiap hasil diperiksa: hit harus
              mengembalikan posisi/nilai yang benar-benar bernilai NIM tersebut, miss harus None.
"""

import bisect
import csv
import gc
import json
import os
import platform
import random
import statistics
import subprocess
import sys
import time
from datetime import datetime

from lampiran_trace_hash import HashTable

UKURAN = (1000, 10000, 100000)
ULANG = 10
N_HIT = 50
N_MISS = 50
WARMUP = 2
SEED = 42
METODE = ("linear", "binary", "hash")
DIGIT = "0123456789"
BARIS = []


def cetak(teks=""):
    print(teks)
    BARIS.append(teks)


# --------------------------------------------------------------------------
# Metadata lingkungan (dibaca dari mesin, tidak diketik manual)
# --------------------------------------------------------------------------
def _baca(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return None


def _perintah(*args):
    try:
        return subprocess.run(args, capture_output=True, text=True, timeout=5).stdout.strip() or None
    except Exception:
        return None


def info_lingkungan():
    cpu = None
    ram = None
    if sys.platform.startswith("linux"):
        for baris in (_baca("/proc/cpuinfo") or "").splitlines():
            if baris.lower().startswith("model name"):
                cpu = baris.split(":", 1)[1].strip()
                break
        for baris in (_baca("/proc/meminfo") or "").splitlines():
            if baris.startswith("MemTotal"):
                ram = f"{int(baris.split()[1]) / 1024 / 1024:.2f} GiB"
                break
    elif sys.platform == "darwin":
        cpu = _perintah("sysctl", "-n", "machdep.cpu.brand_string")
        mem = _perintah("sysctl", "-n", "hw.memsize")
        ram = f"{int(mem) / 1024 ** 3:.2f} GiB" if mem else None
    cpu = cpu or platform.processor() or "TIDAK TERBACA (isi manual)"
    ram = ram or "TIDAK TERBACA (isi manual)"
    jam = time.get_clock_info("perf_counter")
    n = 200000
    t0 = time.perf_counter_ns()
    for _ in range(n):
        time.perf_counter_ns()
    overhead = (time.perf_counter_ns() - t0) / n
    kontainer = os.path.exists("/.dockerenv") or any(
        k in (_baca("/proc/1/cgroup") or "") for k in ("docker", "kubepods", "containerd"))
    return {
        "waktu_run": datetime.now().isoformat(timespec="seconds"),
        "cpu": cpu,
        "jumlah_cpu_logis": os.cpu_count(),
        "governor_cpu": (_baca("/sys/devices/system/cpu/cpu0/cpufreq/scaling_governor") or "tidak tersedia").strip(),
        "ram": ram,
        "os": platform.platform(),
        "arsitektur": platform.machine(),
        "kontainer_terdeteksi": bool(kontainer),
        "python": platform.python_version(),
        "implementasi_python": platform.python_implementation(),
        "kompiler_python": platform.python_compiler(),
        "pythonhashseed": os.environ.get("PYTHONHASHSEED", "tidak diatur"),
        "timer": "time.perf_counter_ns",
        "timer_implementasi": jam.implementation,
        "timer_resolusi_s": jam.resolution,
        "timer_overhead_perkiraan_ns": round(overhead, 1),
        "parameter": {"ukuran": list(UKURAN), "ulang": ULANG, "hit": N_HIT, "miss": N_MISS,
                      "warmup_putaran": WARMUP, "seed_dasar": SEED, "seed_per_ukuran": "42 + N"},
    }


# --------------------------------------------------------------------------
# Metode yang dibandingkan (Python murni)
# --------------------------------------------------------------------------
def linear(daftar, q):
    for i, x in enumerate(daftar):
        if x == q:
            return i
    return None


def biner(daftar, q):
    kiri, kanan = 0, len(daftar) - 1
    while kiri <= kanan:
        tengah = (kiri + kanan) // 2
        if q == daftar[tengah]:
            return tengah
        if q < daftar[tengah]:
            kanan = tengah - 1
        else:
            kiri = tengah + 1
    return None


def ukur(fn):
    gc.disable()
    t0 = time.perf_counter_ns()
    hasil = fn()
    t1 = time.perf_counter_ns()
    gc.enable()
    return t1 - t0, hasil


def acak_nim(rnd):
    return "".join(rnd.choice(DIGIT) for _ in range(10))


def buat_kueri(rnd, data, himpunan, n):
    posisi = [rnd.randint(int(i * n / N_HIT), int((i + 1) * n / N_HIT) - 1) for i in range(N_HIT)]
    hit = [data[p] for p in posisi]
    miss, dipakai = [], set()
    while len(miss) < N_MISS:
        q = acak_nim(rnd)
        if q not in himpunan and q not in dipakai:
            dipakai.add(q)
            miss.append(q)
    rnd.shuffle(hit)
    rnd.shuffle(miss)
    return hit, miss, posisi


def valid(metode, kelas, qs, hasil, data, terurut):
    for q, r in zip(qs, hasil):
        if kelas == "miss":
            ok = r is None
        elif metode == "linear":
            ok = r is not None and data[r] == q
        elif metode == "binary":
            ok = r is not None and terurut[r] == q
        else:
            ok = r == q
        if not ok:
            return False
    return True


# --------------------------------------------------------------------------
def jalankan():
    panjang, lebar = [], []
    cek = {"pencarian": 0, "cocok": 0, "oracle_gagal": 0}
    for n in UKURAN:
        rnd = random.Random(SEED + n)
        data, himpunan = [], set()
        while len(data) < n:
            k = acak_nim(rnd)
            if k not in himpunan:
                himpunan.add(k)
                data.append(k)
        terurut = sorted(data)
        tabel = HashTable(n)
        for k in data:
            tabel.put(k, k)
        fungsi = {"linear": lambda qs: [linear(data, q) for q in qs],
                  "binary": lambda qs: [biner(terurut, q) for q in qs],
                  "hash": lambda qs: [tabel.get(q) for q in qs]}

        hw, mw, _ = buat_kueri(rnd, data, himpunan, n)
        for _ in range(WARMUP):
            for m in METODE:
                fungsi[m](hw)
                fungsi[m](mw)

        for ulang in range(1, ULANG + 1):
            hit, miss, posisi = buat_kueri(rnd, data, himpunan, n)
            # oracle independen: set Python dan bisect_left
            for q in hit:
                i = bisect.bisect_left(terurut, q)
                if not (q in himpunan and i < n and terurut[i] == q):
                    cek["oracle_gagal"] += 1
            for q in miss:
                i = bisect.bisect_left(terurut, q)
                if q in himpunan or (i < n and terurut[i] == q):
                    cek["oracle_gagal"] += 1
            unit = [(m, k) for m in METODE for k in ("hit", "miss")]
            rnd.shuffle(unit)
            gc.collect()
            baris = {}
            for urut_ke, (m, kelas) in enumerate(unit, 1):
                qs = hit if kelas == "hit" else miss
                ns, hasil = ukur(lambda: fungsi[m](qs))
                ok = valid(m, kelas, qs, hasil, data, terurut)
                cek["pencarian"] += len(qs)
                cek["cocok"] += len(qs) if ok else 0
                panjang.append(dict(N=n, ulangan=ulang, metode=m, kelas=kelas, urutan_ke=urut_ke,
                                    waktu_ns=ns, jumlah_query=len(qs), validasi_ok=int(ok)))
                baris[(m, kelas)] = ns
            w = dict(N=n, ulangan=ulang)
            for m in METODE:
                w[f"{m}_ns"] = baris[(m, "hit")] + baris[(m, "miss")]
            for m in METODE:
                w[f"{m}_hit_ns"] = baris[(m, "hit")]
                w[f"{m}_miss_ns"] = baris[(m, "miss")]
            w["posisi_hit_rata2"] = round(statistics.mean(posisi), 1)
            w["pemeriksaan_linear_hit"] = sum(p + 1 for p in posisi)
            w["pemeriksaan_linear_miss"] = N_MISS * n
            w["urutan"] = ">".join(f"{m}-{k}" for m, k in unit)
            lebar.append(w)
    return panjang, lebar, cek


def tulis_csv(panjang, lebar):
    with open("data_mentah_long.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(panjang[0]))
        w.writeheader()
        w.writerows(panjang)
    with open("data_mentah_wide.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(lebar[0]))
        w.writeheader()
        w.writerows(lebar)


def baca_long(nama):
    with open(nama, newline="", encoding="utf-8") as f:
        return [dict(N=int(r["N"]), ulangan=int(r["ulangan"]), metode=r["metode"], kelas=r["kelas"],
                     waktu_ns=int(r["waktu_ns"])) for r in csv.DictReader(f)]


# --------------------------------------------------------------------------
def statistik(nilai_ns):
    ms = [v / 1e6 for v in nilai_ns]
    return dict(n=len(ms), mean=statistics.mean(ms), median=statistics.median(ms),
                sd=statistics.stdev(ms) if len(ms) > 1 else float("nan"), min=min(ms), max=max(ms))


def ringkas(rows):
    d = {}
    for r in rows:
        d.setdefault((r["N"], r["metode"], r["kelas"]), {})[r["ulangan"]] = r["waktu_ns"]
    ukuran = sorted({k[0] for k in d})
    seri = {}
    for n in ukuran:
        for m in METODE:
            hit, miss = d[(n, m, "hit")], d[(n, m, "miss")]
            seri[(n, m, "hit")] = [hit[u] for u in sorted(hit)]
            seri[(n, m, "miss")] = [miss[u] for u in sorted(miss)]
            seri[(n, m, "total")] = [hit[u] + miss[u] for u in sorted(hit)]
    stat = {k: statistik(v) for k, v in seri.items()}

    cetak("## Statistik waktu batch (ms), n = jumlah pengulangan")
    cetak()
    cetak("Batch 'hit' = 50 pencarian NIM ada; 'miss' = 50 pencarian NIM tidak ada; "
          "'total' = hit + miss per pengulangan (100 pencarian; jumlah dua pengukuran terpisah).")
    cetak()
    cetak("| N | Kelas | Metode | n | Mean | Median | SD | Min | Max |")
    cetak("|---|---|---|---|---|---|---|---|---|")
    for n in ukuran:
        for kelas in ("hit", "miss", "total"):
            for m in METODE:
                s = stat[(n, m, kelas)]
                cetak(f"| {n:,} | {kelas} | {m} | {s['n']} | {s['mean']:.5f} | {s['median']:.5f} | "
                      f"{s['sd']:.5f} | {s['min']:.5f} | {s['max']:.5f} |")
    cetak()
    cetak("## Rasio Linear / metode (dari rata-rata dan dari median, tanpa pembulatan sebelum akhir)")
    cetak()
    cetak("| N | Kelas | Linear/Binary (mean) | Linear/Binary (median) | Linear/Hash (mean) | Linear/Hash (median) |")
    cetak("|---|---|---|---|---|---|")
    for n in ukuran:
        for kelas in ("hit", "miss", "total"):
            L, B, H = (stat[(n, m, kelas)] for m in METODE)
            cetak(f"| {n:,} | {kelas} | {L['mean'] / B['mean']:,.1f} | {L['median'] / B['median']:,.1f} | "
                  f"{L['mean'] / H['mean']:,.1f} | {L['median'] / H['median']:,.1f} |")
    cetak()
    cetak("## Faktor pertumbuhan rata-rata waktu total (N terkecil ke terbesar)")
    cetak()
    cetak("| Metode | " + " | ".join(f"{a:,} -> {b:,}" for a, b in zip(ukuran, ukuran[1:])) +
          f" | {ukuran[0]:,} -> {ukuran[-1]:,} |")
    cetak("|---|" + "---|" * len(ukuran))
    for m in METODE:
        langkah = [stat[(b, m, 'total')]['mean'] / stat[(a, m, 'total')]['mean'] for a, b in zip(ukuran, ukuran[1:])]
        total = stat[(ukuran[-1], m, 'total')]['mean'] / stat[(ukuran[0], m, 'total')]['mean']
        cetak(f"| {m} | " + " | ".join(f"{x:.2f}x" for x in langkah) + f" | {total:.2f}x |")
    cetak()


def main():
    if "--ringkas" in sys.argv:
        cetak("# Ringkasan data mentah")
        cetak()
        ringkas(baca_long(sys.argv[sys.argv.index("--ringkas") + 1]))
        with open("hasil_ringkasan.md", "w", encoding="utf-8") as f:
            f.write("\n".join(BARIS) + "\n")
        return
    meta = info_lingkungan()
    panjang, lebar, cek = jalankan()
    tulis_csv(panjang, lebar)
    meta["validasi"] = cek
    with open("metadata_eksperimen.json", "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2, ensure_ascii=False)

    cetak("# Hasil eksperimen benchmark lookup")
    cetak()
    cetak("> Data di bawah berasal dari mesin yang menjalankan skrip ini. Angka makalah harus berasal "
          "dari menjalankan skrip pada perangkat penulis; jangan menyalin spesifikasi atau hasil dari run lain.")
    cetak()
    cetak("## Lingkungan")
    cetak()
    for k in ("waktu_run", "cpu", "jumlah_cpu_logis", "governor_cpu", "ram", "os", "arsitektur",
              "kontainer_terdeteksi", "python", "implementasi_python", "kompiler_python", "pythonhashseed",
              "timer", "timer_implementasi", "timer_resolusi_s", "timer_overhead_perkiraan_ns"):
        cetak(f"- {k}: {meta[k]}")
    cetak()
    cetak("## Parameter")
    cetak()
    cetak(f"- Ukuran: {', '.join(f'{n:,}' for n in UKURAN)}; {ULANG} pengulangan; {N_HIT} hit + {N_MISS} miss; "
          f"{WARMUP} putaran warm-up per ukuran; seed 42 + N.")
    cetak(f"- Observasi: {len(panjang)} baris long (= 3 ukuran x {ULANG} x 3 metode x 2 kelas), "
          f"{len(lebar)} baris wide.")
    cetak()
    cetak("## Validasi terhadap expected independen")
    cetak()
    cetak(f"- Pencarian yang dicocokkan dengan expected: {cek['cocok']:,} dari {cek['pencarian']:,}.")
    cetak(f"- Kegagalan oracle (set Python dan bisect terhadap query hit/miss): {cek['oracle_gagal']}.")
    cetak()
    ringkas(panjang)
    cetak("## Cuplikan data mentah wide (3 baris pertama)")
    cetak()
    kolom = ["N", "ulangan", "linear_ns", "binary_ns", "hash_ns", "posisi_hit_rata2", "urutan"]
    cetak("| " + " | ".join(kolom) + " |")
    cetak("|" + "---|" * len(kolom))
    for w in lebar[:3]:
        cetak("| " + " | ".join(str(w[k]) for k in kolom) + " |")
    with open("hasil_eksperimen.md", "w", encoding="utf-8") as f:
        f.write("\n".join(BARIS) + "\n")
    if cek["cocok"] != cek["pencarian"] or cek["oracle_gagal"]:
        sys.exit("VALIDASI GAGAL: jangan pakai data ini")


if __name__ == "__main__":
    main()
