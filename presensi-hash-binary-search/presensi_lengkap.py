"""
Lampiran C - Implementasi presensi lengkap (sinkron dengan Table 1-2)
Makalah: Presensi Mahasiswa Berbasis Hash Table dan Binary Search

Prasyarat: lampiran_trace_hash.py dan uji_key_gabungan.py di folder yang sama.
Jalankan  : python3 presensi_lengkap.py

Status implementasi
  Diimplementasikan : alur Hadir/Terlambat/Izin/Sakit, validasi lampiran,
                      verifikasi pending/approved/rejected, pembentukan Alpa,
                      jendela waktu (buka/batas/tutup), teks pengingat,
                      sorting + Binary Search dengan aturan urutan yang sama.
  Belum diimplementasikan : hitung mundur real-time di layar (UI), autentikasi
                      dosen, penyimpanan lampiran ke disk, akses serentak.
"""

import math
from datetime import datetime, timedelta

from lampiran_trace_hash import HashTable
from uji_key_gabungan import make_key

MAKS_LAMPIRAN = 2 * 1024 * 1024  # 2 MB = 2.097.152 byte
TANDA_BERKAS = {                  # tanda awal isi berkas per ekstensi
    "pdf": (b"%PDF",),
    "jpg": (b"\xff\xd8\xff",),
    "png": (b"\x89PNG\r\n\x1a\n",),
}


def tgl(dt):
    return dt.strftime("%d-%m-%Y")


def jam(dt):
    return dt.strftime("%H:%M:%S")


def tgl_jam(dt):
    return f"{tgl(dt)} pukul {jam(dt)}"


# --------------------------------------------------------------------------
# Sorting dan Binary Search: satu aturan urutan untuk keduanya
# --------------------------------------------------------------------------
def kunci_urut(record):
    """Aturan urutan rekap: field NIM sebagai string, urutan leksikografis
    menurut kode karakter (bukan urutan numerik). Dipakai oleh sorting DAN
    Binary Search."""
    return record["nim"]


def merge_sort(data, kunci):
    if len(data) <= 1:
        return list(data)
    tengah = len(data) // 2
    kiri = merge_sort(data[:tengah], kunci)
    kanan = merge_sort(data[tengah:], kunci)
    hasil, i, j = [], 0, 0
    while i < len(kiri) and j < len(kanan):
        if kunci(kanan[j]) < kunci(kiri[i]):
            hasil.append(kanan[j])
            j += 1
        else:
            hasil.append(kiri[i])
            i += 1
    hasil.extend(kiri[i:])
    hasil.extend(kanan[j:])
    return hasil


def cari_binary(daftar, nim, hitung=None):
    """Binary Search iteratif. daftar harus terurut menurut kunci_urut dan
    memuat NIM unik (rekap satu sesi). Ruang bantu O(1); paling banyak
    floor(log2 n) + 1 pemeriksaan elemen tengah.
    hitung: daftar satu elemen [0] untuk menghitung pemeriksaan (opsional)."""
    kiri, kanan = 0, len(daftar) - 1
    while kiri <= kanan:
        tengah = (kiri + kanan) // 2          # pembagian bulat
        if hitung is not None:
            hitung[0] += 1
        kunci = kunci_urut(daftar[tengah])    # bandingkan field NIM
        if nim == kunci:
            return daftar[tengah]
        if nim < kunci:
            kanan = tengah - 1
        else:
            kiri = tengah + 1
    return None


def cari_linear(daftar, nim, hitung=None):
    for rec in daftar:
        if hitung is not None:
            hitung[0] += 1
        if rec["nim"] == nim:
            return rec
    return None


# Rekap yang mencakup banyak sesi: NIM tidak lagi unik. Urutan rekap memakai
# pasangan (NIM, ID Sesi), unik per record. Pencarian per NIM mengembalikan
# SEMUA record yang cocok (rentang), bukan satu record.
def kunci_urut_rekap(record):
    return (record["nim"], record["sesi"])


