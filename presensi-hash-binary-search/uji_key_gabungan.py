"""
Lampiran B - Uji correctness key gabungan NIM + ID Sesi
Makalah: Presensi Mahasiswa Berbasis Hash Table dan Binary Search

Prasyarat: lampiran_trace_hash.py berada di folder yang sama.
Jalankan  : python3 uji_key_gabungan.py
"""

from lampiran_trace_hash import HashTable


# --------------------------------------------------------------------------
# Encoding pasangan (NIM, ID Sesi)
# --------------------------------------------------------------------------
def make_key(nim, sesi):
    """Encoding berawalan panjang: '<len(nim)>:<nim>|<sesi>'.

    Injektif untuk semua string: panjang NIM dibaca dulu, lalu tepat sebanyak
    itu karakter diambil sebagai NIM, sisanya setelah '|' adalah ID Sesi.
    NIM harus string (bukan int) agar leading zero tidak hilang.
    """
    if not isinstance(nim, str) or not isinstance(sesi, str):
        raise TypeError("NIM dan ID Sesi harus bertipe str")
    return f"{len(nim)}:{nim}|{sesi}"


def naive_key(nim, sesi):
    """Penggabungan sederhana dengan pemisah; ambigu bila komponen memuat pemisah."""
    return f"{nim}-{sesi}"


def semua_record(tabel):
    """Semua (key, value) di seluruh laci."""
    hasil = []
    for i in range(tabel.size):
        hasil.extend(tabel.isi_laci(i))
    return hasil


def cek_invarian(tabel):
    """Invarian: tidak ada key yang muncul lebih dari satu kali di tabel."""
    keys = [k for k, _ in semua_record(tabel)]
    return len(keys) == len(set(keys))


# --------------------------------------------------------------------------
# Proses presensi serial (P1-P4 saja; P5 dan status Hadir/Terlambat dihilangkan)
# --------------------------------------------------------------------------
SESI = {"MK001-S05": "Algoritma"}
MASTER = {"2410001234": "Budi Santoso", "0012345678": "Dewi Lestari"}


def cek(nim, sesi, presensi):
    """P1-P4. Mengembalikan pesan penolakan atau None bila lolos."""
    if not nim or not nim.isdigit():
        return "Format NIM Tidak Valid"
    if sesi not in SESI:
        return "ID Sesi Tidak Valid"
    if nim not in MASTER:
        return "NIM Tidak Terdaftar"
    if presensi.get(make_key(nim, sesi)) is not None:
        return "Anda Sudah Melakukan Absensi"
    return None


def kirim(nim, sesi, waktu, presensi):
    tolak = cek(nim, sesi, presensi)
    if tolak:
        return tolak
    presensi.put(make_key(nim, sesi), {"nim": nim, "waktu": waktu})
    return "Absensi Berhasil"


