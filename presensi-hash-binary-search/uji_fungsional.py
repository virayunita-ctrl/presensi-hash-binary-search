"""
Lampiran D - Suite uji fungsional (deterministik)
Makalah: Presensi Mahasiswa Berbasis Hash Table dan Binary Search

Prasyarat: lampiran_trace_hash.py, uji_key_gabungan.py, presensi_lengkap.py
           berada di folder yang sama.
Jalankan  : python3 uji_fungsional.py

Keluaran  : output_test_runner.txt   (keluaran unittest, verbosity 2)
            hasil_uji_fungsional.md  (tabel ID/input/awal/expected/actual/status/bukti)
            hasil_uji_fungsional.csv (isi tabel yang sama)

Prinsip
  * Waktu selalu disuntikkan (argumen `sekarang`); tidak ada jam sistem.
  * Expected ditulis sebagai literal dari spesifikasi (Table 2), tidak dihitung
    ulang dengan fungsi pemformat milik implementasi.
  * Actual diambil dari eksekusi nyata; status ditentukan oleh perbandingan,
    dan setiap kasus diperiksa dengan assertEqual.
"""

import csv
import io
import os
import random
import re
import sys
import unittest
from datetime import timedelta

import presensi_lengkap as P
from presensi_lengkap import (HARI, MAKS_LAMPIRAN, Sistem, batas_atas, batas_bawah,
                              cari_binary, cari_linear, cari_rentang, kunci_urut,
                              kunci_urut_rekap, merge_sort, status_rekap, t)
from uji_key_gabungan import make_key

FOLDER = os.path.dirname(os.path.abspath(__file__))
S05, S06, S0 = "MK001-S05", "MK001-S06", "MK001-S0"

MHS3 = [("2410001234", "Budi Santoso"), ("2410005678", "Siti Aminah"),
        ("2410009999", "Andi Wijaya")]
MHS4 = MHS3 + [("0012345678", "Dewi Lestari")]
SESI_DEF = [
    {"id": S05, "matkul": "Algoritma", "buka": t(8, 0), "batas": t(8, 15), "tutup": t(9, 0)},
    {"id": S06, "matkul": "Algoritma", "buka": t(10, 0), "batas": t(10, 15), "tutup": t(11, 0)},
    {"id": S0, "matkul": "Algoritma", "buka": t(8, 0), "batas": t(8, 15), "tutup": t(9, 0)},
]

# Literal pesan dari spesifikasi
TUTUP = "Sesi Absensi Telah Ditutup pada 24-11-2026 pukul 09:00:00, hubungi dosen untuk verifikasi"
BELUM = "Sesi Absensi Belum Dibuka, dibuka pada 24-11-2026 pukul 08:00:00"
LAMP_SALAH = "Format atau Ukuran Bukti Tidak Valid (PDF/JPG/PNG, maksimal 2 MB)"
FMT_NIM = "Format NIM Tidak Valid"
SESI_SALAH = "ID Sesi Tidak Valid"


def ok(nama, nim, jam):
    return f"Absensi Berhasil: {nama} - {nim} pada 24-11-2026 pukul {jam} (Hadir)"


def telat(nama, nim, jam):
    return f"Absensi Tercatat Terlambat: {nama} - {nim} pada 24-11-2026 pukul {jam} (Terlambat)"


def sudah(jam):
    return f"Anda Sudah Melakukan Absensi pada 24-11-2026 pukul {jam}"


def pengajuan(status, nama, nim, jam):
    return (f"Pengajuan {status} Berhasil: {nama} - {nim} pada 24-11-2026 pukul {jam}, "
            "bukti terlampir, menunggu verifikasi dosen")


def PDF(n):
    return {"nama": "surat.pdf", "isi": b"%PDF-1.4" + b"0" * (n - 8)}


def PNG(n, nama="bukti.png"):
    return {"nama": nama, "isi": b"\x89PNG\r\n\x1a\n" + b"0" * (n - 8)}


def JPG(n, nama="foto.jpg"):
    return {"nama": nama, "isi": b"\xff\xd8\xff" + b"0" * (n - 3)}


def sis(mhs=MHS3, **kw):
    return Sistem(list(mhs), [dict(d) for d in SESI_DEF], **kw)


def jumlah(s):
    return sum(len(s.presensi.isi_laci(i)) for i in range(s.presensi.size))


def rec(s, nim, sesi=S05):
    return s.presensi.get(make_key(nim, sesi))


# --------------------------------------------------------------------------
# Registrasi kasus
# --------------------------------------------------------------------------
KASUS = []


def tambah(id_, kondisi, awal, masukan, expected, aksi, baris=None):
    import inspect
    if baris is None:
        baris = inspect.currentframe().f_back.f_lineno
    KASUS.append(dict(id=id_, kondisi=kondisi, awal=awal, masukan=masukan,
                      expected=expected, aksi=aksi, baris=baris))


# ---- TR: trace ilustratif (Table 4-5) ------------------------------------
AWAL3 = "Master 3 mhs, tabel 5 laci (sisip Budi, Siti, Andi); presensi kosong"


def _tr0():
    s = sis()
    isi = [f"laci {i}: " + " -> ".join(f"{v} ({k})" for k, v in s.mahasiswa.isi_laci(i))
           for i in range(s.mahasiswa.size) if s.mahasiswa.isi_laci(i)]
    return f"ukuran {s.mahasiswa.size}; " + "; ".join(isi)


tambah("TR-0", "Isi tabel hash awal (Table 4)", "Master 3 mhs, urutan sisip Budi, Siti, Andi",
       "(tidak ada input; baca isi laci)",
       "ukuran 5; laci 2: Budi Santoso (2410001234); "
       "laci 3: Andi Wijaya (2410009999) -> Siti Aminah (2410005678)", _tr0)


def _tr1():
    s = sis()
    msg = s.kirim("2410001234", S05, t(8, 5, 32))
    laci, n, _ = s.mahasiswa.get_trace("2410001234")
    return f"{msg}; laci {laci}, {n} pemeriksaan"


tambah("TR-1", "Tepat waktu (Trace 1)", AWAL3, "2410001234, MK001-S05, t=08:05:32",
       ok("Budi Santoso", "2410001234", "08:05:32") + "; laci 2, 1 pemeriksaan", _tr1)


def _tr2():
    s = sis()
    s.kirim("2410001234", S05, t(8, 5, 32))
    return s.kirim("2410001234", S05, t(8, 7, 0))


