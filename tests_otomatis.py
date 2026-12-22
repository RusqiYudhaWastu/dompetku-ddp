"""tests_otomatis.py - Uji otomatis logika DompetKu (tanpa streamlit).

Jalankan dari folder proyek:  python tests_otomatis.py
Setiap fungsi test_* berisi kasus input benar dan input salah.
"""
from datetime import date

from logika import (
    cek_anggaran,
    filter_transaksi,
    format_angka_input,
    format_rupiah,
    hitung_batas_harian,
    hitung_porsi,
    hitung_rata_harian,
    jumlah_rekursif,
    pesan_peringatan_anggaran,
    urutkan_transaksi,
    validasi_input,
    validasi_nama_kategori,
    validasi_nominal,
)
from model import Dompet, Pemasukan, Pengeluaran, Transaksi
from penyimpanan import buat_data_contoh, ekspor_json, impor_json


def test_validasi_nominal_benar():
    assert validasi_nominal("25000") == (True, "OK", 25000)
    assert validasi_nominal("25.000") == (True, "OK", 25000)
    assert validasi_nominal("Rp 1.500.000") == (True, "OK", 1500000)


def test_validasi_nominal_salah():
    for teks in ["", "   ", "abc", "-5000", "0", "nan", "inf", "1e5", "12,5", "10.5a",
                  "25.5", "1.2.3", "25..000", "1000.000"]:
        valid, pesan, nominal = validasi_nominal(teks)
        assert valid is False and nominal == 0 and pesan != "OK", teks
    assert validasi_nominal("0")[1] == "Nominal harus lebih dari 0."
    assert validasi_nominal("")[1] == "Nominal tidak boleh kosong."
    assert validasi_nominal("9" * 20)[1] == "Nominal terlalu besar."


def test_validasi_input_kategori():
    assert validasi_input("5000", "")[0] is False
    assert validasi_input("5000", None)[0] is False
    assert validasi_input("5000", "Makan") == (True, "OK", 5000)


def test_validasi_nama_kategori():
    assert validasi_nama_kategori("  Kos  ", ["Makan"]) == (True, "OK", "Kos")
    assert validasi_nama_kategori("", ["Makan"])[0] is False
    assert validasi_nama_kategori("makan", ["Makan"])[0] is False      # kembar (huruf kecil)
    assert validasi_nama_kategori("x" * 21, [])[0] is False            # terlalu panjang


def test_format_angka_input_dan_rupiah():
    assert format_angka_input("abc25000") == "25.000"
    assert format_angka_input("abc") == ""
    assert format_rupiah(1500000) == "Rp1.500.000"
    assert format_rupiah(-5000) == "-Rp5.000"


def test_cek_anggaran_batas_status():
    assert cek_anggaran(79, 100)[0] == "aman"
    assert cek_anggaran(80, 100)[0] == "hampir habis"
    assert cek_anggaran(100, 100)[0] == "hampir habis"
    assert cek_anggaran(101, 100)[0] == "terlampaui"
    assert cek_anggaran(10, 0)[0] == "belum diatur"
    assert cek_anggaran(540000, 600000) == ("hampir habis", 90.0)


def test_pesan_peringatan_anggaran():
    assert pesan_peringatan_anggaran("Makan", 10, 100) is None
    assert "hampir habis" in pesan_peringatan_anggaran("Makan", 90, 100)
    assert "terlampaui" in pesan_peringatan_anggaran("Kuliah", 120, 100)


def test_rekursif():
    assert jumlah_rekursif([]) == 0
    assert jumlah_rekursif([1, 2, 3, 4]) == 10
    tgl = [date(2026, 12, d) for d in (3, 1, 5, 2, 4)]
    daftar = [Pengeluaran(1000, "Makan", "", t) for t in tgl]
    urut = [t.tanggal.day for t in urutkan_transaksi(daftar)]
    assert urut == [5, 4, 3, 2, 1]          # terbaru di atas
    assert urutkan_transaksi([]) == []


def test_hitung_porsi():
    porsi = hitung_porsi({"Makan": 75000, "Kuliah": 25000})
    assert porsi[0][0] == "Makan" and porsi[0][2] == 75.0
    assert round(sum(p[2] for p in porsi), 6) == 100.0
    assert hitung_porsi({}) == []


def test_batas_harian():
    assert hitung_batas_harian(1000000, 10)[0] == 100000
    assert hitung_batas_harian(-1, 10) == (0, "Saldo habis. Tahan pengeluaran dulu.")
    assert hitung_batas_harian(1000, 0)[0] == 0
    assert hitung_batas_harian(1000000, 10, 200000)[1].startswith("Boros")
    assert hitung_rata_harian([]) == 0


