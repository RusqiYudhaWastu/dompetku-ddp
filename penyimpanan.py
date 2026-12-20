"""penyimpanan.py - Data awal, data contoh, serta ekspor/impor JSON untuk DompetKu.

Data aktif disimpan di st.session_state (per pengunjung, bukan file bersama).
Pengguna dapat mengunduh backup JSON dan memulihkannya lewat sidebar.
File ini TIDAK meng-import streamlit.
"""
import json
from datetime import date, timedelta

from model import Dompet, Pemasukan, Pengeluaran

# Kategori dasar yang langsung tersedia saat aplikasi pertama kali dibuka
KATEGORI_PENGELUARAN = ["Makan", "Transport", "Kuliah", "Hiburan", "Lainnya"]
KATEGORI_PEMASUKAN = ["Uang Saku", "Freelance", "Beasiswa", "Lainnya"]


def inisialisasi_data():
    """Membuat objek Dompet baru yang bersih (hanya berisi kategori dasar)."""
    return Dompet(KATEGORI_PENGELUARAN, KATEGORI_PEMASUKAN)


def buat_data_contoh(hari_ini=None):
    """Dompet berisi data contoh (fiktif) agar pengunjung langsung melihat fitur aplikasi.

    Tanggal dihitung dari hari ini sehingga selalu jatuh di bulan berjalan
    (kecuali satu catatan bulan lalu untuk mencoba filter periode).
    """
    hari_ini = hari_ini or date.today()
    awal_bulan = hari_ini.replace(day=1)

    def hari_lalu(n):
        """Tanggal n hari sebelum hari ini, tidak lebih awal dari awal bulan."""
        return max(awal_bulan, hari_ini - timedelta(days=n))

    bulan_lalu = awal_bulan - timedelta(days=3)

    dompet = inisialisasi_data()
    contoh = [
        Pemasukan(1500000, "Uang Saku", "Uang saku bulanan (contoh)", awal_bulan),
        Pemasukan(500000, "Beasiswa", "Beasiswa bulan lalu (contoh)", bulan_lalu),
        Pengeluaran(30000, "Makan", "Makan bulan lalu (contoh)", bulan_lalu),
        Pengeluaran(25000, "Makan", "Makan siang kantin", hari_lalu(4)),
        Pengeluaran(18000, "Makan", "Sarapan", hari_lalu(2)),
        Pengeluaran(32000, "Makan", "Makan malam", hari_lalu(0)),
        Pengeluaran(20000, "Transport", "Ojek online", hari_lalu(3)),
        Pengeluaran(85000, "Kuliah", "Fotokopi modul", hari_lalu(1)),
        Pengeluaran(50000, "Hiburan", "Nonton film", hari_lalu(5)),
    ]
    for transaksi in contoh:
        dompet.tambah(transaksi)
    dompet.atur_anggaran("Makan", 90000)      # 75.000 terpakai -> hampir habis
    dompet.atur_anggaran("Transport", 150000)  # aman
    dompet.atur_anggaran("Kuliah", 80000)      # 85.000 terpakai -> terlampaui
    return dompet


def ekspor_json(dompet):
    """Mengubah objek Dompet menjadi teks JSON terformat."""
    return json.dumps(dompet.ke_dict(), indent=2, ensure_ascii=False)


def impor_json(teks_json):
    """Membaca teks JSON dan mengembalikan objek Dompet.

    Mengangkat ValueError dengan pesan jelas bila isi file tidak valid.
    """
    try:
        data = json.loads(teks_json)
        return Dompet.dari_dict(data, KATEGORI_PENGELUARAN, KATEGORI_PEMASUKAN)
    except (TypeError, KeyError, AttributeError, ValueError) as galat:
        raise ValueError("Format file backup tidak valid.") from galat