tambah("TR-2", "Sudah absen (Trace 2)", AWAL3 + "; Budi sudah tercatat 08:05:32",
       "2410001234, MK001-S05, t=08:07:00", sudah("08:05:32"), _tr2)


def _tr3():
    s = sis()
    msg = s.kirim("2410009999", S05, t(8, 20, 10))
    laci, n, _ = s.mahasiswa.get_trace("2410009999")
    return f"{msg}; laci {laci}, {n} pemeriksaan"


tambah("TR-3", "Lewat batas absen (Trace 3)", AWAL3, "2410009999, MK001-S05, t=08:20:10",
       telat("Andi Wijaya", "2410009999", "08:20:10") + "; laci 3, 1 pemeriksaan", _tr3)


def _tr4():
    s = sis()
    msg = s.kirim("2410000000", S05, t(8, 21, 0))
    laci, n, _ = s.mahasiswa.get_trace("2410000000")
    return f"{msg}; laci {laci}, {n} pemeriksaan"


tambah("TR-4", "NIM tidak ada (Trace 4)", AWAL3, "2410000000, MK001-S05, t=08:21:00",
       "NIM Tidak Terdaftar; laci 2, 1 pemeriksaan", _tr4)


def _tr5():
    s = sis()
    panggilan = []
    asli = s.mahasiswa.get
    s.mahasiswa.get = lambda k: (panggilan.append(k), asli(k))[1]
    msg = s.kirim("24ABC", S05, t(8, 22, 0))
    return f"{msg}; pencarian master={len(panggilan)} kali"


tambah("TR-5", "Format NIM salah (Trace 5)", AWAL3, "24ABC, MK001-S05, t=08:22:00",
       FMT_NIM + "; pencarian master=0 kali", _tr5)


def _tr6():
    s = sis()
    msg = s.kirim("2410005678", S05, t(9, 10, 0))
    laci, n, _ = s.mahasiswa.get_trace("2410005678")
    return f"{msg}; laci {laci}, {n} pemeriksaan"


tambah("TR-6", "Sesi ditutup (Trace 6)", AWAL3, "2410005678, MK001-S05, t=09:10:00",
       TUTUP + "; laci 3, 2 pemeriksaan", _tr6)


# ---- VL: validasi masukan -------------------------------------------------
def _kirim1(nim, sesi, jam=(8, 5, 0), mhs=MHS3):
    def f():
        s = sis(mhs)
        return f"{s.kirim(nim, sesi, t(*jam))}; record={jumlah(s)}"
    return f


A1 = "Master 3 mhs; presensi kosong; sesi MK001-S05"
tambah("VL-1", "ID Sesi tidak ada", A1, "2410001234, 'XX', 08:05:00",
       SESI_SALAH + "; record=0", _kirim1("2410001234", "XX"))
tambah("VL-2", "ID Sesi kosong", A1, "2410001234, '', 08:05:00",
       SESI_SALAH + "; record=0", _kirim1("2410001234", ""))
tambah("VL-3", "ID Sesi None (bukan string)", A1, "2410001234, None, 08:05:00",
       SESI_SALAH + "; record=0", _kirim1("2410001234", None))
tambah("VL-4", "ID Sesi beda huruf besar/kecil", A1, "2410001234, 'mk001-s05', 08:05:00",
       SESI_SALAH + "; record=0", _kirim1("2410001234", "mk001-s05"))
tambah("VL-5", "NIM kosong", A1, "'', MK001-S05, 08:05:00",
       FMT_NIM + "; record=0", _kirim1("", S05))
tambah("VL-6", "NIM hanya spasi", A1, "'   ', MK001-S05, 08:05:00",
       FMT_NIM + "; record=0", _kirim1("   ", S05))
tambah("VL-7", "NIM None", A1, "None, MK001-S05, 08:05:00",
       FMT_NIM + "; record=0", _kirim1(None, S05))


def _vl8():
    s = sis()
    msg = s.kirim(" 2410001234 ", S05, t(8, 5, 0))
    r = rec(s, "2410001234")
    return f"{msg}; nim tersimpan={r['nim'] if r else None}"


tambah("VL-8", "Spasi di tepi NIM dibuang", A1, "' 2410001234 ', MK001-S05, 08:05:00",
       ok("Budi Santoso", "2410001234", "08:05:00") + "; nim tersimpan=2410001234", _vl8)
tambah("VL-9", "Spasi di tengah NIM", A1, "'2410 001234', MK001-S05, 08:05:00",
       FMT_NIM + "; record=0", _kirim1("2410 001234", S05))
tambah("VL-10", "Digit non-ASCII (Arab-Indik)", A1, "'٢٤١٠٠٠١٢٣٤', MK001-S05, 08:05:00",
       FMT_NIM + "; record=0", _kirim1("٢٤١٠٠٠١٢٣٤", S05))


def _vl11():
    s = sis(MHS4)
    msg = s.kirim("0012345678", S05, t(8, 5, 0))
    r = rec(s, "0012345678")
    return f"{msg}; nim tersimpan={r['nim'] if r else None}"


tambah("VL-11", "Leading zero dipertahankan", "Master 4 mhs (termasuk 0012345678)",
       "'0012345678', MK001-S05, 08:05:00",
       ok("Dewi Lestari", "0012345678", "08:05:00") + "; nim tersimpan=0012345678", _vl11)


def _vl12():
    s = sis(MHS4)
    return f"{s.kirim('12345678', S05, t(8, 5, 0))}; record={jumlah(s)}"


tambah("VL-12", "NIM tanpa leading zero bukan NIM yang sama", "Master 4 mhs (ada 0012345678)",
       "'12345678', MK001-S05, 08:05:00", "NIM Tidak Terdaftar; record=0", _vl12)
tambah("VL-13", "NIM bertipe int ditolak", A1, "2410001234 (int), MK001-S05, 08:05:00",
       FMT_NIM + "; record=0", _kirim1(2410001234, S05))
tambah("VL-14", "Urutan validasi P1 sebelum P2", A1, "'24ABC', 'XX', 08:05:00",
       FMT_NIM + "; record=0", _kirim1("24ABC", "XX"))
tambah("VL-15", "Urutan validasi P2 sebelum P3", A1, "'2410000000' (tak terdaftar), 'XX', 08:05:00",
       SESI_SALAH + "; record=0", _kirim1("2410000000", "XX"))


