"""tampilan.py - Elemen tampilan DompetKu (CSS, ikon SVG, potongan HTML).

File ini hanya membuat teks/HTML dan TIDAK meng-import streamlit, sehingga app.py
cukup memanggil fungsi-fungsi di sini. Semua perhitungan angka ada di logika.py.
"""
from html import escape

from logika import cek_anggaran, format_rupiah

# Palet: teal tua (merek), hijau (pemasukan), merah (pengeluaran), amber (peringatan)
CSS = """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    :root {
        --teal: #0f766e;
        --teal-gelap: #0b4f4a;
        --hijau: #16a34a;
        --merah: #dc2626;
        --amber: #d97706;
        --garis: rgba(128, 128, 128, 0.22);
        --kartu: rgba(128, 128, 128, 0.06);
    }

    html, body, .stApp, .stMarkdown, p, label, input, textarea, button {
        font-family: 'Plus Jakarta Sans', system-ui, sans-serif;
    }
    .block-container { padding-top: 1.6rem; padding-bottom: 3rem; max-width: 1200px; }
    header[data-testid="stHeader"] { background: transparent; }

    /* ---------- Banner saldo (elemen utama halaman) ---------- */
    .hero {
        display: flex; flex-wrap: wrap; gap: 1.5rem; justify-content: space-between; align-items: center;
        background: linear-gradient(120deg, var(--teal-gelap), var(--teal));
        color: #fff; border-radius: 18px; padding: 1.2rem 1.6rem; margin-bottom: 1.2rem;
        box-shadow: 0 8px 24px rgba(15, 118, 110, 0.25); position: relative; overflow: hidden;
    }
    .hero::before {
        content: ""; position: absolute; right: -50px; top: -70px; width: 220px; height: 220px;
        border-radius: 50%; background: rgba(255, 255, 255, 0.07);
    }
    .hero::after {
        content: ""; position: absolute; right: 120px; bottom: -90px; width: 160px; height: 160px;
        border-radius: 50%; background: rgba(255, 255, 255, 0.05);
    }
    .hero > * { position: relative; z-index: 1; }
    .hero-label { font-size: 0.85rem; opacity: 0.85; }
    .hero-saldo { font-size: 1.9rem; font-weight: 800; line-height: 1.15; letter-spacing: -0.02em; }
    .hero-stats { display: flex; flex-wrap: wrap; gap: 0.8rem; }
    .hero-stat {
        background: rgba(255, 255, 255, 0.13); border-radius: 12px;
        padding: 0.55rem 0.9rem; min-width: 130px; border: 1px solid rgba(255, 255, 255, 0.12);
    }
    .hero-stat b { display: block; font-size: 1.05rem; font-weight: 700; }
    .hero-stat span { font-size: 0.78rem; opacity: 0.85; }

    /* ---------- Judul halaman ---------- */
    .judul-halaman svg.ikon { color: var(--teal); flex-shrink: 0; }
    .judul-halaman { display: flex; align-items: center; gap: 0.6rem; }
    .judul-halaman { font-size: 1.6rem; font-weight: 800; margin: 0.2rem 0 0.1rem 0; letter-spacing: -0.01em; }
    .sub-halaman { opacity: 0.7; margin-bottom: 1.2rem; font-size: 0.95rem; }

    /* ---------- Kartu & metrik ---------- */
    div[data-testid="stMetric"] {
        background: var(--kartu); border: 1px solid var(--garis);
        padding: 14px 18px; border-radius: 14px;
    }
    div[data-testid="stVerticalBlockBorderWrapper"] { border-radius: 14px; box-shadow: 0 1px 4px rgba(15, 23, 42, 0.05); }
    .metrik {
        display: flex; align-items: center; gap: 0.85rem; padding: 0.85rem 1rem; border-radius: 14px;
        border: 1px solid var(--garis); border-left: 4px solid var(--wm);
        background: linear-gradient(135deg, var(--wm-bg), rgba(255, 255, 255, 0) 75%), #fff;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.05);
    }
    .metrik-ikon {
        width: 42px; height: 42px; border-radius: 12px; display: flex; align-items: center;
        justify-content: center; flex-shrink: 0; background: var(--wm-bg); color: var(--wm);
    }
    .metrik-isi { min-width: 0; }
    .metrik-label { font-size: 0.78rem; font-weight: 600; opacity: 0.7; }
    .metrik-nilai { font-size: 1.4rem; font-weight: 800; letter-spacing: -0.02em; line-height: 1.25; white-space: nowrap; }
    .metrik-sub { font-size: 0.72rem; opacity: 0.55; margin-top: 1px; }

    /* ---------- Tombol ---------- */
    button[kind="primary"], button[data-testid="stBaseButton-primary"],
    button[data-testid="stBaseButton-primaryFormSubmit"] {
        background-color: var(--teal) !important; border-color: var(--teal) !important; color: #fff !important;
        font-weight: 600; border-radius: 10px;
    }
    button[kind="primary"]:hover, button[data-testid="stBaseButton-primary"]:hover {
        background-color: var(--teal-gelap) !important; border-color: var(--teal-gelap) !important;
    }
    button[kind="secondary"], button[data-testid="stBaseButton-secondary"] { border-radius: 10px; }

    /* ---------- Sidebar ---------- */
    section[data-testid="stSidebar"] > div:first-child { padding: 0 1rem 1rem 1rem; }
    [data-testid="stSidebarHeader"] { height: auto !important; min-height: 0 !important; padding: 0.5rem 0.2rem 0 !important; margin-bottom: 0 !important; }
    [data-testid="stSidebarUserContent"] { padding-top: 0 !important; }
    .brand { font-size: 1.5rem; font-weight: 800; letter-spacing: -0.02em; display: flex; align-items: center; gap: 0.5rem; color: var(--teal); }
    .brand-sub { font-size: 0.82rem; opacity: 0.65; margin-bottom: 0.8rem; }
    .sidebar-balance {
        background: linear-gradient(135deg, rgba(15, 118, 110, 0.18), rgba(15, 118, 110, 0.06));
        border: 1px solid rgba(15, 118, 110, 0.35); border-left: 4px solid var(--teal);
        padding: 12px 14px; border-radius: 12px; margin-bottom: 0.8rem;
    }
    .sidebar-balance .l { font-size: 0.78rem; opacity: 0.8; }
    .sidebar-balance .v { font-size: 1.3rem; font-weight: 800; }
    .sidebar-menu-title { font-size: 0.74rem; font-weight: 700; opacity: 0.6; margin: 0.4rem 0 0.5rem 0.2rem; }
    section[data-testid="stSidebar"] button { justify-content: flex-start !important; text-align: left !important; }
    section[data-testid="stSidebar"] div[data-testid="stVerticalBlockBorderWrapper"] button {
        padding: 0.5rem 0.8rem !important; font-size: 0.92rem !important; border-radius: 9px !important;
    }
    section[data-testid="stSidebar"] div[data-testid="stVerticalBlockBorderWrapper"] div[data-testid="stVerticalBlock"] {
        gap: 0.3rem;
    }
    .alur { font-size: 0.8rem; opacity: 0.7; line-height: 1.5; margin-top: 0.8rem; }

    /* ---------- Daftar aktivitas ---------- */
    .aktivitas {
        display: flex; align-items: center; justify-content: space-between; gap: 0.8rem;
        padding: 0.65rem 0.2rem; border-bottom: 1px solid var(--garis);
    }
    .aktivitas:last-child { border-bottom: none; }
    .akt-kiri { display: flex; align-items: center; gap: 0.75rem; min-width: 0; }
    .akt-ikon {
        width: 36px; height: 36px; border-radius: 10px; display: flex; align-items: center;
        justify-content: center; font-size: 1rem; flex-shrink: 0;
    }
    .akt-ikon.masuk { background: rgba(22, 163, 74, 0.15); color: var(--hijau); }
    .akt-ikon.keluar { background: rgba(220, 38, 38, 0.13); color: var(--merah); }
    .akt-judul { font-weight: 600; font-size: 0.92rem; }
    .akt-sub { font-size: 0.78rem; opacity: 0.65; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; max-width: 380px; }
    .akt-nominal { font-weight: 700; white-space: nowrap; }
    .akt-nominal.masuk { color: var(--hijau); }
    .akt-nominal.keluar { color: var(--merah); }

    /* ---------- Bar anggaran ---------- */
    .anggaran-item { margin-bottom: 1.15rem; }
    .anggaran-atas { display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 6px; gap: 0.5rem; }
    .anggaran-nama { font-weight: 700; }
    .lencana {
        font-size: 0.74rem; font-weight: 700; padding: 2px 10px; border-radius: 999px; color: #fff; white-space: nowrap;
    }
    .bar-latar { background: var(--garis); border-radius: 999px; height: 10px; overflow: hidden; }
    .bar-isi { height: 100%; border-radius: 999px; }
    .anggaran-bawah { display: flex; justify-content: space-between; font-size: 0.82rem; opacity: 0.75; margin-top: 6px; flex-wrap: wrap; gap: 0.3rem; }

    /* ---------- Panduan langkah ---------- */
    .langkah-no {
        display: inline-flex; width: 30px; height: 30px; border-radius: 50%; background: var(--teal);
        color: #fff; font-weight: 800; align-items: center; justify-content: center; margin-bottom: 0.4rem;
    }

    /* ---------- Sidebar: lebar tetap di layar lebar, teks menu tidak turun baris ---------- */
    @media (min-width: 992px) {
        section[data-testid="stSidebar"] { min-width: 300px !important; width: 300px !important; }
    }
    section[data-testid="stSidebar"] div[data-testid="stVerticalBlockBorderWrapper"] { padding: 0.35rem; }
    section[data-testid="stSidebar"] div[data-testid="stVerticalBlockBorderWrapper"] button p {
        white-space: nowrap; font-size: 0.88rem !important; overflow: hidden; text-overflow: ellipsis;
    }
    section[data-testid="stSidebar"] div[data-testid="stVerticalBlockBorderWrapper"] button {
        padding: 0.45rem 0.6rem !important; justify-content: flex-start !important;
    }
    </style>
"""