def batas_bawah(daftar, nim):
    """Indeks pertama dengan NIM >= nim (daftar terurut menurut kunci_urut_rekap)."""
    kiri, kanan = 0, len(daftar)
    while kiri < kanan:
        tengah = (kiri + kanan) // 2
        if kunci_urut(daftar[tengah]) < nim:
            kiri = tengah + 1
        else:
            kanan = tengah
    return kiri


def batas_atas(daftar, nim):
    """Indeks pertama dengan NIM > nim."""
    kiri, kanan = 0, len(daftar)
    while kiri < kanan:
        tengah = (kiri + kanan) // 2
        if nim < kunci_urut(daftar[tengah]):
            kanan = tengah
        else:
            kiri = tengah + 1
    return kiri


def cari_rentang(daftar, nim):
    """Semua record ber-NIM sama: dua Binary Search O(L log N) + O(k) salinan."""
    return daftar[batas_bawah(daftar, nim):batas_atas(daftar, nim)]


# --------------------------------------------------------------------------
# Validasi lampiran
# --------------------------------------------------------------------------
def lampiran_valid(lampiran):
    """Ekstensi pdf/jpg/png, ukuran 1..2 MB, dan isi sesuai ekstensi."""
    nama = lampiran.get("nama", "")
    isi = lampiran.get("isi", b"")
    if "." not in nama:
        return False
    ekstensi = nama.rsplit(".", 1)[1].lower()
    if ekstensi not in TANDA_BERKAS:
        return False
    if not (0 < len(isi) <= MAKS_LAMPIRAN):
        return False
    return any(isi.startswith(t) for t in TANDA_BERKAS[ekstensi])