def _vl16():
    s = sis()
    try:
        s.kirim("2410001234", S05, t(8, 5, 0), jenis="alpa")
    except ValueError:
        return "ValueError"
    return "tidak ada galat"


tambah("VL-16", "Jenis Alpa tidak dapat dikirim mahasiswa", A1,
       "jenis='alpa', 2410001234, MK001-S05", "ValueError", _vl16)


# ---- WK: jendela waktu ----------------------------------------------------
def _waktu(h, m, sd, hari=0):
    def f():
        s = sis()
        w = HARI + timedelta(days=hari, hours=h, minutes=m, seconds=sd)
        return f"{s.kirim('2410001234', S05, w)}; record={jumlah(s)}"
    return f


AW = "Sesi MK001-S05: buka 08:00, batas 08:15, tutup 09:00 (24-11-2026); presensi kosong"
tambah("WK-1", "Sebelum jam buka", AW, "Budi, t=07:59:59", BELUM + "; record=0", _waktu(7, 59, 59))
tambah("WK-2", "Tepat jam buka", AW, "Budi, t=08:00:00",
       ok("Budi Santoso", "2410001234", "08:00:00") + "; record=1", _waktu(8, 0, 0))
tambah("WK-3", "Satu detik sebelum batas", AW, "Budi, t=08:14:59",
       ok("Budi Santoso", "2410001234", "08:14:59") + "; record=1", _waktu(8, 14, 59))
tambah("WK-4", "Tepat 08:15:00 (batas)", AW, "Budi, t=08:15:00",
       ok("Budi Santoso", "2410001234", "08:15:00") + "; record=1", _waktu(8, 15, 0))
tambah("WK-5", "Satu detik setelah batas", AW, "Budi, t=08:15:01",
       telat("Budi Santoso", "2410001234", "08:15:01") + "; record=1", _waktu(8, 15, 1))
tambah("WK-6", "Satu detik sebelum tutup", AW, "Budi, t=08:59:59",
       telat("Budi Santoso", "2410001234", "08:59:59") + "; record=1", _waktu(8, 59, 59))
tambah("WK-7", "Tepat 09:00:00 (tutup)", AW, "Budi, t=09:00:00", TUTUP + "; record=0", _waktu(9, 0, 0))
tambah("WK-8", "Hari berikutnya 08:05", AW, "Budi, t=25-11-2026 08:05:00", TUTUP + "; record=0",
       _waktu(8, 5, 0, hari=1))
tambah("WK-9", "Hari sebelumnya 08:05", AW, "Budi, t=23-11-2026 08:05:00", BELUM + "; record=0",
       _waktu(8, 5, 0, hari=-1))


# ---- DP: duplikat ----------------------------------------------------------
def _dp1():
    s = sis()
    s.kirim("2410001234", S05, t(8, 5, 32))
    return f"{s.kirim('2410001234', S05, t(9, 10, 0))}; record={jumlah(s)}"


tambah("DP-1", "Duplikat setelah tutup (P4 sebelum P5)", AW + "; Budi tercatat 08:05:32",
       "Budi, t=09:10:00", sudah("08:05:32") + "; record=1", _dp1)


def _dp2():
    s = sis()
    return f"{s.kirim('2410005678', S05, t(9, 10, 0))}; record={jumlah(s)}"


tambah("DP-2", "Belum absen, kirim setelah tutup", AW + "; Siti belum tercatat",
       "Siti, t=09:10:00", TUTUP + "; record=0", _dp2)


def _dp3():
    s = sis()
    m1 = s.kirim("2410001234", S05, t(8, 5, 0))
    m2 = s.kirim("2410001234", S06, t(10, 5, 0))
    m3 = s.kirim("2410001234", S05, t(8, 7, 0))
    return (f"{m1.startswith('Absensi Berhasil')}; {m2.startswith('Absensi Berhasil')}; "
            f"record={jumlah(s)}; ulang S05={m3}")


tambah("DP-3", "Duplikat lintas sesi: NIM sama, sesi berbeda", "Sesi S05 (08:00) dan S06 (10:00); presensi kosong",
       "Budi: S05 08:05, S06 10:05, lalu S05 08:07",
       f"True; True; record=2; ulang S05={sudah('08:05:00')}", _dp3)


def _dp4():
    s = sis()
    m1 = s.kirim("2410001234", S05, t(8, 5, 0))
    m2 = s.kirim("2410001234", S0, t(8, 6, 0))
    return f"{m1.startswith('Absensi Berhasil')}; {m2.startswith('Absensi Berhasil')}; record={jumlah(s)}"


tambah("DP-4", "ID sesi berawalan sama (MK001-S0 vs MK001-S05)", "Sesi S0 dan S05 sama-sama buka 08:00",
       "Budi: S05 08:05, S0 08:06", "True; True; record=2", _dp4)


def _dp5():
    s = sis()
    s.kirim("2410001234", S05, t(8, 6, 0), "sakit", PDF(500 * 1024))
    return f"{s.kirim('2410001234', S05, t(8, 7, 0))}; record={jumlah(s)}"


tambah("DP-5", "Sakit lalu Hadir pada sesi sama", AW + "; Budi mengajukan Sakit 08:06:00",
       "Budi Hadir, t=08:07:00", sudah("08:06:00") + "; record=1", _dp5)


def _dp6():
    s = sis()
    s.kirim("2410001234", S05, t(8, 5, 0))
    return f"{s.kirim(' 2410001234 ', S05, t(8, 6, 0))}; record={jumlah(s)}"


tambah("DP-6", "Duplikat dengan spasi tepi pada NIM", AW + "; Budi tercatat 08:05:00",
       "' 2410001234 ', t=08:06:00", sudah("08:05:00") + "; record=1", _dp6)


# ---- CO: collision ---------------------------------------------------------
def _co1():
    s = sis()
    laci_s = s.mahasiswa._hash("2410005678")
    laci_a = s.mahasiswa._hash("2410009999")
    m1 = s.kirim("2410005678", S05, t(8, 5, 0))
    m2 = s.kirim("2410009999", S05, t(8, 6, 0))
    d1 = s.kirim("2410005678", S05, t(8, 7, 0))
    d2 = s.kirim("2410009999", S05, t(8, 8, 0))
    return (f"laci sama={laci_s == laci_a}; "
            f"sukses={m1.startswith('Absensi Berhasil') and m2.startswith('Absensi Berhasil')}; "
            f"record={jumlah(s)}; "
            f"duplikat ditolak={d1.startswith('Anda Sudah') and d2.startswith('Anda Sudah')}")


