# Kasus Uji Manual DompetKu

Logika (validasi, anggaran, rekap, pengurutan, ekspor/impor) sudah diuji otomatis lewat
`python tests_otomatis.py`. Tabel di bawah untuk memeriksa tampilan langsung di aplikasi.
Setiap sesi baru dimulai dengan **data contoh**; gunakan sidebar **Backup & Reset Data**
untuk memuat ulang data contoh atau mengosongkannya.

| No | Fitur | Input | Hasil yang diharapkan |
|---|---|---|---|
| 1 | Catat | Pengeluaran, Makan, `25000` | Pesan sukses, total pengeluaran naik Rp25.000 dan saldo turun Rp25.000 |
| 2 | Catat | Nominal `25.000` | Diterima sebagai 25000 |
| 3 | Catat | Nominal kosong | Error "Nominal tidak boleh kosong." |
| 4 | Catat | Nominal `abc` | Error "Nominal hanya boleh berisi angka (tanpa huruf, koma, atau minus)." |
| 5 | Catat | Nominal `-5000` | Error "Nominal hanya boleh berisi angka (tanpa huruf, koma, atau minus)." |
| 6 | Catat | Nominal `0` | Error "Nominal harus lebih dari 0." |
| 7 | Catat | Nominal `nan` atau `inf` | Error angka, tidak disimpan |
| 8 | Catat | Pengeluaran Kuliah (data contoh: anggaran sudah terlampaui) | Berhasil disimpan + peringatan "terlampaui" |
| 9 | Riwayat | Filter Jenis = Pemasukan | Hanya pemasukan tampil |
| 10 | Riwayat | Kata kunci `kantin` | Hanya transaksi berketerangan kantin |
| 11 | Riwayat | Kata kunci tidak ada (`zzz`) | Pesan "Tidak ada transaksi yang cocok." |
| 12 | Riwayat | Urutan tabel | Tanggal terbaru di atas |
| 13 | Riwayat | Hapus catatan paling terakhir | Transaksi hilang, saldo menyesuaikan |
| 14 | Dashboard | Periode bulan ini | Kartu angka dan porsi per kategori benar (total porsi 100%) |
| 15 | Anggaran | Data contoh: Makan 75.000 dari 90.000 | Status "Hampir habis" (83%) |
| 16 | Anggaran | Data contoh: Kuliah 85.000 dari 80.000 | Status "Terlampaui" (106%) |
| 17 | Anggaran | Batas `0` atau huruf | Error, anggaran tidak berubah |
| 18 | Saran | Hari tersisa 10, saldo Rp1.000.000 | Batas aman/hari = Rp100.000 |
| 19 | Saran | Saldo sudah minus atau nol | Peringatan "Saldo saat ini Rp0 atau minus" |
| 20 | Umum | Refresh halaman (F5) | Sesi baru, data kembali ke data contoh |
| 21 | Sidebar | Kosongkan Semua Data lalu klik "Batal" | Data tetap ada |
| 22 | Sidebar | Kosongkan Semua Data lalu klik "Ya, hapus" | Saldo Rp0, halaman Dashboard menampilkan panduan awal |
| 23 | Sidebar | Unduh backup, kosongkan, lalu pulihkan file backup | Data kembali seperti sebelum dikosongkan |
| 24 | Sidebar | Pulihkan file .json yang isinya bukan backup | Pesan "Format file backup tidak valid." |
| 25 | Kategori | Tambah kategori yang sudah ada (huruf beda besar/kecil) | Error "Kategori '...' sudah ada." |
| 26 | Kategori | Hapus kategori yang dipakai transaksi | Transaksi pindah ke "Lainnya" |