# Warna lencana/bar untuk tiap status anggaran (hasil cek_anggaran)
WARNA_STATUS = {"aman": "#16a34a", "hampir habis": "#d97706", "terlampaui": "#dc2626", "belum diatur": "#6b7280"}

# Ikon SVG inline untuk bagian HTML (judul halaman dan logo); tombol memakai ikon Material Streamlit
SVG_IKON = {
    "Dashboard & Rekap": '<rect x="3" y="3" width="7" height="9" rx="1"/><rect x="14" y="3" width="7" height="5" rx="1"/><rect x="14" y="12" width="7" height="9" rx="1"/><rect x="3" y="16" width="7" height="5" rx="1"/>',
    "Catat Transaksi": '<circle cx="12" cy="12" r="10"/><path d="M8 12h8M12 8v8"/>',
    "Riwayat Transaksi": '<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M9 8h6M9 12h6M9 16h4"/>',
    "Target Anggaran": '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
    "Saran Harian": '<rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>',
    "Kelola Kategori": '<path d="M20.6 13.4l-7.2 7.2a2 2 0 0 1-2.8 0L2 12V2h10l8.6 8.6a2 2 0 0 1 0 2.8z"/><circle cx="7" cy="7" r="1.5"/>',
    "Rata": '<path d="M3 3v18h18"/><path d="M7 15l4-4 3 3 5-6"/>',
    "Masuk": '<path d="M17 7L7 17M7 8v9h9"/>',
    "Keluar": '<path d="M7 17L17 7M8 7h9v9"/>',
    "Logo": '<rect x="2" y="6" width="20" height="14" rx="3"/><path d="M2 10h20"/><circle cx="17" cy="15" r="1.2"/>',
}