tambah("CO-1", "Collision NIM (Siti dan Andi di laci 3)", AWAL3, "Siti 08:05, Andi 08:06, lalu keduanya diulang",
       "laci sama=True; sukses=True; record=2; duplikat ditolak=True", _co1)


def _co2():
    mhs = [(f"24100{n:05d}", f"Mhs {n}") for n in range(12)]
    s = Sistem(mhs, [dict(d) for d in SESI_DEF], perkiraan_presensi=3)
    berhasil = sum(s.kirim(nim, S05, t(8, 5, i)).startswith("Absensi Berhasil")
                   for i, (nim, _) in enumerate(mhs))
    terpanjang = max(len(s.presensi.isi_laci(i)) for i in range(s.presensi.size))
    jml = jumlah(s)
    ulang = sum(s.kirim(nim, S05, t(8, 6, i)).startswith("Anda Sudah")
                for i, (nim, _) in enumerate(mhs))
    keys = [k for i in range(s.presensi.size) for k, _ in s.presensi.isi_laci(i)]
    return (f"berhasil={berhasil}; antrean terpanjang>1={terpanjang > 1}; record={jml}; "
            f"duplikat ditolak={ulang}; key unik={len(keys) == len(set(keys))}")


tambah("CO-2", "Collision key gabungan pada tabel presensi 5 laci", "12 mhs; DataPresensi 5 laci (paksa collision)",
       "12 NIM berbeda 08:05, lalu diulang 08:06",
       "berhasil=12; antrean terpanjang>1=True; record=12; duplikat ditolak=12; key unik=True", _co2)


# ---- LP: lampiran ----------------------------------------------------------
AL_ = "Sesi MK001-S05 terbuka; Budi belum tercatat"


def _lamp(jenis, lampiran, jam=(8, 6, 0), tambahan=None):
    def f():
        s = sis()
        msg = s.kirim("2410001234", S05, t(*jam), jenis, lampiran)
        hasil = f"{msg}; record={jumlah(s)}"
        if tambahan:
            r = rec(s, "2410001234")
            hasil += "; " + tambahan(r)
        return hasil
    return f


tambah("LP-1", "Sakit tanpa lampiran", AL_, "Budi, sakit, lampiran=None, 08:06:00",
       "Bukti Lampiran Wajib Dilampirkan untuk Status Sakit; record=0", _lamp("sakit", None))
tambah("LP-2", "Izin tanpa lampiran", AL_, "Budi, izin, lampiran=None, 08:06:00",
       "Bukti Lampiran Wajib Dilampirkan untuk Status Izin; record=0", _lamp("izin", None))
tambah("LP-3", "Sakit + surat.pdf 500 KB", AL_, "Budi, sakit, surat.pdf (512000 byte, awal %PDF)",
       pengajuan("Sakit", "Budi Santoso", "2410001234", "08:06:00")
       + "; record=1; verifikasi=pending; ukuran=512000",
       _lamp("sakit", PDF(500 * 1024),
             tambahan=lambda r: f"verifikasi={r['verifikasi']}; ukuran={r['lampiran']['ukuran']}"))
tambah("LP-4", "Izin + PNG valid 10 KB", AL_, "Budi, izin, bukti.png (10240 byte, tanda PNG)",
       pengajuan("Izin", "Budi Santoso", "2410001234", "08:06:00") + "; record=1",
       _lamp("izin", PNG(10 * 1024)))
tambah("LP-5", "Lampiran berekstensi .exe", AL_, "Budi, izin, a.exe", LAMP_SALAH + "; record=0",
       _lamp("izin", {"nama": "a.exe", "isi": b"MZ" + b"0" * 10}))
tambah("LP-6", "Lampiran berekstensi .docx", AL_, "Budi, izin, a.docx", LAMP_SALAH + "; record=0",
       _lamp("izin", {"nama": "a.docx", "isi": b"PK\x03\x04" + b"0" * 10}))
tambah("LP-7", "Lampiran tanpa ekstensi", AL_, "Budi, izin, 'surat'", LAMP_SALAH + "; record=0",
       _lamp("izin", {"nama": "surat", "isi": b"%PDF-1.4"}))
tambah("LP-8", "Isi tidak sesuai ekstensi (.png berisi PDF)", AL_, "Budi, izin, a.png isi %PDF",
       LAMP_SALAH + "; record=0", _lamp("izin", {"nama": "a.png", "isi": b"%PDF-1.4 palsu"}))
tambah("LP-9", "Ukuran 2 MB + 1 byte", AL_, "Budi, izin, a.pdf (2097153 byte)", LAMP_SALAH + "; record=0",
       _lamp("izin", PDF(MAKS_LAMPIRAN + 1)))
tambah("LP-10", "Ukuran tepat 2 MB", AL_, "Budi, izin, foto.jpg (2097152 byte)",
       pengajuan("Izin", "Budi Santoso", "2410001234", "08:06:00") + "; record=1",
       _lamp("izin", JPG(MAKS_LAMPIRAN)))
tambah("LP-11", "Berkas kosong", AL_, "Budi, izin, a.pdf (0 byte)", LAMP_SALAH + "; record=0",
       _lamp("izin", {"nama": "a.pdf", "isi": b""}))
tambah("LP-12", "Ekstensi huruf besar .PDF", AL_, "Budi, sakit, SURAT.PDF (1 KB)",
       pengajuan("Sakit", "Budi Santoso", "2410001234", "08:06:00") + "; record=1",
       _lamp("sakit", {"nama": "SURAT.PDF", "isi": PDF(1024)["isi"]}))
tambah("LP-13", "Sakit tanpa lampiran setelah tutup (P5 sebelum P6)", AL_,
       "Budi, sakit, lampiran=None, 09:10:00", TUTUP + "; record=0", _lamp("sakit", None, jam=(9, 10, 0)))
tambah("LP-14", "Ekstensi .jpeg (spesifikasi hanya menyebut JPG)", AL_, "Budi, izin, foto.jpeg valid",
       LAMP_SALAH + "; record=0", _lamp("izin", JPG(1024, "foto.jpeg")))


# ---- VF: verifikasi --------------------------------------------------------
def _pending():
    s = sis()
    s.kirim("2410001234", S05, t(8, 6, 0), "sakit", PDF(500 * 1024))
    s.kirim("2410005678", S05, t(8, 7, 0), "izin", PNG(2048))
    return s