# --------------------------------------------------------------------------
def main():
    lulus = 0
    total = 0

    def periksa(nama, kondisi, ket=""):
        nonlocal lulus, total
        total += 1
        lulus += bool(kondisi)
        print(f"  [{'LULUS' if kondisi else 'GAGAL'}] {nama}" + (f" -> {ket}" if ket else ""))

    # K1: encoding tidak ambigu ---------------------------------------------
    print("K1. Encoding pasangan")
    a = ("12-3", "4")
    b = ("12", "3-4")
    periksa("pemisah sederhana ambigu pada input tak tervalidasi",
            naive_key(*a) == naive_key(*b), f"{naive_key(*a)!r} == {naive_key(*b)!r}")
    periksa("encoding berawalan panjang membedakan keduanya",
            make_key(*a) != make_key(*b), f"{make_key(*a)!r} != {make_key(*b)!r}")
    periksa("ID Sesi bertanda hubung (MK001-S05) tetap utuh",
            make_key("2410001234", "MK001-S05") == "10:2410001234|MK001-S05")

    # K2: leading zero ------------------------------------------------------
    print("K2. Leading zero NIM")
    nim_nol = "0012345678"
    periksa("konversi ke int menghilangkan leading zero",
            str(int(nim_nol)) != nim_nol, f"{nim_nol} -> {int(nim_nol)}")
    periksa("key tetap menyimpan NIM apa adanya",
            make_key(nim_nol, "MK001-S05") != make_key(str(int(nim_nol)), "MK001-S05"))
    try:
        make_key(int(nim_nol), "MK001-S05")
        periksa("NIM bertipe int ditolak", False)
    except TypeError:
        periksa("NIM bertipe int ditolak", True)

    # K3: collision antar-key berbeda ---------------------------------------
    print("K3. Collision antar-key berbeda (tabel 5 laci)")
    t = HashTable(3)
    nims = [f"24100{n:05d}" for n in range(12)]
    for nim in nims:
        t.put(make_key(nim, "MK001-S05"), nim)
    per_laci = {}
    for i in range(t.size):
        per_laci[i] = [k for k, _ in t.isi_laci(i)]
    ada_collision = any(len(v) > 1 for v in per_laci.values())
    periksa("ada laci berisi lebih dari satu key berbeda", ada_collision,
            "isi per laci: " + ", ".join(f"{i}:{len(v)}" for i, v in per_laci.items()))
    periksa("semua 12 key berbeda tetap tersimpan", len(semua_record(t)) == 12)
    periksa("setiap key mengembalikan nilainya sendiri",
            all(t.get(make_key(n, "MK001-S05")) == n for n in nims))
    periksa("key yang tidak ada tidak salah cocok",
            t.get(make_key("2410099999", "MK001-S05")) is None)
    periksa("invarian satu record per key terjaga", cek_invarian(t))

    # K4: put() memperbarui key yang sudah ada ------------------------------
    print("K4. Perilaku put() pada key yang sudah ada")
    t = HashTable(3)
    k = make_key("2410001234", "MK001-S05")
    t.put(k, {"waktu": "08:05:32"})
    t.put(k, {"waktu": "08:07:00"})
    periksa("put() kedua tidak menambah record", len(semua_record(t)) == 1)
    periksa("put() kedua menimpa nilai lama (bukan menolak)",
            t.get(k)["waktu"] == "08:07:00", f"waktu tersimpan = {t.get(k)['waktu']}")

    # K5: pencegahan duplikasi bergantung pada validasi sebelum put() --------
    print("K5. Pencegahan duplikasi (eksekusi serial)")
    p = HashTable(10)
    periksa("pengiriman pertama berhasil",
            kirim("2410001234", "MK001-S05", "08:05:32", p) == "Absensi Berhasil")
    periksa("pengiriman kedua ditolak oleh P4",
            kirim("2410001234", "MK001-S05", "08:07:00", p) == "Anda Sudah Melakukan Absensi")
    periksa("waktu pertama tetap tersimpan",
            p.get(make_key("2410001234", "MK001-S05"))["waktu"] == "08:05:32")
    periksa("NIM berawalan nol diproses utuh",
            kirim("0012345678", "MK001-S05", "08:06:00", p) == "Absensi Berhasil")
    periksa("jumlah record = 2 dan invarian terjaga",
            len(semua_record(p)) == 2 and cek_invarian(p))

    # K6: eksekusi tidak serial ----------------------------------------------
    print("K6. Simulasi interleaving dua permintaan (tanpa operasi atomik)")
    p = HashTable(10)
    key = make_key("2410001234", "MK001-S05")
    lolos_a = cek("2410001234", "MK001-S05", p) is None   # A memeriksa
    lolos_b = cek("2410001234", "MK001-S05", p) is None   # B memeriksa sebelum A menyimpan
    if lolos_a:
        p.put(key, {"waktu": "08:05:32.001"})
    if lolos_b:
        p.put(key, {"waktu": "08:05:32.002"})
    periksa("kedua permintaan lolos pemeriksaan P4", lolos_a and lolos_b,
            "keduanya menerima 'Absensi Berhasil'")
    periksa("tabel tetap satu record karena put() menimpa", len(semua_record(p)) == 1)
    periksa("record milik A hilang tertimpa B",
            p.get(key)["waktu"] == "08:05:32.002", f"waktu tersimpan = {p.get(key)['waktu']}")

    print(f"\nRingkasan: {lulus}/{total} pemeriksaan lulus")


if __name__ == "__main__":
    main()