def svg_ikon(nama, ukuran=26):
    """Mengembalikan tag <svg> inline untuk ikon bernama (kosong jika tidak ada)."""
    isi = SVG_IKON.get(nama, "")
    return (
        f'<svg class="ikon" width="{ukuran}" height="{ukuran}" viewBox="0 0 24 24" fill="none" '
        f'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" '
        f'aria-hidden="true">{isi}</svg>'
    )


def kartu_metrik(label, nilai, ikon, warna, sub="", warnai_nilai=False):
    """Kartu angka ringkas dengan ikon berwarna (pengganti st.metric yang terlalu besar dan polos)."""
    gaya = f' style="color:{warna}"' if warnai_nilai else ""
    sub_html = f'<div class="metrik-sub">{escape(sub)}</div>' if sub else ""
    return (
        f'<div class="metrik" style="--wm:{warna};--wm-bg:{warna}1f;">'
        f'<div class="metrik-ikon">{svg_ikon(ikon, 22)}</div>'
        f'<div class="metrik-isi"><div class="metrik-label">{escape(label)}</div>'
        f'<div class="metrik-nilai"{gaya}>{escape(nilai)}</div>{sub_html}</div></div>'
    )


def html_aktivitas(daftar):
    """Membuat daftar aktivitas transaksi (HTML) dengan ikon dan warna nominal."""
    if not daftar:
        return "<div class='akt-sub'>Belum ada catatan transaksi.</div>"
    potongan = []
    for t in daftar:
        masuk = t.jenis == "Pemasukan"
        kelas = "masuk" if masuk else "keluar"
        tanda = "+" if masuk else "-"
        ket = escape(t.keterangan) if t.keterangan else "Tanpa keterangan"
        potongan.append(
            f"""<div class="aktivitas">
                <div class="akt-kiri">
                    <div class="akt-ikon {kelas}">{svg_ikon('Masuk' if masuk else 'Keluar', 20)}</div>
                    <div style="min-width:0">
                        <div class="akt-judul">{escape(t.kategori)}</div>
                        <div class="akt-sub">{t.tanggal.strftime('%d %b %Y')} • {ket}</div>
                    </div>
                </div>
                <div class="akt-nominal {kelas}">{tanda}{format_rupiah(t.nominal)}</div>
            </div>"""
        )
    return "".join(potongan)


def html_bar_anggaran(nama, terpakai, batas):
    """Membuat bar anggaran berwarna sesuai status (aman / hampir habis / terlampaui)."""
    status, persen = cek_anggaran(terpakai, batas)
    warna = WARNA_STATUS[status]
    sisa = batas - terpakai
    teks_sisa = f"Sisa {format_rupiah(sisa)}" if sisa >= 0 else f"Lebih {format_rupiah(-sisa)}"
    return f"""
    <div class="anggaran-item">
        <div class="anggaran-atas">
            <span class="anggaran-nama">{escape(nama)}</span>
            <span class="lencana" style="background:{warna}">{status.capitalize()} • {persen:.0f}%</span>
        </div>
        <div class="bar-latar"><div class="bar-isi" style="width:{min(persen, 100):.0f}%; background:{warna}"></div></div>
        <div class="anggaran-bawah">
            <span>Terpakai {format_rupiah(terpakai)} dari {format_rupiah(batas)}</span>
            <span><b>{teks_sisa}</b></span>
        </div>
    </div>"""