AVF = "Budi Sakit pending, Siti Izin pending"


def _vf(nim, keputusan, kedua=None):
    def f():
        s = _pending()
        msg = s.verifikasi(nim, S05, keputusan, t(10, 0, 0))
        if kedua:
            msg = s.verifikasi(nim, S05, kedua, t(10, 1, 0))
        r = rec(s, nim)
        return f"{msg}; verifikasi={r['verifikasi']}; status={r['status']}; rekap={status_rekap(r)}"
    return f


tambah("VF-1", "pending -> approved", AVF, "Budi, approved",
       "Pengajuan Sakit Disetujui: Budi Santoso - 2410001234; verifikasi=approved; status=Sakit; rekap=Sakit",
       _vf("2410001234", "approved"))
tambah("VF-2", "pending -> rejected", AVF, "Siti, rejected",
       "Pengajuan Izin Ditolak: Siti Aminah - 2410005678; verifikasi=rejected; status=Izin; rekap=Alpa",
       _vf("2410005678", "rejected"))
tambah("VF-3", "Keputusan kedua ditolak (final)", AVF, "Budi, approved lalu rejected",
       "Pengajuan Sudah Diverifikasi; verifikasi=approved; status=Sakit; rekap=Sakit",
       _vf("2410001234", "approved", kedua="rejected"))


def _vf3b():
    s = _pending()
    return status_rekap(rec(s, "2410001234"))


tambah("VF-4", "Status rekap saat masih pending", AVF, "Budi (belum diverifikasi)",
       "Sakit (menunggu verifikasi)", _vf3b)


def _vf5():
    s = sis()
    s.kirim("2410009999", S05, t(8, 5, 0))
    return s.verifikasi("2410009999", S05, "approved", t(10, 0, 0))


tambah("VF-5", "Verifikasi record Hadir", "Andi Hadir 08:05:00", "Andi, approved",
       "Hanya Pengajuan Izin atau Sakit yang Dapat Diverifikasi", _vf5)
tambah("VF-6", "Verifikasi record tidak ada", "Presensi kosong", "Budi, approved",
       "Data Presensi Tidak Ditemukan",
       lambda: sis().verifikasi("2410001234", S05, "approved", t(10, 0, 0)))


def _vf7():
    try:
        _pending().verifikasi("2410001234", S05, "maybe", t(10, 0, 0))
    except ValueError:
        return "ValueError"
    return "tidak ada galat"


tambah("VF-7", "Keputusan tidak dikenal", AVF, "Budi, 'maybe'", "ValueError", _vf7)


# ---- AL: Alpa --------------------------------------------------------------
PESERTA = [n for n, _ in MHS3]
AAL = "Budi Hadir 08:05; Siti Izin pending; Andi tanpa record; peserta = 3 mhs master"


def _alpa_awal():
    s = sis()
    s.kirim("2410001234", S05, t(8, 5, 0))
    s.kirim("2410005678", S05, t(8, 6, 0), "izin", PNG(2048))
    return s


def _al1():
    s = _alpa_awal()
    pesan, n = s.tutup_sesi(S05, t(8, 59, 59), PESERTA)
    return f"{pesan}; alpa={n}; record={jumlah(s)}"


tambah("AL-1", "Tutup sesi sebelum jam tutup", AAL, "tutup_sesi t=08:59:59",
       "Sesi Belum Ditutup; alpa=0; record=2", _al1)


def _al2():
    s = _alpa_awal()
    pesan, n = s.tutup_sesi(S05, t(9, 0, 0), PESERTA)
    a, b, c = rec(s, "2410009999"), rec(s, "2410001234"), rec(s, "2410005678")
    return (f"{pesan}; alpa={n}; Andi={a['status']}; Budi={b['status']}; "
            f"Siti={c['status']}/{c['verifikasi']}; record={jumlah(s)}")


tambah("AL-2", "Alpa dibentuk tepat 09:00:00", AAL, "tutup_sesi t=09:00:00",
       "Sesi Ditutup; alpa=1; Andi=Alpa; Budi=Hadir; Siti=Izin/pending; record=3", _al2)


def _al3():
    s = _alpa_awal()
    s.tutup_sesi(S05, t(9, 0, 0), PESERTA)
    pesan, n = s.tutup_sesi(S05, t(9, 30, 0), PESERTA)
    return f"alpa={n}; record={jumlah(s)}; waktu Andi={rec(s, '2410009999')['waktu'].strftime('%H:%M:%S')}"


tambah("AL-3", "Tutup sesi dijalankan ulang (idempoten)", AAL + "; sudah ditutup sekali",
       "tutup_sesi t=09:30:00", "alpa=0; record=3; waktu Andi=09:00:00", _al3)


def _al4():
    s = _alpa_awal()
    s.tutup_sesi(S05, t(9, 0, 0), PESERTA)
    msg = s.kirim("2410009999", S05, t(9, 10, 0))
    return f"{msg}; status={rec(s, '2410009999')['status']}; record={jumlah(s)}"


tambah("AL-4", "Mahasiswa Alpa mengirim setelah tutup", AAL + "; sesi sudah ditutup (Andi Alpa)",
       "Andi, t=09:10:00", TUTUP + "; status=Alpa; record=3", _al4)


def _al5():
    s = sis()
    s.kirim("2410001234", S05, t(8, 6, 0), "sakit", PDF(1024))
    s.kirim("2410005678", S05, t(8, 7, 0), "izin", PNG(2048))
    s.verifikasi("2410001234", S05, "approved", t(10, 0, 0))
    s.verifikasi("2410005678", S05, "rejected", t(10, 1, 0))
    s.tutup_sesi(S05, t(9, 5, 0), PESERTA)
    return "; ".join(f"{r['nim']}={status_rekap(r)}" for r in s.rekap_sesi(S05))


tambah("AL-5", "Status rekap akhir", "Budi Sakit approved; Siti Izin rejected; Andi tanpa record; sesi ditutup",
       "rekap_sesi(MK001-S05)", "2410001234=Sakit; 2410005678=Alpa; 2410009999=Alpa", _al5)
tambah("AL-6", "Tutup sesi dengan ID tidak valid", "-", "tutup_sesi 'XX' t=09:05:00",
       SESI_SALAH + "; alpa=0",
       lambda: "{}; alpa={}".format(*sis().tutup_sesi("XX", t(9, 5, 0), PESERTA)))