def test_inheritance():
    assert Pemasukan(100, "Uang Saku").nilai_bertanda() == 100
    assert Pengeluaran(100, "Makan").nilai_bertanda() == -100
    try:
        Transaksi(100, "Makan").nilai_bertanda()
        assert False, "induk seharusnya wajib di-override"
    except NotImplementedError:
        pass


def test_dompet_saldo_rekap_filter():
    d = Dompet(["Makan"], ["Uang Saku"])
    d.tambah(Pemasukan(100000, "Uang Saku", "saku", date(2026, 12, 1)))
    d.tambah(Pengeluaran(30000, "Makan", "kantin", date(2026, 12, 2)))
    d.tambah(Pengeluaran(20000, "Makan", "sarapan", date(2026, 11, 30)))
    assert d.hitung_saldo() == 50000
    assert d.hitung_saldo("2026-12") == 70000
    assert d.rekap_per_kategori() == {"Makan": 50000}
    assert d.daftar_bulan() == ["2026-12", "2026-11"]
    assert len(filter_transaksi(d.daftar_transaksi, jenis="Pemasukan")) == 1
    assert len(filter_transaksi(d.daftar_transaksi, kata_kunci="KANTIN")) == 1
    assert filter_transaksi(d.daftar_transaksi, kata_kunci="zzz") == []
    try:
        d.atur_anggaran("Makan", 0)
        assert False
    except ValueError:
        pass


def test_kelola_kategori():
    d = Dompet(["Makan"], ["Uang Saku"])
    d.tambah_kategori("Pengeluaran", "Kos")
    d.tambah(Pengeluaran(1000, "Kos", "", date(2026, 12, 1)))
    d.atur_anggaran("Kos", 5000)
    assert d.ganti_nama_kategori("Pengeluaran", "Kos", "Kost") == 1
    assert d.anggaran == {"Kost": 5000}
    assert d.hapus_kategori("Pengeluaran", "Kost") == 1       # transaksi pindah ke Lainnya
    assert d.daftar_transaksi[0].kategori == "Lainnya" and d.anggaran == {}
    for aksi in (lambda: d.hapus_kategori("Pengeluaran", "Lainnya"),
                 lambda: d.tambah_kategori("Pengeluaran", "makan")):
        try:
            aksi()
            assert False
        except ValueError:
            pass


def test_data_contoh_dan_json():
    d = buat_data_contoh(date(2026, 12, 20))
    bulan = "2026-12"
    rekap = d.rekap_per_kategori(bulan)
    assert cek_anggaran(rekap["Makan"], d.anggaran["Makan"])[0] == "hampir habis"
    assert cek_anggaran(rekap["Transport"], d.anggaran["Transport"])[0] == "aman"
    assert cek_anggaran(rekap["Kuliah"], d.anggaran["Kuliah"])[0] == "terlampaui"
    # data contoh juga benar saat hari ini tanggal 1 (semua tanggal tetap valid)
    assert buat_data_contoh(date(2026, 12, 1)).hitung_saldo() > 0
    # ekspor lalu impor harus menghasilkan data yang sama
    d2 = impor_json(ekspor_json(d))
    assert d2.hitung_saldo() == d.hitung_saldo() and d2.anggaran == d.anggaran
    assert len(d2.daftar_transaksi) == len(d.daftar_transaksi)


def test_impor_json_tidak_valid():
    kasus = [
        "bukan json",
        "[]",
        '{"transaksi": [{"Nominal": null}]}',
        '{"transaksi": [{"Tanggal": "kemarin"}]}',
        '{"transaksi": [{"Jenis": "Pemasukan", "Nominal": -5, "Tanggal": "2026-12-01"}]}',
        '{"transaksi": [{"Jenis": "Lain", "Nominal": 100, "Tanggal": "2026-12-01"}]}',
        '{"kategori": {"Pengeluaran": "abc"}}',
    ]
    for teks in kasus:
        try:
            impor_json(teks)
            assert False, teks
        except ValueError:
            pass


if __name__ == "__main__":
    lolos = 0
    for nama, fungsi in sorted(globals().items()):
        if nama.startswith("test_") and callable(fungsi):
            fungsi()
            lolos += 1
            print(f"OK  {nama}")
    print(f"\n{lolos} kelompok uji lolos.")
