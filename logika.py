"""logika.py - Fungsi-fungsi logika DompetKu (tanpa streamlit).

Berisi validasi, status anggaran, filter, pengurutan rekursif,
penjumlahan rekursif, dan perhitungan batas belanja harian.
"""
import math


NOMINAL_MAKS = 1_000_000_000_000  # batas wajar: 1 triliun rupiah


def format_angka_input(teks):
    """Membersihkan teks jadi digit saja lalu memberi titik ribuan.

    'abc25000' -> '25.000' ; '1500000' -> '1.500.000' ; 'abc' -> ''
    Dipakai agar kolom nominal hanya berisi angka dan rapi saat diketik.
    """
    digit = ""
    for karakter in str(teks):
        if karakter in "0123456789":
            digit += karakter
    digit = digit.lstrip("0")
    if digit == "":
        return ""
    return f"{int(digit):,}".replace(",", ".")


def validasi_nominal(nominal_teks):
    """Validasi nominal uang. Harus bilangan bulat (int) positif.

    Mengembalikan tuple (valid, pesan, nominal) dengan nominal bertipe int.
    Titik ribuan boleh ada ('25.000'); huruf, koma, dan minus ditolak.
    """
    teks = str(nominal_teks).strip().lower()
    if teks.startswith("rp"):
        teks = teks[2:]
    teks = teks.replace(" ", "")  # buang spasi

    # Titik hanya boleh sebagai pemisah ribuan: 1-3 digit di depan, lalu kelompok 3 digit
    if "." in teks:
        bagian = teks.split(".")
        pola_ok = 1 <= len(bagian[0]) <= 3
        for b in bagian[1:]:
            if len(b) != 3:
                pola_ok = False
        if not pola_ok:
            return False, "Titik hanya boleh sebagai pemisah ribuan (contoh: 25.000).", 0
        teks = teks.replace(".", "")
    if teks == "":
        return False, "Nominal tidak boleh kosong.", 0
    if not (teks.isascii() and teks.isdigit()):
        return False, "Nominal hanya boleh berisi angka (tanpa huruf, koma, atau minus).", 0

    nominal = int(teks)  # konversi tipe: str -> int
    if nominal <= 0:
        return False, "Nominal harus lebih dari 0.", 0
    if nominal > NOMINAL_MAKS:
        return False, "Nominal terlalu besar.", 0
    return True, "OK", nominal


def validasi_input(nominal_teks, kategori):
    """Validasi form transaksi: kategori harus terisi, nominal lewat validasi_nominal()."""
    if kategori is None or str(kategori).strip() == "":
        return False, "Kategori tidak boleh kosong.", 0
    return validasi_nominal(nominal_teks)


def validasi_nama_kategori(nama, daftar_ada):
    """Validasi nama kategori baru. Mengembalikan tuple (valid, pesan, nama_bersih)."""
    bersih = " ".join(str(nama).split())  # rapikan spasi berlebih
    if bersih == "":
        return False, "Nama kategori tidak boleh kosong.", ""
    if len(bersih) > 20:
        return False, "Nama kategori maksimal 20 karakter.", ""
    for k in daftar_ada:
        if k.lower() == bersih.lower():
            return False, f"Kategori '{k}' sudah ada.", ""
    return True, "OK", bersih


def cek_anggaran(terpakai, batas):
    """Status anggaran sebuah kategori.

    Mengembalikan tuple (status, persen):
        < 80%        -> 'aman'
        80% - 100%   -> 'hampir habis'
        > 100%       -> 'terlampaui'
    """
    if batas <= 0:
        return "belum diatur", 0.0
    persen = terpakai / batas * 100
    if persen > 100:
        status = "terlampaui"
    elif persen >= 80:
        status = "hampir habis"
    else:
        status = "aman"
    return status, persen


def pesan_peringatan_anggaran(kategori, terpakai, batas):
    """Teks peringatan bila anggaran kategori sudah tidak 'aman'; None bila masih aman."""
    status, persen = cek_anggaran(terpakai, batas)
    if status in ("aman", "belum diatur"):
        return None
    return f"Perhatian: Anggaran {kategori} bulan ini {status} ({persen:.0f}%)."


def hitung_porsi(rekap):
    """Dari dict {kategori: total} buat list tuple (kategori, total, persen), terbesar dulu."""
    total = jumlah_rekursif(list(rekap.values()))
    hasil = []
    for nama, jumlah in rekap.items():
        persen = jumlah / total * 100 if total > 0 else 0.0
        hasil.append((nama, jumlah, persen))
    hasil.sort(key=lambda baris: baris[1], reverse=True)
    return hasil


def hanya_pengeluaran(daftar):
    """Menyaring list transaksi: hanya yang berjenis 'Pengeluaran'."""
    hasil = []
    for t in daftar:
        if t.jenis == "Pengeluaran":
            hasil.append(t)
    return hasil