def _al7():
    s = _alpa_awal()
    s.tutup_sesi(S05, t(9, 0, 0), PESERTA)
    return f"record S06={len(s.rekap_sesi(S06))}; record S05={len(s.rekap_sesi(S05))}"


tambah("AL-7", "Alpa hanya pada sesi yang ditutup", AAL + "; S06 belum ada record", "tutup_sesi S05 t=09:00:00",
       "record S06=0; record S05=3", _al7)


# ---- PG: pengingat ---------------------------------------------------------
def _pg(h, m, sd):
    def f():
        p = sis().pengingat(S05, t(h, m, sd))
        return "None" if p is None else f"{p['tingkat']}; {p['sisa_detik']}; {p['pesan']}"
    return f


APG = "Sesi MK001-S05, batas tepat waktu 08:15:00"
PES = "Pengingat: Absensi Algoritma, batas tepat waktu 24-11-2026 pukul 08:15:00, sisa {} menit"
tambah("PG-1", "601 detik sebelum batas", APG, "t=08:04:59", "None", _pg(8, 4, 59))
tambah("PG-2", "10 menit sebelum batas", APG, "t=08:05:00", "10; 600; " + PES.format(10), _pg(8, 5, 0))
tambah("PG-3", "5 menit sebelum batas", APG, "t=08:10:00", "5; 300; " + PES.format(5), _pg(8, 10, 0))
tambah("PG-4", "1 detik sebelum batas", APG, "t=08:14:59", "5; 1; " + PES.format(1), _pg(8, 14, 59))
tambah("PG-5", "Tepat pada batas", APG, "t=08:15:00", "None", _pg(8, 15, 0))
tambah("PG-6", "Sebelum sesi dibuka", APG, "t=07:55:00", "None", _pg(7, 55, 0))


# ---- BS: sorting dan Binary Search ----------------------------------------
def _bs1():
    s = sis(MHS4)
    for i, (nim, _) in enumerate(MHS4):
        s.kirim(nim, S05, t(8, 5, i))
    data = s.rekap_sesi(S05)
    urut = ",".join(r["nim"] for r in data)
    ada = all(cari_binary(data, nim) is cari_linear(data, nim) is not None for nim, _ in MHS4)
    tak = all(cari_binary(data, x) is None for x in ["2410000000", "12345678", "9"])
    return f"urut={urut}; ditemukan={ada}; tak ada={tak}"


tambah("BS-1", "Rekap terurut dan pencarian cocok dengan Linear Search", "4 mhs hadir pada S05",
       "rekap_sesi lalu cari 4 NIM ada dan 3 NIM tak ada",
       "urut=0012345678,2410001234,2410005678,2410009999; ditemukan=True; tak ada=True", _bs1)

NIMS_VAR = ["9", "10", "100", "0012345678", "2410001234", "24100", "2"]


def _bs2():
    data = [{"nim": n} for n in NIMS_VAR]
    terurut = merge_sort(data, kunci_urut)
    cocok = all(cari_binary(terurut, n) is cari_linear(data, n) for n in NIMS_VAR)
    return f"urut={','.join(r['nim'] for r in terurut)}; ditemukan={cocok}"


tambah("BS-2", "NIM panjang beragam, urutan leksikografis", "7 NIM panjang 1-10 digit",
       "merge_sort(kunci_urut) lalu cari tiap NIM",
       "urut=0012345678,10,100,2,24100,2410001234,9; ditemukan=True", _bs2)


def _bs3():
    data = [{"nim": n} for n in NIMS_VAR]
    numerik = sorted(data, key=lambda r: int(r["nim"]))
    salah = sorted(n for n in NIMS_VAR if cari_binary(numerik, n) is None)
    return f"gagal={salah}"


tambah("BS-3", "Kontrol negatif: urut numerik + pembanding string", "Daftar yang sama, diurutkan numerik",
       "cari_binary pada daftar tidak sesuai aturan",
       "gagal=['0012345678', '10', '2', '24100', '9']", _bs3)


def _bs4():
    rnd = random.Random(42)
    himpunan = set()
    while len(himpunan) < 300:
        himpunan.add("".join(rnd.choice("0123456789") for _ in range(rnd.randint(1, 12))))
    data = [{"nim": n} for n in himpunan]
    terurut = merge_sort(data, kunci_urut)
    tanya = list(himpunan) + ["".join(rnd.choice("0123456789") for _ in range(rnd.randint(1, 12)))
                              for _ in range(300)]
    selisih = sum(cari_binary(terurut, q) is not cari_linear(data, q) for q in tanya)
    return f"selisih={selisih}; data={len(data)}; kueri={len(tanya)}"


tambah("BS-4", "Acak (seed 42) Binary Search vs Linear Search", "300 NIM acak panjang 1-12 digit",
       "300 kueri ada + 300 kueri acak", "selisih=0; data=300; kueri=600", _bs4)
tambah("BS-5", "Daftar kosong dan satu elemen", "-", "cari di [] dan di [{'nim':'5'}]",
       "kosong=None; satu ada=True; satu tak ada=None",
       lambda: f"kosong={cari_binary([], '5')}; satu ada={cari_binary([{'nim': '5'}], '5') is not None}; "
               f"satu tak ada={cari_binary([{'nim': '5'}], '6')}")



# ---- BS (lanjutan): rekap banyak sesi, rentang, kestabilan, hitungan pemeriksaan
def _multi():
    s = sis()
    s.kirim("2410001234", S05, t(8, 5, 0))
    s.kirim("2410001234", S06, t(10, 5, 0))
    s.kirim("2410005678", S06, t(10, 6, 0))
    s.kirim("2410009999", S05, t(8, 7, 0))
    return s


def _bs6():
    s = _multi()
    semua = s.rekap_semua()
    urut = ", ".join(f"{r['nim']}/{r['sesi']}" for r in semua)
    ses = lambda nim: ",".join(r["sesi"] for r in cari_rentang(semua, nim))
    return (f"urut={urut}; Budi={ses('2410001234')}; Siti={ses('2410005678')}; "
            f"Andi={ses('2410009999')}; tak ada={len(cari_rentang(semua, '2410000000'))}")


tambah("BS-6", "Rekap banyak sesi: urut (NIM, sesi) dan pencarian rentang",
       "Budi hadir S05 dan S06; Siti hanya S06; Andi hanya S05",
       "rekap_semua(), cari_rentang tiap NIM dan NIM tak ada",
       "urut=2410001234/MK001-S05, 2410001234/MK001-S06, 2410005678/MK001-S06, 2410009999/MK001-S05; "
       "Budi=MK001-S05,MK001-S06; Siti=MK001-S06; Andi=MK001-S05; tak ada=0", _bs6)


