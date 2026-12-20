"""model.py - Class (OOP) untuk DompetKu.

Berisi entitas utama aplikasi:
    Transaksi (induk) -> Pemasukan, Pengeluaran (inheritance)
    Dompet (menyimpan daftar transaksi dan anggaran)

File ini TIDAK boleh meng-import streamlit supaya bisa diuji di konsol.
"""
from datetime import date

# Kategori bawaan yang tidak boleh dihapus/diubah (tempat transaksi "pindah" saat kategori dihapus)
KATEGORI_DEFAULT = "Lainnya"


class Transaksi:
    """Class induk: satu catatan uang (nominal, kategori, keterangan, tanggal)."""

    jenis = "Transaksi"

    def __init__(self, nominal, kategori, keterangan="", tanggal=None):
        self.nominal = nominal
        self.kategori = kategori
        self.keterangan = keterangan
        self.tanggal = tanggal if tanggal is not None else date.today()

    def nilai_bertanda(self):
        """Nilai transaksi untuk menghitung saldo (+ untuk uang masuk, - untuk uang keluar).

        Induk tidak tahu arahnya, jadi tiap class turunan WAJIB menimpa (override) method ini.
        """
        raise NotImplementedError("Class turunan harus mengisi nilai_bertanda().")

    def ke_baris(self):
        """Ubah objek menjadi dictionary untuk ditampilkan di tabel."""
        return {
            "Tanggal": self.tanggal.isoformat(),
            "Jenis": self.jenis,
            "Kategori": self.kategori,
            "Keterangan": self.keterangan,
            "Nominal": self.nominal,
        }


class Pemasukan(Transaksi):
    """Turunan Transaksi: uang masuk (nilai bertanda positif)."""

    jenis = "Pemasukan"

    def nilai_bertanda(self):  # override method induk
        return self.nominal


class Pengeluaran(Transaksi):
    """Turunan Transaksi: uang keluar (nilai bertanda negatif)."""

    jenis = "Pengeluaran"

    def nilai_bertanda(self):  # override method induk
        return -self.nominal


