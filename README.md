# DompetKu

Aplikasi pencatat keuangan dan pengingat anggaran untuk mahasiswa.
Proyek Akhir Dasar-Dasar Pemrograman (DDP) - STT Terpadu Nurul Fikri.

- **Tautan aplikasi:** https://dompetku-ddp.streamlit.app
- **Repositori GitHub:** https://github.com/RusqiYudhaWastu/dompetku-ddp
- **Video demo:** [isi tautan video demo]

## Masalah
Mahasiswa sering kehabisan uang saku sebelum akhir bulan tanpa tahu ke mana uangnya pergi, karena
pemasukan dan pengeluaran tidak dicatat dan tidak ada batas belanja yang dipantau. DompetKu membantu
mencatat pemasukan/pengeluaran, melihat rekap per kategori, mendapat peringatan anggaran, dan tahu
batas belanja harian.

**Pengguna:** mahasiswa yang mengelola uang saku atau beasiswa bulanan secara pribadi.

## Fitur
Lima fitur utama:
1. **Catat Transaksi**: input pemasukan/pengeluaran dengan validasi nominal dan kategori, plus peringatan bila anggaran kategori hampir habis atau terlampaui
2. **Riwayat Transaksi**: filter jenis dan kategori, pencarian kata kunci, pengurutan (terbaru di atas), dan hapus transaksi
3. **Dashboard & Rekap**: saldo, total pemasukan/pengeluaran, rekap per kategori per bulan, dan grafik
4. **Target Anggaran**: batas belanja bulanan per kategori dengan status aman (< 80%) / hampir habis (80-100%) / terlampaui (> 100%)
5. **Saran Harian**: batas belanja aman per hari sampai pemasukan berikutnya, beserta status "Aman" atau "Boros"

Fitur pendukung:
- **Kelola Kategori**: tambah, ganti nama, dan hapus kategori (kategori "Lainnya" bersifat tetap)
- **Backup & Reset Data**: unduh/pulihkan data JSON, muat data contoh, dan kosongkan data (dengan konfirmasi)

## Cara pakai
1. Buka tautan aplikasi.
2. Menu **Catat Transaksi**: pilih jenis, isi kategori dan nominal, lalu simpan.
3. Menu **Riwayat Transaksi** dan **Dashboard & Rekap**: lihat daftar dan ringkasan.
4. Menu **Target Anggaran**: atur batas belanja per kategori dan pantau statusnya.
5. Menu **Saran Harian**: isi sisa hari untuk melihat batas belanja aman.

> Data disimpan di `st.session_state`, jadi hanya berlaku selama sesi browser dan tidak dibagikan
> ke pengunjung lain. Setiap sesi baru dimulai dengan data contoh (fiktif). Gunakan
> **Backup & Reset Data** di sidebar untuk mengunduh data dan memulihkannya nanti.

## Menjalankan di komputer sendiri
```
pip install -r requirements.txt
streamlit run app.py
```

Menjalankan uji otomatis logika (tanpa Streamlit):
```
python tests_otomatis.py
```

## Struktur
| File | Isi |
|---|---|
| `app.py` | Antarmuka Streamlit (hanya tampilan, navigasi, callback, dan pemanggilan fungsi) |
| `model.py` | Class `Transaksi`, `Pemasukan`, `Pengeluaran`, `Dompet` |
| `logika.py` | Fungsi validasi, anggaran, filter, rekursif, porsi, saran harian, format |
| `penyimpanan.py` | Kategori dasar, data awal dan data contoh, serta ekspor/impor JSON |
| `tampilan.py` | CSS, ikon SVG, dan potongan HTML (tanpa logika perhitungan) |
| `requirements.txt` | Daftar dependensi (`streamlit>=1.40,<1.50`) |
| `.streamlit/config.toml` | Tema aplikasi |
| `tests_otomatis.py` | 15 fungsi uji otomatis logika, OOP, dan JSON (`python tests_otomatis.py`) |
| `tests_manual.md` | 26 kasus uji manual untuk tampilan |

