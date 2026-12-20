"""
Lampiran J - Grafik dari data aktual
Makalah: Presensi Mahasiswa Berbasis Hash Table dan Binary Search

Membaca CSV hasil benchmark_biaya.py dan eksperimen_collision.py; tidak ada angka yang diketik manual.
Jalankan : python3 buat_grafik.py
Keluaran : g1_waktu_vs_n.png, g2_total_vs_q.png, g3_collision_vs_alpha.png,
           g4_memori.png, g5_pertumbuhan.png

Error bar = simpangan baku antar pengulangan (G1, G5). G3 dan G4 berasal dari satu kali
pembangunan tabel per konfigurasi (tanpa error bar); G2 berasal dari rata-rata terukur.
"""

import csv
import statistics
from collections import defaultdict

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({"figure.dpi": 150, "savefig.dpi": 300, "font.size": 6.5, "axes.titlesize": 7,
                     "axes.labelsize": 6.5, "xtick.labelsize": 6, "ytick.labelsize": 6, "legend.fontsize": 5.5,
                     "axes.grid": True, "grid.alpha": 0.3})
# Ukuran mengikuti JITUS: satu kolom 7,56 cm (2,98 in), dua kolom 15,92 cm (6,27 in); 300 dpi
WARNA = {"linear": "#c0392b", "binary": "#2980b9", "hash": "#27ae60", "dict_acuan": "#7f8c8d",
         "binary_sorted": "#2980b9", "binary_merge_buatan": "#8e44ad", "hash_buatan": "#27ae60"}
NAMA = {"linear": "Linear", "binary": "Binary (data terurut)", "hash": "Hash Table buatan",
        "dict_acuan": "dict bawaan (acuan)", "binary_sorted": "Sorting (sorted) + Binary",
        "binary_merge_buatan": "Sorting (merge sort buatan) + Binary", "hash_buatan": "Bangun Hash Table + lookup"}