def _bs7():
    s = _multi()
    s5, s6 = s.rekap_sesi(S05), s.rekap_sesi(S06)
    unik = len({r["nim"] for r in s5}) == len(s5) and len({r["nim"] for r in s6}) == len(s6)
    return (f"S05={[r['nim'][-4:] for r in s5]}; S06={[r['nim'][-4:] for r in s6]}; "
            f"NIM unik per sesi={unik}; S05 tidak memuat sesi lain="
            f"{all(r['sesi'] == S05 for r in s5)}")


tambah("BS-7", "Filter sesi: rekap satu sesi hanya memuat sesi itu", "Data BS-6",
       "rekap_sesi(S05), rekap_sesi(S06)",
       "S05=['1234', '9999']; S06=['1234', '5678']; NIM unik per sesi=True; "
       "S05 tidak memuat sesi lain=True", _bs7)


def _bs8():
    rnd = random.Random(42)
    nims = set()
    while len(nims) < 200:
        nims.add("".join(rnd.choice("0123456789") for _ in range(rnd.randint(1, 12))))
    nims = sorted(nims)
    data = [{"nim": n, "sesi": f"S{j}"} for n in nims for j in range(3) if rnd.random() < 0.8]
    rnd.shuffle(data)
    urut = merge_sort(data, kunci_urut_rekap)
    tanya = nims + ["".join(rnd.choice("0123456789") for _ in range(rnd.randint(1, 12))) for _ in range(200)]
    selisih = sum(
        [r["sesi"] for r in cari_rentang(urut, q)] != sorted(r["sesi"] for r in data if r["nim"] == q)
        for q in tanya)
    terurut = all(kunci_urut_rekap(urut[i]) < kunci_urut_rekap(urut[i + 1]) for i in range(len(urut) - 1))
    return f"selisih={selisih}; kueri={len(tanya)}; urut ketat={terurut}"


tambah("BS-8", "Acak (seed 42): rentang vs penyaringan linear", "200 NIM x sampai 3 sesi, NIM panjang beragam",
       "cari_rentang untuk 200 NIM ada + 200 NIM acak", "selisih=0; kueri=400; urut ketat=True", _bs8)


def _bs9():
    data = [{"nim": "5", "sesi": "c"}, {"nim": "3", "sesi": "z"}, {"nim": "5", "sesi": "a"},
            {"nim": "3", "sesi": "b"}, {"nim": "5", "sesi": "b"}]
    a = merge_sort(data, kunci_urut)
    b = sorted(data, key=kunci_urut)
    stabil = [r["sesi"] for r in a if r["nim"] == "5"] == ["c", "a", "b"]
    return f"merge sort = sorted: {a == b}; stabil: {stabil}"


tambah("BS-9", "Merge Sort buatan sendiri setara sorted() (Timsort) dan stabil", "5 record dengan NIM kembar",
       "merge_sort vs sorted pada kunci_urut", "merge sort = sorted: True; stabil: True", _bs9)


def _bs10():
    d = [{"nim": "2"}, {"nim": "5"}, {"nim": "7"}]
    f = lambda q: (batas_bawah(d, q), batas_atas(d, q))
    return f"kosong={(batas_bawah([], '1'), batas_atas([], '1'))}; kecil={f('1')}; ada={f('5')}; besar={f('9')}"


tambah("BS-10", "Batas bawah/atas: daftar kosong, di bawah, ada, di atas semua", "daftar NIM 2, 5, 7",
       "batas_bawah dan batas_atas", "kosong=(0, 0); kecil=(0, 0); ada=(1, 2); besar=(3, 3)", _bs10)


def _bs11():
    n = 1000
    data = [{"nim": f"{i:010d}"} for i in range(n)]
    biner = []
    for d in data:
        h = [0]
        cari_binary(data, d["nim"], h)
        biner.append(h[0])
    h = [0]
    cari_linear(data, data[0]["nim"], h); l1 = h[0]
    h = [0]
    cari_linear(data, data[-1]["nim"], h); ln = h[0]
    h = [0]
    cari_linear(data, "x", h); lg = h[0]
    return (f"biner maks={max(biner)}; biner terbaik={min(biner)}; linear terbaik={l1}; "
            f"linear terburuk={ln}; linear gagal={lg}")


tambah("BS-11", "Jumlah pemeriksaan: terbaik dan terburuk (n=1000)", "1000 NIM terurut",
       "hitung pemeriksaan cari_binary (semua NIM) dan cari_linear (pertama, terakhir, tak ada)",
       "biner maks=10; biner terbaik=1; linear terbaik=1; linear terburuk=1000; linear gagal=1000", _bs11)


# ---- DT: determinisme dan invarian ----------------------------------------
def _dt1():
    with open(os.path.join(FOLDER, "presensi_lengkap.py"), encoding="utf-8") as f:
        sumber = f.read()
    pola = r"datetime\.now|utcnow|\.today\(|time\.time\(|time\.monotonic|import time\b"
    return f"pola jam nyata ditemukan={re.findall(pola, sumber)}"


tambah("DT-1", "Tidak ada pemanggilan jam sistem di implementasi", "-",
       "pindai teks presensi_lengkap.py", "pola jam nyata ditemukan=[]", _dt1)


def _skenario():
    s = sis(MHS4)
    hasil = [
        s.kirim("2410001234", S05, t(8, 5, 0)),
        s.kirim("2410001234", S05, t(8, 6, 0)),
        s.kirim("2410005678", S05, t(8, 20, 0)),
        s.kirim("2410009999", S05, t(8, 7, 0), "sakit", None),
        s.kirim("2410009999", S05, t(8, 8, 0), "sakit", PDF(2048)),
        s.kirim("0012345678", S05, t(9, 0, 0)),
        s.verifikasi("2410009999", S05, "approved", t(10, 0, 0)),
        str(s.tutup_sesi(S05, t(9, 30, 0), [n for n, _ in MHS4])),
    ]
    return s, hasil


tambah("DT-2", "Pemutaran ulang skenario menghasilkan keluaran identik", "Skenario 8 langkah pada dua sistem baru",
       "jalankan skenario dua kali", "identik=True; langkah=8",
       lambda: (lambda a, b: f"identik={a[1] == b[1]}; langkah={len(a[1])}")(_skenario(), _skenario()))


