"""app.py - Antarmuka Streamlit DompetKu.

File ini hanya mengatur tampilan dan memanggil fungsi/class dari modul lain:
    model.py        -> class Transaksi, Pemasukan, Pengeluaran, Dompet
    logika.py       -> validasi, status anggaran, filter, rekursif, format
    penyimpanan.py  -> data awal/contoh dan ekspor/impor JSON
    tampilan.py     -> CSS, ikon SVG, dan potongan HTML
"""
from datetime import date

import streamlit as st

from logika import (
    filter_transaksi,
    format_angka_input,
    format_rupiah,
    hanya_pengeluaran,
    hitung_batas_harian,
    hitung_porsi,
    hitung_rata_harian,
    kategori_unik,
    pesan_peringatan_anggaran,
    urutkan_transaksi,
    validasi_input,
    validasi_nama_kategori,
    validasi_nominal,
)
from model import KATEGORI_DEFAULT, Pemasukan, Pengeluaran
from penyimpanan import buat_data_contoh, ekspor_json, impor_json, inisialisasi_data
from tampilan import CSS, html_aktivitas, html_bar_anggaran, kartu_metrik, svg_ikon

st.set_page_config(
    page_title="DompetKu - Pengelola Keuangan",
    page_icon=":material/account_balance_wallet:",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ================================================================== TAMPILAN (CSS)
st.markdown(CSS, unsafe_allow_html=True)

# Data hidup di st.session_state (per pengunjung); sesi baru dimulai dengan data contoh
if "dompet" not in st.session_state or not hasattr(st.session_state["dompet"], "ke_dict"):
    st.session_state["dompet"] = buat_data_contoh()
dompet = st.session_state["dompet"]

if "menu_aktif" not in st.session_state:
    st.session_state["menu_aktif"] = "Dashboard & Rekap"

bulan_ini = date.today().strftime("%Y-%m")

MENU_NAVIGASI = [
    "Dashboard & Rekap",
    "Catat Transaksi",
    "Riwayat Transaksi",
    "Target Anggaran",
    "Saran Harian",
    "Kelola Kategori",
]

DESKRIPSI_HALAMAN = {
    "Dashboard & Rekap": "Lihat ke mana uangmu pergi: ringkasan per bulan, rincian kategori, dan aktivitas terbaru.",
    "Catat Transaksi": "Catat uang masuk atau keluar dalam 5 langkah singkat. Saldo langsung diperbarui.",
    "Riwayat Transaksi": "Cari, saring, dan hapus transaksi. Urutan terbaru selalu ada di atas.",
    "Target Anggaran": "Tentukan, ubah, atau hapus batas belanja bulanan per kategori dan pantau pemakaiannya.",
    "Saran Harian": "Hitung batas belanja per hari supaya saldomu cukup sampai pemasukan berikutnya.",
    "Kelola Kategori": "Tambah, ganti nama, atau hapus kategori agar sesuai kebutuhanmu.",
}

IKON_MENU = {
    "Dashboard & Rekap": "dashboard",
    "Catat Transaksi": "add_circle",
    "Riwayat Transaksi": "receipt_long",
    "Target Anggaran": "target",
    "Saran Harian": "calendar_month",
    "Kelola Kategori": "sell",
}

# ================================================================== fungsi bantu / callback
def rapikan_angka(kunci):
    """Callback kolom angka: beri titik ribuan hanya jika input valid (25000 -> 25.000).

    Input yang tidak valid dibiarkan apa adanya supaya pesan galat muncul saat disimpan,
    dan tidak diam-diam berubah (mis. 25.5 tidak boleh berubah jadi 255).
    """
    teks = st.session_state[kunci]
    valid, _, _ = validasi_nominal(teks)
    # Angka yang sudah bertitik lalu diedit (mis. 40.000 + satu nol = 40.0000) tetap dirapikan
    # ulang jika tiap kelompok setelah titik berisi minimal 3 digit. Pola seperti 25.5 atau
    # 1.2.3 bukan hasil edit ribuan, jadi dibiarkan agar pesan galat tetap muncul.
    bagian = str(teks).strip().lower().replace("rp", "", 1).replace(" ", "").split(".")
    diedit_ribuan = (
        len(bagian) > 1
        and bagian[0].isascii() and bagian[0].isdigit()
        and all(b.isascii() and b.isdigit() and len(b) >= 3 for b in bagian[1:])
    )
    if valid or diedit_ribuan:
        st.session_state[kunci] = format_angka_input(teks)


def pastikan_pilihan(kunci, pilihan):
    """Jika nilai tersimpan sebuah selectbox sudah tidak ada di pilihan, reset ke pilihan pertama."""
    if st.session_state.get(kunci) not in pilihan:
        st.session_state[kunci] = pilihan[0]


def tampilkan_pesan(kunci):
    """Menampilkan (sekali) pesan yang disimpan callback: daftar (jenis_pesan, teks)."""
    for jenis_pesan, teks in st.session_state.pop(kunci, []):
        getattr(st, jenis_pesan)(teks)


def muat_contoh():
    """Callback: ganti seluruh data dengan data contoh."""
    st.session_state["dompet"] = buat_data_contoh()
    st.session_state["konfirmasi_kosong"] = False


def minta_konfirmasi_kosong():
    """Callback: tampilkan dulu pertanyaan konfirmasi sebelum data dikosongkan."""
    st.session_state["konfirmasi_kosong"] = True


def batal_kosongkan():
    """Callback: batalkan pengosongan data."""
    st.session_state["konfirmasi_kosong"] = False


def kosongkan_data():
    """Callback: kosongkan seluruh data (setelah dikonfirmasi)."""
    st.session_state["dompet"] = inisialisasi_data()
    st.session_state["konfirmasi_kosong"] = False


def simpan_transaksi():
    """Callback tombol Simpan di menu Catat."""
    s = st.session_state
    jenis = s["jenis_catat"]
    kategori = s["kategori_catat"]
    valid, pesan, nominal = validasi_input(s["nominal_catat"], kategori)
    if not valid:
        s["pesan_catat"] = [("error", pesan)]
        return
    kelas = Pengeluaran if jenis == "Pengeluaran" else Pemasukan
    s["dompet"].tambah(kelas(nominal, kategori, s["keterangan_catat"].strip(), s["tanggal_catat"]))

    daftar_pesan = [("success", f"{jenis} sebesar {format_rupiah(nominal)} ({kategori}) berhasil disimpan!")]
    if jenis == "Pengeluaran" and kategori in s["dompet"].anggaran:
        terpakai = s["dompet"].rekap_per_kategori(bulan_ini).get(kategori, 0)
        peringatan = pesan_peringatan_anggaran(kategori, terpakai, s["dompet"].anggaran[kategori])
        if peringatan:
            daftar_pesan.append(("warning", peringatan))
    s["pesan_catat"] = daftar_pesan
    s["nominal_catat"] = ""
    s["keterangan_catat"] = ""


def simpan_anggaran():
    """Callback tombol Simpan / Edit anggaran."""
    s = st.session_state
    kategori = s["kategori_anggaran"]
    sudah_ada = kategori in s["dompet"].anggaran
    valid, pesan, batas = validasi_input(s["batas_anggaran"], kategori)
    if valid:
        s["dompet"].atur_anggaran(kategori, batas)
        aksi = "diperbarui menjadi" if sudah_ada else "diatur ke"
        s["pesan_anggaran"] = [("success", f"Target anggaran {kategori} {aksi} {format_rupiah(batas)}/bulan.")]
        s["batas_anggaran"] = ""
    else:
        s["pesan_anggaran"] = [("error", pesan)]


def hapus_anggaran_cb():
    """Callback tombol Hapus anggaran."""
    s = st.session_state
    kategori = s.get("kategori_hapus_anggaran")
    if kategori and s["dompet"].hapus_anggaran(kategori):
        s["pesan_anggaran"] = [("success", f"Target anggaran untuk '{kategori}' berhasil dihapus.")]
    else:
        s["pesan_anggaran"] = [("error", "Target anggaran tidak ditemukan.")]


def tambah_kategori():
    """Callback form tambah kategori."""
    s = st.session_state
    jenis = s["jenis_kategori"]
    valid, pesan, nama = validasi_nama_kategori(
        s["nama_kategori_baru"], s["dompet"].daftar_kategori(jenis)
    )
    if not valid:
        s["pesan_kategori"] = [("error", pesan)]
        return
    s["dompet"].tambah_kategori(jenis, nama)
    s["pesan_kategori"] = [("success", f"Kategori '{nama}' berhasil ditambahkan ke {jenis}.")]


def ubah_kategori():
    """Callback form ganti nama kategori."""
    s = st.session_state
    jenis = s["jenis_kategori"]
    lama = s["kategori_ubah"]
    daftar_lain = [k for k in s["dompet"].daftar_kategori(jenis) if k != lama]
    valid, pesan, baru = validasi_nama_kategori(s["nama_ubah"], daftar_lain)
    if not valid:
        s["pesan_kategori"] = [("error", pesan)]
        return
    try:
        jumlah = s["dompet"].ganti_nama_kategori(jenis, lama, baru)
        s["pesan_kategori"] = [
            ("success", f"'{lama}' diubah menjadi '{baru}' ({jumlah} transaksi ikut diperbarui).")
        ]
    except ValueError as galat:
        s["pesan_kategori"] = [("error", str(galat))]


def hapus_kategori():
    """Callback tombol hapus kategori."""
    s = st.session_state
    jenis = s["jenis_kategori"]
    nama = s["kategori_hapus"]
    try:
        jumlah = s["dompet"].hapus_kategori(jenis, nama)
        s["pesan_kategori"] = [
            ("success", f"Kategori '{nama}' dihapus. {jumlah} transaksi dipindah ke '{KATEGORI_DEFAULT}'.")
        ]
    except ValueError as galat:
        s["pesan_kategori"] = [("error", str(galat))]


# ================================================================== SIDEBAR NAVIGASI
with st.sidebar:
    st.markdown(
        f"""
        <div class="brand">{svg_ikon("Logo", 28)}<span>DompetKu</span></div>
        <div class="brand-sub">Catat uang, jaga anggaran, tenang sampai akhir bulan.</div>
        <div class="sidebar-balance">
            <div class="l">Sisa saldo saat ini</div>
            <div class="v">{format_rupiah(dompet.hitung_saldo())}</div>
        </div>
        <div class="sidebar-menu-title">Menu</div>
        """,
        unsafe_allow_html=True,
    )

    with st.container(border=True):
        for item_menu in MENU_NAVIGASI:
            sedang_aktif = st.session_state["menu_aktif"] == item_menu
            if st.button(
                f":material/{IKON_MENU[item_menu]}: {item_menu}",
                key=f"nav_{item_menu}",
                use_container_width=True,
                type="primary" if sedang_aktif else "secondary",
            ):
                st.session_state["menu_aktif"] = item_menu
                st.rerun()

    menu_aktif = st.session_state["menu_aktif"]

    st.markdown(
        """
        <div class="alur">
            <b>Alur singkat</b><br>
            1. Catat pemasukan awal<br>
            2. Atur target anggaran<br>
            3. Catat pengeluaran harian<br>
            4. Cek dashboard dan saran harian
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.divider()

    with st.expander(":material/save: Backup & Reset Data"):
        st.caption(
            "Data hanya tersimpan selama sesi browser ini dan tidak dibagikan ke pengunjung lain. "
            "Unduh backup agar bisa dipulihkan nanti."
        )
        st.download_button(
            ":material/download: Unduh Backup (.json)",
            data=ekspor_json(dompet),
            file_name=f"backup_dompetku_{date.today().isoformat()}.json",
            mime="application/json",
            use_container_width=True,
        )
        file_upload = st.file_uploader("Pulihkan dari Backup", type=["json"], label_visibility="collapsed")
        if file_upload is not None:
            if st.button(":material/upload: Terapkan File Backup", use_container_width=True):
                try:
                    st.session_state["dompet"] = impor_json(file_upload.read().decode("utf-8"))
                    st.rerun()
                except (ValueError, UnicodeDecodeError):
                    st.error("Format file backup tidak valid.")

        st.button(":material/science: Muat Data Contoh", on_click=muat_contoh, use_container_width=True)

        if st.session_state.get("konfirmasi_kosong"):
            st.warning("Yakin ingin menghapus SEMUA transaksi, anggaran, dan kategori kustom?")
            k1, k2 = st.columns(2)
            k1.button("Ya, hapus", on_click=kosongkan_data, type="primary", use_container_width=True)
            k2.button("Batal", on_click=batal_kosongkan, use_container_width=True)
        else:
            st.button(":material/delete: Kosongkan Semua Data", on_click=minta_konfirmasi_kosong, use_container_width=True)


# ================================================================== HEADER: BANNER SALDO + JUDUL HALAMAN
st.markdown(
    f"""
    <div class="hero">
        <div>
            <div class="hero-label">Sisa saldo</div>
            <div class="hero-saldo">{format_rupiah(dompet.hitung_saldo())}</div>
        </div>
        <div class="hero-stats">
            <div class="hero-stat"><b>{format_rupiah(dompet.total_pemasukan())}</b><span>Total pemasukan</span></div>
            <div class="hero-stat"><b>{format_rupiah(dompet.total_pengeluaran())}</b><span>Total pengeluaran</span></div>
            <div class="hero-stat"><b>{len(dompet.daftar_transaksi)} transaksi</b><span>Total catatan</span></div>
        </div>
    </div>
    <div class="judul-halaman">{svg_ikon(menu_aktif)}<span>{menu_aktif}</span></div>
    <div class="sub-halaman">{DESKRIPSI_HALAMAN[menu_aktif]}</div>
    """,
    unsafe_allow_html=True,
)


# ================================================================== HALAMAN 1: DASHBOARD & REKAP
if menu_aktif == "Dashboard & Rekap":
    if not dompet.daftar_transaksi:
        with st.container(border=True):
            st.subheader(":material/waving_hand: Selamat datang di DompetKu!")
            st.write("Dompetmu masih kosong. Ikuti 3 langkah ini untuk mulai:")
            st.write("")

            g1, g2, g3 = st.columns(3, gap="medium")
            langkah = [
                (g1, "1", "Isi pemasukan awal",
                 "Buka **:material/add_circle: Catat Transaksi**, pilih **Pemasukan** (misal Uang Saku), lalu masukkan saldo awalmu."),
                (g2, "2", "Atur target anggaran",
                 "Buka **:material/target: Target Anggaran** dan tentukan batas belanja bulanan agar uang tidak cepat habis."),
                (g3, "3", "Catat belanja harian",
                 "Catat setiap uang keluar sebagai **Pengeluaran**. Rekap dan saran harian dihitung otomatis."),
            ]
            for kolom, no, judul, isi in langkah:
                with kolom:
                    with st.container(border=True):
                        st.markdown(f'<div class="langkah-no">{no}</div>', unsafe_allow_html=True)
                        st.markdown(f"**{judul}**")
                        st.caption(isi)
            st.write("")
            if st.button(":material/add_circle: Catat pemasukan pertamaku", type="primary"):
                st.session_state["menu_aktif"] = "Catat Transaksi"
                st.rerun()
    else:
        col_judul, col_filter = st.columns([2.5, 1])
        with col_judul:
            st.subheader("Ringkasan periode")
            st.caption("Pilih bulan untuk melihat pemasukan, pengeluaran, dan rincian kategorinya.")
        with col_filter:
            pilih = st.selectbox("Periode bulan", ["Semua"] + dompet.daftar_bulan())
        bulan = None if pilih == "Semua" else pilih

        m1, m2, m3 = st.columns(3)
        saldo_periode = dompet.hitung_saldo(bulan)
        m1.markdown(
            kartu_metrik("Pemasukan", format_rupiah(dompet.total_pemasukan(bulan)), "Masuk", "#16a34a", f"Periode: {pilih}", True),
            unsafe_allow_html=True,
        )
        m2.markdown(
            kartu_metrik("Pengeluaran", format_rupiah(dompet.total_pengeluaran(bulan)), "Keluar", "#dc2626", f"Periode: {pilih}", True),
            unsafe_allow_html=True,
        )
        m3.markdown(
            kartu_metrik("Arus kas bersih", format_rupiah(saldo_periode), "Logo",
                         "#0f766e" if saldo_periode >= 0 else "#dc2626", "Pemasukan dikurangi pengeluaran", True),
            unsafe_allow_html=True,
        )

        st.write("")

        rekap = dompet.rekap_per_kategori(bulan)
        if rekap:
            porsi = hitung_porsi(rekap)  # list (kategori, total, persen), terbesar dulu

            col_tabel, col_grafik = st.columns([1.15, 1], gap="medium")
            with col_tabel:
                with st.container(border=True):
                    st.markdown("#### :material/receipt_long: Pengeluaran per kategori")
                    baris = [
                        {"Kategori": nama, "Total": format_rupiah(jumlah), "Porsi": f"{persen:.1f}%"}
                        for nama, jumlah, persen in porsi
                    ]
                    st.dataframe(baris, hide_index=True, use_container_width=True)

            with col_grafik:
                with st.container(border=True):
                    st.markdown("#### :material/show_chart: Grafik pengeluaran (Rp)")
                    st.bar_chart({nama: jumlah for nama, jumlah, _ in porsi}, height=260, color="#0f766e")
        else:
            st.info("Belum ada pengeluaran pada periode ini. Baru ada pemasukan yang tercatat.")

        st.write("")
        with st.container(border=True):
            st.markdown("#### :material/schedule: 5 aktivitas terbaru")
            terbaru = urutkan_transaksi(dompet.ambil(bulan))[:5]
            st.markdown(html_aktivitas(terbaru), unsafe_allow_html=True)


# ================================================================== HALAMAN 2: CATAT TRANSAKSI
elif menu_aktif == "Catat Transaksi":
    col_form, col_info = st.columns([1.4, 1], gap="large")

    with col_form:
        with st.container(border=True):
            st.subheader("Formulir transaksi")
            st.caption("Isi dari atas ke bawah, lalu klik Simpan transaksi.")

            jenis = st.radio(
                "1. Jenis transaksi",
                ["Pemasukan", "Pengeluaran"] if not dompet.daftar_transaksi else ["Pengeluaran", "Pemasukan"],
                horizontal=True,
                key="jenis_catat",
            )
            pilihan_kategori = dompet.daftar_kategori(jenis)
            pastikan_pilihan("kategori_catat", pilihan_kategori)

            c1, c2 = st.columns(2)
            c1.selectbox("2. Kategori", pilihan_kategori, key="kategori_catat")
            c2.date_input("3. Tanggal", value=date.today(), key="tanggal_catat")

            st.text_input(
                "4. Nominal (Rp)",
                key="nominal_catat",
                placeholder="Ketik angka saja, contoh: 50000",
                on_change=rapikan_angka,
                args=("nominal_catat",),
                help="Titik ribuan muncul otomatis setelah kamu menekan Enter atau klik di luar kolom.",
            )
            st.text_input(
                "5. Keterangan (opsional)",
                key="keterangan_catat",
                placeholder="Contoh: Uang saku bulanan / Makan siang",
            )
            st.write("")
            st.button(":material/save: Simpan transaksi", on_click=simpan_transaksi, type="primary", use_container_width=True)
            tampilkan_pesan("pesan_catat")

    with col_info:
        with st.container(border=True):
            st.subheader("Status & panduan")
            if not dompet.daftar_transaksi:
                st.info(
                    ":material/lightbulb: **Mulai dari sini:** saldomu masih **Rp0**. Pilih **Pemasukan** "
                    "untuk mencatat uang saku atau saldo awal."
                )

            kat_terpilih = st.session_state.get("kategori_catat")
            if jenis == "Pengeluaran" and kat_terpilih in dompet.anggaran:
                batas = dompet.anggaran[kat_terpilih]
                terpakai = dompet.rekap_per_kategori(bulan_ini).get(kat_terpilih, 0)
                st.caption(f"Anggaran {kat_terpilih} bulan ini")
                st.markdown(html_bar_anggaran(kat_terpilih, terpakai, batas), unsafe_allow_html=True)
            elif jenis == "Pengeluaran":
                st.caption(
                    f"Kategori **{kat_terpilih}** belum punya target bulanan. "
                    "Atur di menu **:material/target: Target Anggaran** jika perlu."
                )
            else:
                st.caption("Pemasukan akan langsung menambah sisa saldo kamu.")

            st.divider()
            st.markdown("**3 catatan terakhir**")
            st.markdown(html_aktivitas(urutkan_transaksi(dompet.daftar_transaksi)[:3]), unsafe_allow_html=True)


# ================================================================== HALAMAN 3: RIWAYAT TRANSAKSI
elif menu_aktif == "Riwayat Transaksi":
    if not dompet.daftar_transaksi:
        st.info(":material/inbox: Belum ada riwayat. Catat transaksi pertamamu di menu **:material/add_circle: Catat Transaksi**.")
    else:
        with st.container(border=True):
            st.subheader("Filter & daftar transaksi")
            kolom1, kolom2, kolom3 = st.columns([1, 1, 1.5])
            pilihan_filter = ["Semua"] + kategori_unik(dompet.daftar_transaksi)
            pastikan_pilihan("kategori_filter", pilihan_filter)

            jenis_filter = kolom1.selectbox("Jenis", ["Semua", "Pemasukan", "Pengeluaran"])
            kategori_filter = kolom2.selectbox("Kategori", pilihan_filter, key="kategori_filter")
            kata_kunci = kolom3.text_input("Cari catatan", placeholder="Ketik keterangan atau kategori...")

            hasil = filter_transaksi(
                dompet.daftar_transaksi, kategori_filter, jenis_filter, kata_kunci
            )
            hasil = urutkan_transaksi(hasil)  # rekursif: terbaru di atas

            if hasil:
                baris = []
                for idx, t in enumerate(hasil, start=1):
                    data = t.ke_baris()
                    masuk = data["Jenis"] == "Pemasukan"
                    baris.append({
                        "No": idx,
                        "Tanggal": data["Tanggal"],
                        "Jenis": f"{'▲' if masuk else '▼'} {data['Jenis']}",
                        "Kategori": data["Kategori"],
                        "Keterangan": data["Keterangan"] if data["Keterangan"] else "-",
                        "Nominal": f"{'+' if masuk else '-'}{format_rupiah(data['Nominal'])}",
                    })
                st.dataframe(baris, hide_index=True, use_container_width=True)
                st.caption(f"Menampilkan {len(hasil)} dari {len(dompet.daftar_transaksi)} transaksi.")
            else:
                st.warning("Tidak ada transaksi yang cocok. Coba ubah filter atau kata kunci.")

        if hasil:
            st.write("")
            with st.expander(":material/delete: Hapus transaksi yang salah input"):
                st.caption("Pilih nomor (kolom **No**) dari tabel di atas, lalu klik Hapus.")
                c_del1, c_del2 = st.columns([1.5, 1])
                with c_del1:
                    nomor_hapus = st.number_input(
                        "Nomor transaksi yang akan dihapus",
                        min_value=1,
                        max_value=len(hasil),
                        value=1,
                        step=1,
                    )
                    if st.button("Hapus transaksi terpilih", type="secondary"):
                        objek_target = hasil[int(nomor_hapus) - 1]
                        if dompet.hapus_transaksi(objek_target):
                            st.success("Transaksi terpilih berhasil dihapus.")
                            st.rerun()
                with c_del2:
                    st.write("")
                    st.write("")
                    if st.button("Hapus catatan paling terakhir", use_container_width=True):
                        if dompet.hapus_terakhir():
                            st.info("Transaksi terakhir dihapus.")
                            st.rerun()


# ================================================================== HALAMAN 4: TARGET ANGGARAN
elif menu_aktif == "Target Anggaran":
    col_atur, col_status = st.columns([1, 1.5], gap="large")

    with col_atur:
        with st.container(border=True):
            st.subheader("Atur / Edit target bulanan")
            st.caption("Pilih kategori, isi batas maksimal baru, lalu simpan.")
            pilihan_anggaran = dompet.daftar_kategori("Pengeluaran")
            pastikan_pilihan("kategori_anggaran", pilihan_anggaran)
            kat_dipilih = st.selectbox("Kategori pengeluaran", pilihan_anggaran, key="kategori_anggaran")

            if kat_dipilih in dompet.anggaran:
                st.caption(
                    f":material/edit: Target saat ini: **{format_rupiah(dompet.anggaran[kat_dipilih])}** — "
                    "isi nominal baru di bawah untuk mengubahnya."
                )

            st.text_input(
                "Batas maksimal per bulan (Rp)",
                key="batas_anggaran",
                placeholder="Contoh: 500000",
                on_change=rapikan_angka,
                args=("batas_anggaran",),
            )
            st.write("")
            label_tombol = ":material/edit: Perbarui target" if kat_dipilih in dompet.anggaran else ":material/save: Simpan target"
            st.button(label_tombol, on_click=simpan_anggaran, type="primary", use_container_width=True)
            tampilkan_pesan("pesan_anggaran")

            # Bagian hapus target anggaran
            if dompet.anggaran:
                st.divider()
                st.markdown("**:material/delete: Hapus target anggaran**")
                daftar_target_aktif = list(dompet.anggaran.keys())
                pastikan_pilihan("kategori_hapus_anggaran", daftar_target_aktif)
                st.selectbox(
                    "Pilih target yang akan dihapus",
                    daftar_target_aktif,
                    key="kategori_hapus_anggaran",
                )
                st.button(
                    "Hapus target terpilih",
                    on_click=hapus_anggaran_cb,
                    type="secondary",
                    use_container_width=True,
                )

    with col_status:
        with st.container(border=True):
            st.subheader(f"Realisasi bulan {bulan_ini}")
            terpakai_bulan = dompet.rekap_per_kategori(bulan_ini)
            if not dompet.anggaran:
                st.info(
                    ":material/target: **Belum ada target.** Pilih kategori di sebelah kiri (misal **Makan**), "
                    "lalu isi batas bulananmu. Peringatan muncul saat pemakaian mencapai **80%**."
                )
            for nama, batas in dompet.anggaran.items():
                st.markdown(html_bar_anggaran(nama, terpakai_bulan.get(nama, 0), batas), unsafe_allow_html=True)


# ================================================================== HALAMAN 5: SARAN HARIAN
elif menu_aktif == "Saran Harian":
    saldo = dompet.hitung_saldo()
    if saldo <= 0:
        st.warning(
            ":material/warning: **Saldo saat ini Rp0 atau minus.** Catat pemasukan dulu di menu "
            "**:material/add_circle: Catat Transaksi** agar batas belanja harian bisa dihitung."
        )
    else:
        with st.container(border=True):
            st.subheader("Simulasi batas belanja per hari")
            st.caption("Isi berapa lama lagi sampai pemasukan berikutnya (hari, minggu, atau bulan), hasilnya langsung muncul.")

            col_satuan, col_input, _ = st.columns([1, 1.5, 1.5])
            satuan = col_satuan.selectbox("Satuan waktu", ["Hari", "Minggu", "Bulan"])
            # dictionary: satuan -> (pengali ke hari, batas maksimal, nilai awal)
            aturan_satuan = {"Hari": (1, 365, 10), "Minggu": (7, 52, 2), "Bulan": (30, 12, 1)}
            pengali, maksimal, awal = aturan_satuan[satuan]
            jumlah = col_input.number_input(
                f"Berapa {satuan.lower()} lagi sampai uang saku berikutnya?",
                min_value=1,
                max_value=maksimal,
                value=awal,
                step=1,
                help="Batas maksimal: 365 hari, 52 minggu, atau 12 bulan (1 minggu = 7 hari, 1 bulan = 30 hari).",
            )
            hari = jumlah * pengali
            st.caption(
                f"Batas pilihan: maksimal {maksimal} {satuan.lower()} "
                f"(sekitar 1 tahun). Hitungan saat ini: {jumlah} {satuan.lower()} = {hari} hari. "
                "Catatan: 1 minggu dihitung 7 hari dan 1 bulan dihitung 30 hari."
            )
            pengeluaran_bulan = hanya_pengeluaran(dompet.ambil(bulan_ini))
            rata = hitung_rata_harian(pengeluaran_bulan)
            batas_harian, status_saran = hitung_batas_harian(saldo, int(hari), rata)

            st.write("")
            s1, s2, s3 = st.columns(3)
            s1.markdown(kartu_metrik("Sisa saldo", format_rupiah(saldo), "Logo", "#0f766e", "Saldo saat ini"), unsafe_allow_html=True)
            s2.markdown(
                kartu_metrik("Batas aman / hari", format_rupiah(batas_harian), "Target Anggaran", "#16a34a", f"Untuk {int(hari)} hari ke depan"),
                unsafe_allow_html=True,
            )
            s3.markdown(
                kartu_metrik("Rata-rata pengeluaran / hari", format_rupiah(round(rata)), "Rata", "#d97706", "Dihitung dari bulan ini"),
                unsafe_allow_html=True,
            )

            st.write("")
            if status_saran.startswith("Aman"):
                st.success(f":material/check_circle: {status_saran}")
            else:
                st.warning(f":material/warning: {status_saran}")


# ================================================================== HALAMAN 6: KELOLA KATEGORI
elif menu_aktif == "Kelola Kategori":
    with st.container(border=True):
        jenis_k = st.radio(
            "Kelompok kategori", ["Pengeluaran", "Pemasukan"], horizontal=True, key="jenis_kategori"
        )
        daftar_k = dompet.daftar_kategori(jenis_k)
        st.info(f"**Kategori {jenis_k} aktif:** " + " • ".join(daftar_k))
        st.caption(f"Kategori bawaan '{KATEGORI_DEFAULT}' bersifat tetap dan tidak bisa diubah atau dihapus.")
        tampilkan_pesan("pesan_kategori")

    st.write("")
    col_k1, col_k2, col_k3 = st.columns(3, gap="medium")

    with col_k1:
        with st.container(border=True):
            st.markdown("#### :material/add_circle: Tambah")
            with st.form("form_tambah_kategori", clear_on_submit=True):
                st.text_input("Nama kategori baru", key="nama_kategori_baru", max_chars=20, placeholder="Misal: Kos, Paket Data")
                st.form_submit_button("Tambah kategori", on_click=tambah_kategori, use_container_width=True)

    bisa_diubah = [k for k in daftar_k if k != KATEGORI_DEFAULT]
    with col_k2:
        with st.container(border=True):
            st.markdown("#### :material/edit: Ganti nama")
            if bisa_diubah:
                pastikan_pilihan("kategori_ubah", bisa_diubah)
                with st.form("form_ubah_kategori", clear_on_submit=True):
                    st.selectbox("Kategori yang diganti", bisa_diubah, key="kategori_ubah")
                    st.text_input("Nama baru", key="nama_ubah", max_chars=20, placeholder="Masukkan nama baru")
                    st.form_submit_button("Simpan nama baru", on_click=ubah_kategori, use_container_width=True)
            else:
                st.caption("Belum ada kategori kustom yang bisa diganti namanya.")

    with col_k3:
        with st.container(border=True):
            st.markdown("#### :material/delete: Hapus")
            if bisa_diubah:
                pastikan_pilihan("kategori_hapus", bisa_diubah)
                st.selectbox("Kategori yang dihapus", bisa_diubah, key="kategori_hapus")
                dipakai = dompet.hitung_pemakaian_kategori(jenis_k, st.session_state["kategori_hapus"])
                st.caption(
                    f"Dipakai **{dipakai} transaksi**. Jika dihapus, transaksinya dipindah ke '{KATEGORI_DEFAULT}'."
                )
                st.button("Hapus kategori", on_click=hapus_kategori, use_container_width=True)
            else:
                st.caption("Belum ada kategori kustom yang bisa dihapus.")