# --------------------------------------------------------------------------
class Sistem:
    def __init__(self, mahasiswa, sesi, perkiraan_presensi=100):
        self.mahasiswa = HashTable(len(mahasiswa))
        for nim, nama in mahasiswa:
            self.mahasiswa.put(nim, nama)
        self.sesi = HashTable(len(sesi))
        for s in sesi:
            self.sesi.put(s["id"], s)
        self.presensi = HashTable(perkiraan_presensi)

    # ---- alur pengiriman -------------------------------------------------
    def kirim(self, nim, sesi_id, sekarang, jenis="hadir", lampiran=None, keterangan=""):
        if jenis not in ("hadir", "izin", "sakit"):
            raise ValueError("jenis harus hadir, izin, atau sakit")

        # P1: NIM string, hanya angka ASCII 0-9, tidak kosong (spasi tepi dibuang)
        if not isinstance(nim, str):
            return "Format NIM Tidak Valid"
        nim = nim.strip()
        if not nim or not (nim.isascii() and nim.isdigit()):
            return "Format NIM Tidak Valid"
        # P2 (ID sesi non-string ditolak sebelum hashing)
        sesi = self.sesi.get(sesi_id) if isinstance(sesi_id, str) else None
        if sesi is None:
            return "ID Sesi Tidak Valid"
        # P3
        nama = self.mahasiswa.get(nim)
        if nama is None:
            return "NIM Tidak Terdaftar"

        key = make_key(nim, sesi_id)
        ditutup = (f"Sesi Absensi Telah Ditutup pada {tgl_jam(sesi['tutup'])}, "
                   "hubungi dosen untuk verifikasi")
        # P4 (sebelum P5): duplikat
        ada = self.presensi.get(key)
        if ada is not None:
            if ada["sumber"] == "mahasiswa":
                return f"Anda Sudah Melakukan Absensi pada {tgl_jam(ada['waktu'])}"
            return ditutup  # Alpa bentukan sistem hanya ada setelah sesi ditutup
        # P5: jendela waktu
        if sekarang < sesi["buka"]:
            return f"Sesi Absensi Belum Dibuka, dibuka pada {tgl_jam(sesi['buka'])}"
        if sekarang >= sesi["tutup"]:
            return ditutup

        # P6: lampiran (hanya Izin dan Sakit)
        status = {"izin": "Izin", "sakit": "Sakit"}.get(jenis)
        meta = None
        if status:
            if lampiran is None:
                return f"Bukti Lampiran Wajib Dilampirkan untuk Status {status}"
            if not lampiran_valid(lampiran):
                return "Format atau Ukuran Bukti Tidak Valid (PDF/JPG/PNG, maksimal 2 MB)"
            meta = {"nama": lampiran["nama"], "ukuran": len(lampiran["isi"])}
        else:
            status = "Hadir" if sekarang <= sesi["batas"] else "Terlambat"

        self.presensi.put(key, {
            "nim": nim, "nama": nama, "sesi": sesi_id, "status": status,
            "waktu": sekarang, "verifikasi": "pending" if meta else None,
            "lampiran": meta, "keterangan": keterangan, "sumber": "mahasiswa",
        })
        ket = f"{nama} - {nim} pada {tgl_jam(sekarang)}"
        if meta:
            return f"Pengajuan {status} Berhasil: {ket}, bukti terlampir, menunggu verifikasi dosen"
        if status == "Terlambat":
            return f"Absensi Tercatat Terlambat: {ket} (Terlambat)"
        return f"Absensi Berhasil: {ket} (Hadir)"

    # ---- verifikasi dosen: pending -> approved | rejected -----------------
    def verifikasi(self, nim, sesi_id, keputusan, sekarang, catatan=""):
        if keputusan not in ("approved", "rejected"):
            raise ValueError("keputusan harus approved atau rejected")
        key = make_key(nim, sesi_id)
        rec = self.presensi.get(key)
        if rec is None:
            return "Data Presensi Tidak Ditemukan"
        if rec["status"] not in ("Izin", "Sakit"):
            return "Hanya Pengajuan Izin atau Sakit yang Dapat Diverifikasi"
        if rec["verifikasi"] != "pending":
            return "Pengajuan Sudah Diverifikasi"
        baru = dict(rec)
        baru.update(verifikasi=keputusan, catatan_dosen=catatan, waktu_verifikasi=sekarang)
        self.presensi.put(key, baru)  # pembaruan disengaja pada key yang sama
        hasil = "Disetujui" if keputusan == "approved" else "Ditolak"
        return f"Pengajuan {rec['status']} {hasil}: {rec['nama']} - {nim}"

    # ---- pembentukan Alpa setelah sesi ditutup -----------------------------
    def tutup_sesi(self, sesi_id, sekarang, peserta):
        """Membentuk record Alpa untuk peserta tanpa record. Idempoten."""
        sesi = self.sesi.get(sesi_id) if isinstance(sesi_id, str) else None
        if sesi is None:
            return "ID Sesi Tidak Valid", 0
        if sekarang < sesi["tutup"]:
            return "Sesi Belum Ditutup", 0
        dibuat = 0
        for nim in peserta:
            key = make_key(nim, sesi_id)
            if self.presensi.get(key) is None:      # periksa dulu, jangan menimpa
                self.presensi.put(key, {
                    "nim": nim, "nama": self.mahasiswa.get(nim), "sesi": sesi_id,
                    "status": "Alpa", "waktu": sesi["tutup"], "verifikasi": None,
                    "lampiran": None, "keterangan": "dibentuk sistem", "sumber": "sistem",
                })
                dibuat += 1
        return "Sesi Ditutup", dibuat

    # ---- pengingat batas tepat waktu ----------------------------------------
    def pengingat(self, sesi_id, sekarang):
        sesi = self.sesi.get(sesi_id) if isinstance(sesi_id, str) else None
        if sesi is None or sekarang < sesi["buka"]:
            return None
        sisa = (sesi["batas"] - sekarang).total_seconds()
        if not (0 < sisa <= 600):
            return None
        menit = math.ceil(sisa / 60)
        return {
            "tingkat": 5 if sisa <= 300 else 10,
            "sisa_detik": int(sisa),  # dasar hitung mundur di UI (belum diimplementasikan)
            "pesan": (f"Pengingat: Absensi {sesi['matkul']}, batas tepat waktu "
                      f"{tgl_jam(sesi['batas'])}, sisa {menit} menit"),
        }

    # ---- rekap ----------------------------------------------------------------
    def catatan_sesi(self, sesi_id):
        """Tahap 1 rekap satu sesi: telusuri seluruh DataPresensi, saring sesi.
        O(B_A + A * L_S); hasil belum terurut."""
        hasil = []
        for i in range(self.presensi.size):
            hasil.extend(v for _, v in self.presensi.isi_laci(i) if v["sesi"] == sesi_id)
        return hasil

    def rekap_sesi(self, sesi_id, pengurut=None):
        """Tahap 1 + 2: saring sesi lalu urutkan menurut NIM (unik dalam satu sesi).
        pengurut(data, kunci) default: merge_sort buatan sendiri."""
        pengurut = pengurut or merge_sort
        return pengurut(self.catatan_sesi(sesi_id), kunci_urut)

    def semua_catatan(self):
        hasil = []
        for i in range(self.presensi.size):
            hasil.extend(v for _, v in self.presensi.isi_laci(i))
        return hasil

    def rekap_semua(self, pengurut=None):
        """Rekap seluruh sesi, terurut menurut (NIM, ID Sesi)."""
        pengurut = pengurut or merge_sort
        return pengurut(self.semua_catatan(), kunci_urut_rekap)