def baca(nama):
    with open(nama, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def g1():
    rows = baca("data_biaya_lookup.csv")
    d = defaultdict(list)
    for r in rows:
        d[(r["metode"], int(r["N"]))].append(int(r["batch_ns"]) / int(r["jumlah_query"]) / 1000)
    fig, ax = plt.subplots(figsize=(2.98, 2.4))
    for m in ("linear", "binary", "hash", "dict_acuan"):
        ns = sorted({k[1] for k in d if k[0] == m})
        mu = [statistics.mean(d[(m, n)]) for n in ns]
        sd = [statistics.stdev(d[(m, n)]) for n in ns]
        ax.errorbar(ns, mu, yerr=sd, marker="o", ms=4, capsize=3, label=NAMA[m], color=WARNA[m],
                    ls="--" if m == "dict_acuan" else "-")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlabel("Jumlah data N"); ax.set_ylabel("Waktu per pencarian (mikrodetik)")
    ax.set_title("Waktu pencarian vs N")
    ax.legend()
    fig.tight_layout(); fig.savefig("g1_waktu_vs_n.png"); plt.close(fig)


def g2():
    rows = [r for r in baca("data_biaya_amortisasi.csv") if int(r["N"]) == 100000]
    fig, ax = plt.subplots(figsize=(2.98, 2.4))
    for m in ("linear", "binary_sorted", "binary_merge_buatan", "hash_buatan", "dict_acuan"):
        pts = sorted((int(r["Q"]), float(r["total_ms"])) for r in rows if r["metode"] == m)
        ax.plot([p[0] for p in pts], [p[1] for p in pts], marker="o", ms=4, label=NAMA.get(m, m),
                color=WARNA[m], ls="--" if m == "dict_acuan" else "-")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlabel("Jumlah query Q"); ax.set_ylabel("Total waktu (ms)")
    ax.set_title("Biaya total vs Q (N = 100.000)")
    ax.legend()
    fig.tight_layout(); fig.savefig("g2_total_vs_q.png"); plt.close(fig)


def g3():
    rows = baca("data_collision.csv")
    fig, ax = plt.subplots(1, 3, figsize=(6.27, 2.3))
    warna = {"acak": "#2980b9", "berurutan": "#e67e22", "terstruktur": "#8e44ad"}
    for pola in ("acak", "berurutan", "terstruktur"):
        sub = [r for r in rows if r["pola"] == pola and int(r["N"]) == 100000]
        sub.sort(key=lambda r: float(r["alpha"]))
        al = [float(r["alpha"]) for r in sub]
        ax[0].plot(al, [float(r["rasio_tabrakan"]) for r in sub], "o-", label=pola, color=warna[pola])
        ax[1].plot(al, [int(r["chain_maks"]) for r in sub], "o-", label=pola, color=warna[pola])
        ax[2].errorbar(al, [float(r["miss_us_mean"]) for r in sub], yerr=[float(r["miss_us_sd"]) for r in sub],
                       marker="o", ms=3.5, capsize=2, ls="-", label=f"{pola} (miss)", color=warna[pola])
        ax[2].errorbar(al, [float(r["hit_us_mean"]) for r in sub], yerr=[float(r["hit_us_sd"]) for r in sub],
                       marker="s", ms=3.5, capsize=2, ls="--", label=f"{pola} (hit)", color=warna[pola], alpha=0.55)
    xs = [0.45 + i * 0.05 for i in range(33)]
    import math
    ax[0].plot(xs, [(a - (1 - math.exp(-a))) / a for a in xs], "k:", label="teori (seragam)")
    ax[0].set_ylabel("Rasio collision"); ax[0].set_title("Collision")
    ax[1].set_ylabel("Panjang chain maksimum"); ax[1].set_title("Chain terpanjang")
    ax[2].set_ylabel("us per pencarian (mean +- SD)"); ax[2].set_title("Waktu hit/miss")
    for a in ax:
        a.set_xlabel("Faktor muat alpha (N = 100.000)")
    ax[0].legend(); ax[2].legend(fontsize=4.5, ncol=1)
    fig.tight_layout(); fig.savefig("g3_collision_vs_alpha.png"); plt.close(fig)


def g4():
    mem = baca("data_biaya_memori.csv")
    d = defaultdict(dict)
    for r in mem:
        d[r["struktur"]][int(r["N"])] = float(r["bytes_per_elemen"])
    col = baca("data_collision.csv")
    fig, ax = plt.subplots(1, 2, figsize=(6.27, 2.3))
    for s, lab, c in (("data_dasar", "Data NIM (daftar + string)", "#7f8c8d"),
                      ("salinan_terurut", "Salinan terurut (Binary)", WARNA["binary"]),
                      ("hash_table_buatan", "Hash Table buatan", WARNA["hash"]),
                      ("dict_acuan", "dict bawaan (acuan)", "#95a5a6")):
        ns = sorted(d[s])
        ax[0].plot(ns, [d[s][n] for n in ns], "o-", label=lab, color=c)
    ax[0].set_xscale("log"); ax[0].set_xlabel("Jumlah data N"); ax[0].set_ylabel("Byte per elemen")
    ax[0].set_title("Memori tambahan per elemen"); ax[0].legend()
    sub = sorted([r for r in col if r["pola"] == "acak" and int(r["N"]) == 100000], key=lambda r: float(r["alpha"]))
    al = [f'{float(r["alpha"]):.2f}' for r in sub]
    bucket = [int(r["memori_bucket_bytes"]) / 1024 for r in sub]
    node = [(int(r["memori_total_bytes"]) - int(r["memori_bucket_bytes"])) / 1024 for r in sub]
    ax[1].bar(al, node, label="Node", color="#27ae60")
    ax[1].bar(al, bucket, bottom=node, label="Array bucket", color="#f1c40f")
    ax[1].set_xlabel("Faktor muat alpha (N = 100.000)"); ax[1].set_ylabel("Memori Hash Table (KB)")
    ax[1].set_title("Memori vs faktor muat"); ax[1].legend()
    fig.tight_layout(); fig.savefig("g4_memori.png"); plt.close(fig)


def g5():
    rows = baca("data_pertumbuhan.csv")
    fig, ax = plt.subplots(1, 2, figsize=(6.27, 2.4))
    for nama, c, lab in (("kapasitas_tetap", "#c0392b", "Kapasitas tetap (tanpa rehashing)"),
                         ("kapasitas_proporsional", "#27ae60", "Kapasitas proporsional (alpha ~ 0,67)")):
        sub = [r for r in rows if r["tabel"] == nama]
        A = [int(r["A"]) for r in sub]
        for kelas, mk, ls in (("miss", "o", "-"), ("hit", "s", "--")):
            ax[0].errorbar(A, [float(r[f"{kelas}_us_mean"]) for r in sub], yerr=[float(r[f"{kelas}_us_sd"]) for r in sub],
                           marker=mk, ms=3.5, capsize=2, ls=ls, color=c, label=f"{lab}, {kelas}" if kelas == "miss" else None,
                           alpha=1 if kelas == "miss" else 0.55)
        if nama == "kapasitas_tetap":
            ax[1].plot(A, [float(r["alpha"]) for r in sub], "o-", color=c)
    ax[0].set_xscale("log"); ax[0].set_yscale("log")
    ax[0].set_xlabel("Jumlah record A"); ax[0].set_ylabel("Mikrodetik per pencarian")
    ax[0].set_title("Waktu pencarian saat riwayat tumbuh")
    ax[0].legend()
    ax[1].set_xscale("log"); ax[1].set_yscale("log")
    ax[1].set_xlabel("Jumlah record A"); ax[1].set_ylabel("alpha = A / B (B = 1.511)")
    ax[1].set_title("Faktor muat tumbuh tanpa rehashing")
    fig.tight_layout(); fig.savefig("g5_pertumbuhan.png"); plt.close(fig)


if __name__ == "__main__":
    for fn in (g1, g2, g3, g4, g5):
        fn()
        print("ok", fn.__name__)
