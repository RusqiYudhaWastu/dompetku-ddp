# DompetKu

Aplikasi pencatat keuangan dan pengingat anggaran untuk mahasiswa.
Proyek Akhir Dasar-Dasar Pemrograman (DDP) - STT Terpadu Nurul Fikri.

- **Tautan aplikasi:** https://dompetku-ddp.streamlit.app
- **Repositori GitHub:** https://github.com/RusqiYudhaWastu/dompetku-ddp
- **Video demo:** [isi tautan video demo]

## Masalah
Mahasiswa sering kehabisan uang saku tanpa tahu ke mana perginya. DompetKu membantu mencatat
pemasukan/pengeluaran, melihat rekap per kategori, mendapat peringatan anggaran, dan tahu batas
belanja harian.

## Fitur
1. **Catat Transaksi**: input pemasukan/pengeluaran dengan validasi nominal dan kategori
2. **Riwayat Transaksi**: filter, pencarian, pengurutan (terbaru di atas), dan hapus transaksi
3. **Dashboard & Rekap**: saldo, total pemasukan/pengeluaran, rekap per kategori per bulan, dan grafik
4. **Target Anggaran**: batas belanja bulanan per kategori dengan status aman / hampir habis / terlampaui
5. **Saran Harian**: batas belanja aman per hari sampai pemasukan berikutnya
6. **Kelola Kategori**: tambah, ganti nama, dan hapus kategori
7. **Backup & Reset Data**: unduh/pulihkan data JSON, muat data contoh, dan kosongkan data (dengan konfirmasi)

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
| `app.py` | Antarmuka Streamlit (hanya tampilan dan pemanggilan fungsi) |
| `model.py` | Class `Transaksi`, `Pemasukan`, `Pengeluaran`, `Dompet` |
| `logika.py` | Fungsi validasi, anggaran, filter, rekursif, porsi, format |
| `penyimpanan.py` | Data awal dan data contoh, serta ekspor/impor JSON |
| `tampilan.py` | CSS, ikon SVG, dan potongan HTML (tanpa logika perhitungan) |
| `requirements.txt` | Daftar dependensi |
| `.streamlit/config.toml` | Tema aplikasi |
| `tests_otomatis.py` | Uji otomatis logika (`python tests_otomatis.py`) |
| `tests_manual.md` | Kasus uji manual untuk tampilan |

## Penerapan konsep DDP
| Konsep | Di mana |
|---|---|
| Variabel, tipe data, operator | `validasi_nominal()` (konversi teks ke angka), `hitung_saldo()` |
| Percabangan | `validasi_nominal()`, `cek_anggaran()`, `hitung_batas_harian()` |
| Perulangan | `Dompet.rekap_per_kategori()`, `filter_transaksi()`, `hitung_porsi()` |
| List, dictionary, tuple, set | list transaksi, dict anggaran/rekap, tuple nilai balik, set di `kategori_unik()` |
| Fungsi | seluruh `logika.py` |
| Modul | `app.py`, `model.py`, `logika.py`, `penyimpanan.py`, `tampilan.py` |
| OOP class dan objek | `Transaksi`, `Dompet` |
| Inheritance | `Pemasukan` dan `Pengeluaran` turunan `Transaksi`; induk mewajibkan override `nilai_bertanda()` |
| Rekursif | `urutkan_transaksi()` (merge sort), `jumlah_rekursif()` (dipakai di `hitung_porsi()`) |

## Pembagian tugas
**Kelompok 6 - DompetKu**

| Anggota | NIM | Peran | Kontribusi |
|---|---|---|---|
| Arga Uzumaki Dwiyan | 0110226086 | Analis dan Perancang | `Transaksi`, `Pemasukan`, `Pengeluaran`, `validasi_input()` |
| Rusqi Yudha Wastu | 0110226008 | Pengembang Logika, serta Pengembang Antarmuka dan Deploy | `Dompet`, `rekap_per_kategori()`, `cek_anggaran()`, `app.py`, `tampilan.py`, `inisialisasi_data()`, `format_rupiah()`, `hitung_batas_harian()` |
| Nur Faijatul Anisa | 0110226045 | Penguji dan Dokumentasi | `filter_transaksi()`, `urutkan_transaksi()`, `jumlah_rekursif()`, README, kasus uji |

## Sumber referensi
- Streamlit Docs: https://docs.streamlit.io
- RPS Dasar-Dasar Pemrograman KMIE11002TI, STT Terpadu Nurul Fikri, 2026

## Penggunaan AI
Asisten AI (Claude) digunakan untuk membantu memahami konsep, menyusun kerangka kode awal, dan
mengganti ikon emoji dengan ikon Material/SVG pada antarmuka, serta membantu merapikan struktur kode
(memisahkan `tampilan.py`, memindahkan logika dari `app.py` ke `logika.py`, dan menyusun
`tests_otomatis.py`). Seluruh anggota telah membaca dan
dapat menjelaskan setiap bagian kode.