def status_rekap(rec):
    """Status akhir untuk rekap."""
    if rec["status"] in ("Hadir", "Terlambat", "Alpa"):
        return rec["status"]
    if rec["verifikasi"] == "approved":
        return rec["status"]
    if rec["verifikasi"] == "rejected":
        return "Alpa"
    return f"{rec['status']} (menunggu verifikasi)"


# --------------------------------------------------------------------------
HARI = datetime(2026, 11, 24)


def t(h, m, s=0):
    return HARI + timedelta(hours=h, minutes=m, seconds=s)


def sistem_baru():
    return Sistem(
        [("2410001234", "Budi Santoso"), ("2410005678", "Siti Aminah"),
         ("2410009999", "Andi Wijaya"), ("0012345678", "Dewi Lestari")],
        [{"id": "MK001-S05", "matkul": "Algoritma", "buka": t(8, 0),
          "batas": t(8, 15), "tutup": t(9, 0)}],
    )


PDF_500KB = {"nama": "surat.pdf", "isi": b"%PDF-1.4" + b"0" * (500 * 1024 - 8)}


def main():
    lulus = total = 0

    def periksa(nama, kondisi, ket=""):
        nonlocal lulus, total
        total += 1
        lulus += bool(kondisi)
        print(f"  [{'LULUS' if kondisi else 'GAGAL'}] {nama}" + (f" -> {ket}" if ket else ""))

    S = "MK001-S05"

    print("C1. Jendela waktu (buka 08:00, batas 08:15, tutup 09:00)")
    s = sistem_baru()
    pesan = s.kirim("2410001234", S, t(8, 5, 32))
    periksa("08:05:32 Hadir", pesan == "Absensi Berhasil: Budi Santoso - 2410001234 "
            "pada 24-11-2026 pukul 08:05:32 (Hadir)", pesan)
    periksa("07:59:59 belum dibuka",
            s.kirim("2410005678", S, t(7, 59, 59)).startswith("Sesi Absensi Belum Dibuka"))
    periksa("08:00:00 Hadir (batas buka inklusif)",
            s.kirim("2410005678", S, t(8, 0, 0)).endswith("(Hadir)"))
    periksa("08:15:00 Hadir (batas tepat waktu inklusif)",
            s.kirim("2410009999", S, t(8, 15, 0)).endswith("(Hadir)"))
    periksa("08:15:01 Terlambat",
            s.kirim("0012345678", S, t(8, 15, 1)).startswith("Absensi Tercatat Terlambat"))
    s = sistem_baru()
    periksa("08:59:59 masih diterima (Terlambat)",
            s.kirim("2410001234", S, t(8, 59, 59)).startswith("Absensi Tercatat Terlambat"))
    periksa("09:00:00 ditutup (batas tutup eksklusif)",
            s.kirim("2410005678", S, t(9, 0, 0)).startswith("Sesi Absensi Telah Ditutup pada 24-11-2026 pukul 09:00:00"))

    print("C2. Prioritas duplikat sebelum sesi tutup (P4 sebelum P5)")
    s = sistem_baru()
    s.kirim("2410001234", S, t(8, 5, 32))
    periksa("sudah absen lalu kirim ulang 09:10 -> pesan duplikat",
            s.kirim("2410001234", S, t(9, 10)) == "Anda Sudah Melakukan Absensi pada 24-11-2026 pukul 08:05:32")
    periksa("belum absen kirim 09:10 -> pesan ditutup",
            s.kirim("2410005678", S, t(9, 10)).startswith("Sesi Absensi Telah Ditutup"))

    print("C3. Validasi NIM dan input")
    periksa("huruf ditolak di P1", s.kirim("24ABC", S, t(8, 5)) == "Format NIM Tidak Valid")
    periksa("digit Unicode ditolak (isdigit saja tidak cukup)",
            "²".isdigit() and s.kirim("²", S, t(8, 5)) == "Format NIM Tidak Valid"
            and s.kirim("٢٤١٠٠٠١٢٣٤", S, t(8, 5)) == "Format NIM Tidak Valid")
    periksa("spasi tepi dibuang", s.kirim(" 2410009999 ", S, t(8, 6)).startswith("Absensi Berhasil"))
    periksa("ID sesi tidak ada", s.kirim("2410009999", "XX", t(8, 6)) == "ID Sesi Tidak Valid")
    periksa("NIM tidak terdaftar", s.kirim("2410000000", S, t(8, 6)) == "NIM Tidak Terdaftar")

    print("C4. Izin/Sakit dan validasi lampiran")
    s = sistem_baru()
    periksa("Sakit tanpa lampiran ditolak",
            s.kirim("2410001234", S, t(8, 5), "sakit") == "Bukti Lampiran Wajib Dilampirkan untuk Status Sakit")
    pesan = s.kirim("2410001234", S, t(8, 6), "sakit", PDF_500KB)
    periksa("Sakit + surat.pdf 500 KB diterima (pending)",
            pesan.startswith("Pengajuan Sakit Berhasil") and pesan.endswith("menunggu verifikasi dosen"), pesan)
    galat = "Format atau Ukuran Bukti Tidak Valid (PDF/JPG/PNG, maksimal 2 MB)"
    kasus = {
        "ekstensi .exe": {"nama": "a.exe", "isi": b"MZ" + b"0" * 10},
        "tanpa ekstensi": {"nama": "surat", "isi": b"%PDF-1.4"},
        "ukuran 2 MB + 1 byte": {"nama": "a.pdf", "isi": b"%PDF" + b"0" * (MAKS_LAMPIRAN - 3)},
        "berkas kosong": {"nama": "a.pdf", "isi": b""},
        "isi tidak sesuai ekstensi": {"nama": "a.png", "isi": b"%PDF-1.4 palsu"},
    }
    for nama_kasus, lamp in kasus.items():
        periksa(f"lampiran ditolak: {nama_kasus}",
                s.kirim("2410005678", S, t(8, 7), "izin", lamp) == galat)
    periksa("batas tepat 2 MB diterima",
            s.kirim("2410005678", S, t(8, 8), "izin",
                    {"nama": "foto.JPG", "isi": b"\xff\xd8\xff" + b"0" * (MAKS_LAMPIRAN - 3)}
                    ).startswith("Pengajuan Izin Berhasil"))

    print("C5. Transisi verifikasi pending -> approved | rejected")
    periksa("Sakit (Budi) disetujui",
            s.verifikasi("2410001234", S, "approved", t(10, 0)) == "Pengajuan Sakit Disetujui: Budi Santoso - 2410001234")
    periksa("keputusan kedua pada pengajuan yang sama ditolak",
            s.verifikasi("2410001234", S, "rejected", t(10, 1)) == "Pengajuan Sudah Diverifikasi")
    periksa("Izin (Siti) ditolak",
            s.verifikasi("2410005678", S, "rejected", t(10, 2)) == "Pengajuan Izin Ditolak: Siti Aminah - 2410005678")
    s.kirim("2410009999", S, t(8, 9))
    periksa("record Hadir tidak dapat diverifikasi",
            s.verifikasi("2410009999", S, "approved", t(10, 3)) == "Hanya Pengajuan Izin atau Sakit yang Dapat Diverifikasi")
    periksa("record tidak ada", s.verifikasi("0012345678", S, "approved", t(10, 3)) == "Data Presensi Tidak Ditemukan")
    periksa("tetap satu record per pasangan NIM-sesi",
            len({(r['nim'], r['sesi']) for r in s.rekap_sesi(S)}) == len(s.rekap_sesi(S)) == 3)

    print("C6. Pembentukan Alpa setelah sesi ditutup")
    pesan, n = s.tutup_sesi(S, t(8, 59), ["2410001234", "2410005678", "2410009999", "0012345678"])
    periksa("sebelum 09:00 ditolak", pesan == "Sesi Belum Ditutup" and n == 0)
    pesan, n = s.tutup_sesi(S, t(9, 5), ["2410001234", "2410005678", "2410009999", "0012345678"])
    periksa("setelah 09:00 hanya peserta tanpa record yang menjadi Alpa", n == 1, f"{n} Alpa dibentuk")
    periksa("dijalankan ulang: idempoten, tidak menimpa", s.tutup_sesi(S, t(9, 6), ["2410001234", "0012345678"])[1] == 0)
    periksa("peserta Alpa mengirim ulang -> pesan ditutup",
            s.kirim("0012345678", S, t(9, 7)).startswith("Sesi Absensi Telah Ditutup"))
    rekap = {r["nim"]: status_rekap(r) for r in s.rekap_sesi(S)}
    periksa("status rekap: Sakit disetujui, Izin ditolak menjadi Alpa, Hadir, Alpa",
            rekap == {"0012345678": "Alpa", "2410001234": "Sakit",
                      "2410005678": "Alpa", "2410009999": "Hadir"}, str(rekap))

    print("C7. Pengingat batas tepat waktu")
    s = sistem_baru()
    periksa("11 menit sebelum batas: tidak ada", s.pengingat(S, t(8, 4, 0)) is None)
    p = s.pengingat(S, t(8, 5, 0))
    periksa("10 menit sebelum batas: tingkat 10", p and p["tingkat"] == 10 and "sisa 10 menit" in p["pesan"], p and p["pesan"])
    p = s.pengingat(S, t(8, 10, 0))
    periksa("5 menit sebelum batas: tingkat 5", p and p["tingkat"] == 5 and "sisa 5 menit" in p["pesan"])
    periksa("pada batas 08:15:00: tidak ada", s.pengingat(S, t(8, 15, 0)) is None)
    periksa("sebelum sesi dibuka: tidak ada", s.pengingat(S, t(7, 55, 0)) is None)

    print("C8. Sorting dan Binary Search dengan aturan urutan yang sama")
    nims = ["9", "10", "100", "0012345678", "2410001234", "24100", "2"]
    data = [{"nim": n} for n in nims]
    terurut = merge_sort(data, kunci_urut)
    periksa("urutan leksikografis",
            [r["nim"] for r in terurut] == ["0012345678", "10", "100", "2", "24100", "2410001234", "9"],
            str([r["nim"] for r in terurut]))
    periksa("Binary Search = Linear Search untuk semua NIM ada",
            all(cari_binary(terurut, n) is cari_linear(data, n) is not None for n in nims))
    periksa("NIM tidak ada -> None (tidak ada salah cocok)",
            all(cari_binary(terurut, n) is None for n in ["1", "3", "0", "99999999999", "24100012"]))
    numerik = sorted(data, key=lambda r: int(r["nim"]))
    salah = [n for n in nims if cari_binary(numerik, n) is None]
    periksa("urutan numerik + pembanding string menghasilkan kegagalan (bukti perlunya aturan sama)",
            len(salah) > 0, f"tidak ditemukan padahal ada: {salah}")

    print(f"\nRingkasan: {lulus}/{total} pemeriksaan lulus")


if __name__ == "__main__":
    main()