class Dompet:
    """Menyimpan seluruh transaksi (list) dan batas anggaran per kategori (dict)."""

    def __init__(self, kategori_pengeluaran=None, kategori_pemasukan=None):
        self.daftar_transaksi = []  # list objek Transaksi
        self.anggaran = {}          # dict {kategori: batas}
        self.kategori = {
            "Pengeluaran": self._siapkan_kategori(kategori_pengeluaran),
            "Pemasukan": self._siapkan_kategori(kategori_pemasukan),
        }

    @staticmethod
    def _siapkan_kategori(daftar):
        """Salin list kategori dan pastikan kategori bawaan 'Lainnya' ada."""
        hasil = list(daftar) if daftar else []
        if KATEGORI_DEFAULT not in hasil:
            hasil.append(KATEGORI_DEFAULT)
        return hasil

    # ---------- pengelolaan data ----------
    def tambah(self, transaksi):
        """Menambah satu objek Transaksi ke daftar."""
        self.daftar_transaksi.append(transaksi)

    def hapus_terakhir(self):
        """Menghapus transaksi terakhir. Mengembalikan True jika ada yang dihapus."""
        if self.daftar_transaksi:
            self.daftar_transaksi.pop()
            return True
        return False

    def hapus_transaksi(self, transaksi):
        """Menghapus objek transaksi tertentu dari daftar."""
        if transaksi in self.daftar_transaksi:
            self.daftar_transaksi.remove(transaksi)
            return True
        return False

    def atur_anggaran(self, kategori, batas):
        """Menetapkan atau memperbarui batas anggaran sebuah kategori. Batas harus > 0."""
        if batas <= 0:
            raise ValueError("Batas anggaran harus lebih dari 0.")
        self.anggaran[kategori] = batas

    def hapus_anggaran(self, kategori):
        """Menghapus batas anggaran sebuah kategori. Mengembalikan True jika berhasil."""
        if kategori in self.anggaran:
            del self.anggaran[kategori]
            return True
        return False

    # ---------- pengelolaan kategori ----------
    def daftar_kategori(self, jenis):
        """Salinan list kategori untuk jenis 'Pengeluaran' atau 'Pemasukan'."""
        return list(self.kategori[jenis])

    def hitung_pemakaian_kategori(self, jenis, nama):
        """Berapa transaksi yang memakai kategori ini."""
        jumlah = 0
        for t in self.daftar_transaksi:
            if t.jenis == jenis and t.kategori == nama:
                jumlah += 1
        return jumlah

    def tambah_kategori(self, jenis, nama):
        """Menambah kategori baru. Nama tidak boleh kembar (huruf besar/kecil diabaikan)."""
        for k in self.kategori[jenis]:
            if k.lower() == nama.lower():
                raise ValueError(f"Kategori '{k}' sudah ada.")
        self.kategori[jenis].append(nama)

    def ganti_nama_kategori(self, jenis, lama, baru):
        """Mengganti nama kategori; transaksi dan anggaran ikut diperbarui."""
        if lama == KATEGORI_DEFAULT:
            raise ValueError(f"Kategori '{KATEGORI_DEFAULT}' tidak bisa diubah.")
        if lama not in self.kategori[jenis]:
            raise ValueError("Kategori tidak ditemukan.")
        for k in self.kategori[jenis]:
            if k != lama and k.lower() == baru.lower():
                raise ValueError(f"Kategori '{k}' sudah ada.")
        indeks = self.kategori[jenis].index(lama)
        self.kategori[jenis][indeks] = baru
        diubah = 0
        for t in self.daftar_transaksi:
            if t.jenis == jenis and t.kategori == lama:
                t.kategori = baru
                diubah += 1
        if jenis == "Pengeluaran" and lama in self.anggaran:
            self.anggaran[baru] = self.anggaran.pop(lama)
        return diubah

    def hapus_kategori(self, jenis, nama):
        """Menghapus kategori. Transaksinya dipindah ke 'Lainnya', anggarannya dihapus."""
        if nama == KATEGORI_DEFAULT:
            raise ValueError(f"Kategori '{KATEGORI_DEFAULT}' tidak bisa dihapus.")
        if nama not in self.kategori[jenis]:
            raise ValueError("Kategori tidak ditemukan.")
        self.kategori[jenis].remove(nama)
        if KATEGORI_DEFAULT not in self.kategori[jenis]:
            self.kategori[jenis].append(KATEGORI_DEFAULT)
        dipindah = 0
        for t in self.daftar_transaksi:
            if t.jenis == jenis and t.kategori == nama:
                t.kategori = KATEGORI_DEFAULT
                dipindah += 1
        if jenis == "Pengeluaran":
            self.anggaran.pop(nama, None)
        return dipindah

    # ---------- pengambilan data ----------
    def ambil(self, bulan=None):
        """Transaksi pada bulan tertentu ('YYYY-MM'). bulan=None berarti semua."""
        if bulan is None:
            return list(self.daftar_transaksi)
        hasil = []
        for t in self.daftar_transaksi:
            if t.tanggal.strftime("%Y-%m") == bulan:
                hasil.append(t)
        return hasil

    def daftar_bulan(self):
        """Daftar bulan unik ('YYYY-MM') yang punya transaksi, terbaru dulu."""
        unik = set()
        for t in self.daftar_transaksi:
            unik.add(t.tanggal.strftime("%Y-%m"))
        return sorted(unik, reverse=True)

    # ---------- perhitungan ----------
    def total_pemasukan(self, bulan=None):
        total = 0
        for t in self.ambil(bulan):
            if isinstance(t, Pemasukan):
                total += t.nominal
        return total

    def total_pengeluaran(self, bulan=None):
        total = 0
        for t in self.ambil(bulan):
            if isinstance(t, Pengeluaran):
                total += t.nominal
        return total

    def hitung_saldo(self, bulan=None):
        """Saldo = jumlah semua nilai bertanda (pemasukan - pengeluaran)."""
        saldo = 0
        for t in self.ambil(bulan):
            saldo += t.nilai_bertanda()
        return saldo

    def rekap_per_kategori(self, bulan=None):
        """Total pengeluaran per kategori -> dict {kategori: total}."""
        rekap = {}
        for t in self.ambil(bulan):
            if isinstance(t, Pengeluaran):
                rekap[t.kategori] = rekap.get(t.kategori, 0) + t.nominal
        return rekap

    # ---------- serialisasi (untuk simpan & muat JSON) ----------
    def ke_dict(self):
        """Mengubah seluruh isi Dompet menjadi dictionary siap simpan ke JSON."""
        return {
            "kategori": self.kategori,
            "anggaran": self.anggaran,
            "transaksi": [t.ke_baris() for t in self.daftar_transaksi],
        }

    @classmethod
    def dari_dict(cls, data, kat_pengeluaran_default=None, kat_pemasukan_default=None):
        """Membangun kembali objek Dompet dari dictionary hasil baca JSON."""
        kat = data.get("kategori", {})
        for nama_jenis in ("Pengeluaran", "Pemasukan"):
            if nama_jenis in kat and not isinstance(kat[nama_jenis], list):
                raise ValueError("Daftar kategori harus berupa list.")
        dompet = cls(
            kat.get("Pengeluaran", kat_pengeluaran_default),
            kat.get("Pemasukan", kat_pemasukan_default),
        )
        for k, batas in data.get("anggaran", {}).items():
            if isinstance(batas, (int, float)) and batas > 0:
                dompet.anggaran[k] = int(batas)

        for item in data.get("transaksi", []):
            jenis = item.get("Jenis")
            if jenis not in ("Pemasukan", "Pengeluaran"):
                raise ValueError("Jenis transaksi tidak dikenal.")
            nominal = int(item.get("Nominal", 0))
            if nominal <= 0:
                raise ValueError("Nominal harus lebih dari 0.")
            kategori = item.get("Kategori", KATEGORI_DEFAULT)
            keterangan = item.get("Keterangan", "")
            tgl_str = item.get("Tanggal")
            tanggal = date.fromisoformat(tgl_str) if tgl_str else date.today()
            kelas = Pemasukan if jenis == "Pemasukan" else Pengeluaran
            dompet.tambah(kelas(nominal, kategori, keterangan, tanggal))
        return dompet