def filter_transaksi(daftar, kategori="Semua", jenis="Semua", kata_kunci="", bulan=None):
    """Menyaring list transaksi berdasarkan kategori, jenis, kata kunci, dan bulan."""
    kata = kata_kunci.strip().lower()
    hasil = []
    for t in daftar:
        if kategori != "Semua" and t.kategori != kategori:
            continue
        if jenis != "Semua" and t.jenis != jenis:
            continue
        if bulan is not None and t.tanggal.strftime("%Y-%m") != bulan:
            continue
        if kata != "" and kata not in t.keterangan.lower() and kata not in t.kategori.lower():
            continue
        hasil.append(t)
    return hasil


def kategori_unik(daftar):
    """Daftar kategori unik (memakai set) dari list transaksi, urut abjad."""
    unik = set()
    for t in daftar:
        unik.add(t.kategori)
    return sorted(unik)


def _gabung(kiri, kanan):
    """Menggabungkan dua list yang sudah terurut (tanggal terbaru dulu)."""
    hasil = []
    i = 0
    j = 0
    while i < len(kiri) and j < len(kanan):
        if kiri[i].tanggal >= kanan[j].tanggal:
            hasil.append(kiri[i])
            i += 1
        else:
            hasil.append(kanan[j])
            j += 1
    hasil.extend(kiri[i:])
    hasil.extend(kanan[j:])
    return hasil


def urutkan_transaksi(daftar):
    """REKURSIF: merge sort transaksi, tanggal terbaru di atas.

    Basis : list berisi 0 atau 1 elemen sudah terurut.
    Rekursi: bagi dua, urutkan tiap bagian, lalu gabungkan.
    """
    if len(daftar) <= 1:
        return list(daftar)
    tengah = len(daftar) // 2
    kiri = urutkan_transaksi(daftar[:tengah])
    kanan = urutkan_transaksi(daftar[tengah:])
    return _gabung(kiri, kanan)


def jumlah_rekursif(angka):
    """REKURSIF: menjumlahkan semua angka dalam list.

    Basis : list kosong -> 0.
    Rekursi: elemen pertama + jumlah sisa list.
    (Dipakai untuk list pendek, mis. total per kategori.)
    """
    if len(angka) == 0:
        return 0
    return angka[0] + jumlah_rekursif(angka[1:])


def hitung_rata_harian(daftar_pengeluaran):
    """Rata-rata pengeluaran per hari, dihitung dari tanggal pertama sampai terakhir."""
    if len(daftar_pengeluaran) == 0:
        return 0
    total = 0
    awal = daftar_pengeluaran[0].tanggal
    akhir = daftar_pengeluaran[0].tanggal
    for t in daftar_pengeluaran:
        total += t.nominal
        if t.tanggal < awal:
            awal = t.tanggal
        if t.tanggal > akhir:
            akhir = t.tanggal
    jumlah_hari = (akhir - awal).days + 1
    return total / jumlah_hari


def hitung_batas_harian(saldo, hari_tersisa, rata_harian=0):
    """Batas belanja aman per hari.

    Mengembalikan tuple (batas, status).
    """
    if hari_tersisa <= 0:
        return 0, "Jumlah hari harus lebih dari 0."
    if saldo <= 0:
        return 0, "Saldo habis. Tahan pengeluaran dulu."
    batas = math.floor(saldo / hari_tersisa)
    if rata_harian > batas:
        return batas, "Boros: rata-rata pengeluaranmu melebihi batas aman, saldo bisa tidak cukup."
    return batas, "Aman: pengeluaranmu masih sesuai batas, saldo diperkirakan cukup."


def format_rupiah(angka):
    """25000 -> 'Rp25.000' ; -5000 -> '-Rp5.000'."""
    tanda = "-" if angka < 0 else ""
    return f"{tanda}Rp{abs(angka):,.0f}".replace(",", ".")


if __name__ == "__main__":  # uji cepat di konsol: python logika.py
    print(validasi_nominal("25.000"))        # (True, 'OK', 25000)
    print(validasi_input("25.000", "Makan"))   # (True, 'OK', 25000)
    print(validasi_input("abc", "Makan"))      # (False, ..., 0)
    print(format_angka_input("1500000"))       # 1.500.000
    print(validasi_nama_kategori("  Kos  ", ["Makan"]))  # (True, 'OK', 'Kos')
    print(cek_anggaran(540000, 600000))        # ('hampir habis', 90.0)
    print(jumlah_rekursif([1, 2, 3, 4]))       # 10
    print(hitung_batas_harian(500000, 10, 60000))
    print(format_rupiah(1500000))              # Rp1.500.000