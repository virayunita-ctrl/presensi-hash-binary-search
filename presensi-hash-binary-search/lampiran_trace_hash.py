"""
Lampiran A - Trace aktual Hash Table (basis 131, modulo ukuran tabel)
Makalah: Presensi Mahasiswa Berbasis Hash Table dan Binary Search

Menjalankan file ini mencetak:
  1. Nilai h setelah setiap digit NIM diproses (Table A.1)
  2. Isi tabel hash awal (Table 4)
  3. Jumlah pemeriksaan per pencarian (dasar Table 5)
  4. Pembanding Linear Search
  5. Efek urutan penyisipan terhadap isi antrean

Jalankan: python3 lampiran_trace_hash.py
"""

BASE = 131


def _next_prime(n):
    """Bilangan prima pertama yang tidak kurang dari n."""
    def is_prime(x):
        if x < 2:
            return False
        i = 2
        while i * i <= x:
            if x % i == 0:
                return False
            i += 1
        return True

    while not is_prime(n):
        n += 1
    return n


class _Node:
    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.next = None


class HashTable:
    """Hash Table dengan separate chaining; node baru disisipkan di depan antrean."""

    def __init__(self, expected_n, factor=1.5):
        self.size = _next_prime(max(3, int(expected_n * factor)))
        self.buckets = [None] * self.size

    def _hash(self, key):
        h = 0
        for ch in key:
            h = (h * BASE + ord(ch)) % self.size
        return h

    def put(self, key, value):
        idx = self._hash(key)
        node = self.buckets[idx]
        while node:
            if node.key == key:
                node.value = value
                return
            node = node.next
        new = _Node(key, value)
        new.next = self.buckets[idx]  # sisip di depan antrean
        self.buckets[idx] = new

    def get(self, key):
        node = self.buckets[self._hash(key)]
        while node:
            if node.key == key:
                return node.value
            node = node.next
        return None

    def get_trace(self, key):
        """Seperti get(), tetapi mengembalikan (laci, jumlah_pemeriksaan, nilai)."""
        idx = self._hash(key)
        node = self.buckets[idx]
        checks = 0
        while node:
            checks += 1
            if node.key == key:
                return idx, checks, node.value
            node = node.next
        return idx, checks, None

    def isi_laci(self, idx):
        """Isi satu laci dari depan ke belakang, sebagai daftar (key, value)."""
        out = []
        node = self.buckets[idx]
        while node:
            out.append((node.key, node.value))
            node = node.next
        return out


def hash_langkah(key, size):
    """Nilai h setelah tiap karakter diproses (untuk Table A.1)."""
    h = 0
    langkah = []
    for ch in key:
        h = (h * BASE + ord(ch)) % size
        langkah.append(h)
    return langkah


def linear_search_trace(daftar, key):
    """Linear Search; mengembalikan (jumlah_pemeriksaan, nilai)."""
    checks = 0
    for k, v in daftar:
        checks += 1
        if k == key:
            return checks, v
    return checks, None


def cetak_tabel(tabel):
    for i in range(tabel.size):
        isi = tabel.isi_laci(i)
        teks = " -> ".join(f"{v} ({k})" for k, v in isi) if isi else "(kosong)"
        print(f"  laci {i} : {teks}")


# Data master, urutan penyisipan: Budi, Siti, Andi
MAHASISWA = [
    ("2410001234", "Budi Santoso"),
    ("2410005678", "Siti Aminah"),
    ("2410009999", "Andi Wijaya"),
]
QUERY = ["2410001234", "2410005678", "2410009999", "2410000000"]


def main():
    tabel = HashTable(len(MAHASISWA))
    for nim, nama in MAHASISWA:
        tabel.put(nim, nama)

    print(f"Ukuran tabel = {tabel.size} (prima pertama >= 1,5 x {len(MAHASISWA)})")
    print(f"Fungsi hash  : h = (h * {BASE} + ord(c)) mod {tabel.size}, h awal = 0")

    print("\n[1] Table A.1 - nilai h setelah tiap digit")
    for nim in QUERY:
        langkah = hash_langkah(nim, tabel.size)
        print(f"  {nim} : {', '.join(map(str, langkah))}  -> laci {langkah[-1]}")

    print("\n[2] Table 4 - isi tabel hash awal (depan ke belakang)")
    cetak_tabel(tabel)

    print("\n[3] Pencarian pada Hash Table")
    for nim in QUERY:
        laci, cek, nama = tabel.get_trace(nim)
        hasil = nama if nama else "tidak ditemukan"
        print(f"  {nim} -> laci {laci}, {cek} pemeriksaan, {hasil}")

    print("\n[4] Pembanding Linear Search (urutan data: Budi, Siti, Andi)")
    for nim in QUERY:
        cek, nama = linear_search_trace(MAHASISWA, nim)
        hasil = nama if nama else "tidak ditemukan"
        print(f"  {nim} -> {cek} pemeriksaan, {hasil}")

    print("\n[5] Efek urutan penyisipan (Andi, Siti, Budi)")
    tabel2 = HashTable(len(MAHASISWA))
    for nim, nama in reversed(MAHASISWA):
        tabel2.put(nim, nama)
    cetak_tabel(tabel2)
    for nim in ("2410005678", "2410009999"):
        laci, cek, _ = tabel2.get_trace(nim)
        print(f"  {nim} -> laci {laci}, {cek} pemeriksaan")


if __name__ == "__main__":
    main()