## Penerapan konsep DDP
| Konsep | Di mana |
|---|---|
| Variabel, tipe data, operator | `validasi_nominal()` (konversi teks ke angka), `Dompet.hitung_saldo()` |
| Percabangan | `cek_anggaran()`, `pesan_peringatan_anggaran()`, `hitung_batas_harian()`, `validasi_nominal()` |
| Perulangan | `Dompet.rekap_per_kategori()`, `filter_transaksi()`, `hitung_porsi()` |
| List | `Dompet.daftar_transaksi`, hasil `filter_transaksi()`, daftar porsi |
| Dictionary, tuple, set | dict anggaran dan rekap; tuple nilai balik `(valid, pesan, nominal)`; set di `kategori_unik()` dan `Dompet.daftar_bulan()` |
| Fungsi dan prosedur | seluruh `logika.py`, `inisialisasi_data()` |
| Modul | `app.py`, `model.py`, `logika.py`, `penyimpanan.py`, `tampilan.py` |
| OOP class dan objek | `Transaksi`, `Dompet` |
| Inheritance (nilai tambah) | `Pemasukan` dan `Pengeluaran` turunan `Transaksi`; induk mewajibkan override `nilai_bertanda()` |
| Rekursif (nilai tambah) | `urutkan_transaksi()` (merge sort), `jumlah_rekursif()` (dipakai di `hitung_porsi()`) |

## Pembagian tugas
**Kelompok 6 - DompetKu**

| Anggota | NIM | Peran |
|---|---|---|
| Arga Uzumaki Dwiyan | 0110226086 | Analis dan Perancang |
| Rusqi Yudha Wastu | 0110226008 | Pengembang Logika, serta Pengembang Antarmuka dan Deploy |
| Nur Faijatul Anisa | 0110226045 | Penguji dan Dokumentasi |

| File | Fungsi / class | Penanggung jawab |
|---|---|---|
| `app.py`, `tampilan.py` | seluruh antarmuka dan komponen visual | Rusqi Yudha Wastu |
| `model.py` | `Transaksi`, `Pemasukan`, `Pengeluaran` | Arga Uzumaki Dwiyan |
| `model.py` | `Dompet`, `KATEGORI_DEFAULT` | Rusqi Yudha Wastu |
| `logika.py` | `validasi_nominal()`, `validasi_input()`, `validasi_nama_kategori()` | Arga Uzumaki Dwiyan |
| `logika.py` | `cek_anggaran()`, `pesan_peringatan_anggaran()`, `hitung_porsi()`, `hanya_pengeluaran()`, `hitung_batas_harian()`, `hitung_rata_harian()`, `format_rupiah()`, `format_angka_input()` | Rusqi Yudha Wastu |
| `logika.py` | `filter_transaksi()`, `kategori_unik()`, `urutkan_transaksi()`, `_gabung()`, `jumlah_rekursif()` | Nur Faijatul Anisa |
| `penyimpanan.py` | kategori dasar, `inisialisasi_data()`, `buat_data_contoh()`, `ekspor_json()`, `impor_json()` | Rusqi Yudha Wastu |
| `tests_otomatis.py`, `tests_manual.md`, `README.md` | uji otomatis, uji manual, dokumentasi | Nur Faijatul Anisa |
| `requirements.txt`, `.streamlit/config.toml` | dependensi dan tema | Rusqi Yudha Wastu |

## Keterbatasan
- Data disimpan di `st.session_state` per sesi browser, sehingga kembali ke data contoh saat halaman di-refresh (bisa dicadangkan lewat Backup JSON).
- Belum ada akun pengguna atau database permanen.
- Nominal hanya bilangan bulat.
- Saran harian memakai rata-rata pengeluaran bulan berjalan, sehingga kurang akurat di awal bulan.

## Sumber referensi
- Streamlit Docs: https://docs.streamlit.io
- Material Symbols (ikon bawaan Streamlit) dan ikon SVG inline
- RPS Dasar-Dasar Pemrograman KMIE11002TI, STT Terpadu Nurul Fikri, 2026

## Penggunaan AI
Asisten AI digunakan untuk:
- **Claude (Anthropic):** membantu memahami konsep dan menyusun kerangka kode awal (`model.py`, `logika.py`, `app.py`); mengganti ikon emoji dengan ikon Material/SVG; merapikan struktur kode (memisahkan `tampilan.py` dan memindahkan logika dari `app.py` ke `logika.py`); memperbaiki validasi nominal dan validasi impor JSON; serta menyusun `tests_otomatis.py`, draf README, dan draf laporan.
- **Gemini Helium (Google):** mengaudit, merapikan struktur tabel dan potongan kode, serta memperbarui laporan akhir dan kasus uji manual.

Seluruh anggota telah membaca dan dapat menjelaskan setiap bagian kode.