def _dt3():
    s, _ = _skenario()
    pasangan = [(k, v) for i in range(s.presensi.size) for k, v in s.presensi.isi_laci(i)]
    unik = len({k for k, _ in pasangan}) == len(pasangan)
    sesuai = all(k == make_key(v["nim"], v["sesi"]) for k, v in pasangan)
    return f"key unik={unik}; key sesuai isi={sesuai}; record={len(pasangan)}"


tambah("DT-3", "Invarian satu record per (NIM, sesi) setelah skenario campuran", "Skenario DT-2",
       "pindai seluruh laci DataPresensi", "key unik=True; key sesuai isi=True; record=4", _dt3)


# --------------------------------------------------------------------------
# Eksekusi: satu test unittest per kasus
# --------------------------------------------------------------------------
HASIL = {}


class TestFungsional(unittest.TestCase):
    pass


def _buat(kasus):
    def uji(self):
        try:
            actual = kasus["aksi"]()
        except Exception as e:  # galat tak terduga dicatat sebagai actual
            actual = f"EXCEPTION {type(e).__name__}: {e}"
        status = "LULUS" if actual == kasus["expected"] else "GAGAL"
        HASIL[kasus["id"]] = dict(kasus, actual=actual, status=status)
        self.assertEqual(kasus["expected"], actual, msg=kasus["id"])
    return uji


for _i, _k in enumerate(KASUS):
    setattr(TestFungsional, f"test_{_i:03d}_{_k['id'].replace('-', '_')}", _buat(_k))


class Tee(io.TextIOBase):
    def __init__(self, *aliran):
        self.aliran = aliran

    def write(self, teks):
        for a in self.aliran:
            a.write(teks)
        return len(teks)

    def flush(self):
        for a in self.aliran:
            a.flush()


BELUM_DIUJI = [
    "Hitung mundur real-time di layar: belum diimplementasikan (UI di luar cakupan); hanya teks pengingat dan sisa detik yang diuji (PG-1..PG-6).",
    "Akses serentak dan operasi atomik: di luar cakupan; hanya simulasi interleaving di uji_key_gabungan.py (K6) yang memperlihatkan keterbatasannya.",
    "Autentikasi dosen dan otorisasi verifikasi: di luar cakupan; verifikasi() tidak memeriksa pemanggil.",
    "Penyimpanan berkas lampiran ke disk dan pemindaian isi berkas: hanya ekstensi, ukuran, dan tanda awal berkas yang diuji.",
    "Benchmark kecepatan 1.000/10.000/100.000 data: dijalankan terpisah, bukan bagian suite fungsional.",
    "Perilaku pada tabel yang penuh (tanpa rehashing): tidak diuji.",
]


def tulis_laporan(hasil_runner, versi_py):
    urut = [HASIL[k["id"]] for k in KASUS if k["id"] in HASIL]
    lulus = sum(r["status"] == "LULUS" for r in urut)
    gagal = len(urut) - lulus
    with open(os.path.join(FOLDER, "hasil_uji_fungsional.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["ID", "Kondisi", "Kondisi awal", "Input", "Expected", "Actual", "Status", "Bukti"])
        for r in urut:
            w.writerow([r["id"], r["kondisi"], r["awal"], r["masukan"], r["expected"], r["actual"],
                        r["status"], f"uji_fungsional.py:{r['baris']}"])

    def sel(x):
        return str(x).replace("|", "\\|")

    baris = [
        "# Hasil uji fungsional",
        "",
        f"- Python {versi_py}; waktu disuntikkan (tanggal sesi 24-11-2026), tanpa jam sistem.",
        f"- Test dijalankan oleh unittest: {hasil_runner.testsRun}; kasus tercatat di tabel: {len(urut)}.",
        f"- **Lulus: {lulus}; gagal: {gagal}.**",
        "- Bukti: kolom Bukti menunjuk baris definisi kasus di `uji_fungsional.py`; "
        "keluaran runner lengkap ada di `output_test_runner.txt`.",
        "",
        "## Cakupan per kelompok",
        "",
        "| Kelompok | Kasus | Lulus |",
        "|---|---|---|",
    ]
    for pref, nama in [("TR", "Trace ilustratif (Table 4-5)"), ("VL", "Validasi masukan"),
                       ("WK", "Jendela waktu"), ("DP", "Duplikat"), ("CO", "Collision"),
                       ("LP", "Lampiran"), ("VF", "Verifikasi"), ("AL", "Alpa"),
                       ("PG", "Pengingat"), ("BS", "Sorting dan Binary Search"),
                       ("DT", "Determinisme dan invarian")]:
        grup = [r for r in urut if r["id"].startswith(pref + "-")]
        baris.append(f"| {nama} | {len(grup)} | {sum(r['status'] == 'LULUS' for r in grup)} |")
    baris += ["", "## Tidak diuji atau belum diimplementasikan", ""]
    baris += [f"- {x}" for x in BELUM_DIUJI]
    baris += ["", "## Tabel kasus uji", "",
              "| ID | Kondisi | Kondisi awal | Input | Expected | Actual | Status | Bukti |",
              "|---|---|---|---|---|---|---|---|"]
    for r in urut:
        baris.append("| " + " | ".join(sel(x) for x in [
            r["id"], r["kondisi"], r["awal"], r["masukan"], r["expected"], r["actual"],
            r["status"], f"uji_fungsional.py:{r['baris']}"]) + " |")
    with open(os.path.join(FOLDER, "hasil_uji_fungsional.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(baris) + "\n")
    return lulus, gagal, len(urut)


def main():
    berkas = open(os.path.join(FOLDER, "output_test_runner.txt"), "w", encoding="utf-8")
    runner = unittest.TextTestRunner(stream=Tee(sys.stdout, berkas), verbosity=2)
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(TestFungsional)
    hasil = runner.run(suite)
    lulus, gagal, n = tulis_laporan(hasil, sys.version.split()[0])
    ringkas = (f"\nRINGKASAN: dijalankan={hasil.testsRun}; tercatat={n}; "
               f"lulus={lulus}; gagal={gagal}; galat runner={len(hasil.errors)}\n")
    sys.stdout.write(ringkas)
    berkas.write(ringkas)
    berkas.close()
    sys.exit(0 if hasil.wasSuccessful() else 1)


if __name__ == "__main__":
    main()
