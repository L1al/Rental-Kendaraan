import os
from flask import Flask, flash, redirect, render_template_string, request, url_for
from jinja2 import TemplateNotFound

from controllers import (
    KendaraanController,
    LaporanController,
    PelangganController,
    PembayaranController,
    PerawatanController,
    ReservasiController,
    SewaController,
)
from models.repository import (
    DendaRepository,
    KendaraanRepository,
    PelangganRepository,
    PembayaranRepository,
    PerawatanRepository,
    ReservasiRepository,
    SewaRepository,
)
from models.Sql_repository import (
    SQLiteDendaRepository,
    SQLiteKendaraanRepository,
    SQLitePelangganRepository,
    SQLitePembayaranRepository,
    SQLitePerawatanRepository,
    SQLiteReservasiRepository,
    SQLiteSewaRepository,
    seed_data_awal,
)
from views.web_view import WebView, format_rupiah, format_tanggal_web


def buat_repositori(gunakan_sqlite=True, db_path="rental_kendaraan.db"):
    """Menyiapkan seluruh repository sesuai mode penyimpanan (SQLite atau in-memory)."""
    if not gunakan_sqlite:
        repo_pelanggan = PelangganRepository()
        repo_kendaraan = KendaraanRepository()
        repo_reservasi = ReservasiRepository()
        repo_sewa = SewaRepository(pelanggan_repo=repo_pelanggan)
        repo_pembayaran = PembayaranRepository()
        repo_denda = DendaRepository()
        repo_perawatan = PerawatanRepository()
        return {
            "kendaraan": repo_kendaraan,
            "pelanggan": repo_pelanggan,
            "reservasi": repo_reservasi,
            "sewa": repo_sewa,
            "pembayaran": repo_pembayaran,
            "denda": repo_denda,
            "perawatan": repo_perawatan,
        }

    repo_pelanggan = SQLitePelangganRepository(db_path=db_path)
    repo_kendaraan = SQLiteKendaraanRepository(db_path=db_path)
    repo_reservasi = SQLiteReservasiRepository(
        db_path=db_path,
        pelanggan_repo=repo_pelanggan,
        kendaraan_repo=repo_kendaraan,
    )
    repo_sewa = SQLiteSewaRepository(
        db_path=db_path,
        reservasi_repo=repo_reservasi,
        pelanggan_repo=repo_pelanggan,
    )
    repo_pembayaran = SQLitePembayaranRepository(db_path=db_path)
    repo_denda = SQLiteDendaRepository(db_path=db_path)
    repo_perawatan = SQLitePerawatanRepository(db_path=db_path)

    seed_data_awal(repo_kendaraan, repo_pelanggan)

    return {
        "kendaraan": repo_kendaraan,
        "pelanggan": repo_pelanggan,
        "reservasi": repo_reservasi,
        "sewa": repo_sewa,
        "pembayaran": repo_pembayaran,
        "denda": repo_denda,
        "perawatan": repo_perawatan,
    }


def create_app(gunakan_sqlite=True, db_path="rental_kendaraan.db"):
    """Merakit instance Flask, View, Repository, Controller, dan seluruh route kontrak."""
    app = Flask(
        __name__,
        template_folder="views/templates",
        static_folder="views/static",
    )
    app.secret_key = os.environ.get("SECRET_KEY", "kunci-rahasia-rental-kelompok5")
    app.jinja_env.filters["rupiah"] = format_rupiah
    app.jinja_env.filters["tanggal"] = format_tanggal_web

    view = WebView()
    repos = buat_repositori(gunakan_sqlite=gunakan_sqlite, db_path=db_path)

    kc = KendaraanController(repos["kendaraan"], view)
    pc = PelangganController(repos["pelanggan"], view)
    rc = ReservasiController(
        repos["reservasi"], repos["pelanggan"], repos["kendaraan"], view
    )
    sc = SewaController(
        repos["sewa"], repos["reservasi"], repos["kendaraan"], repos["denda"], view
    )
    byc = PembayaranController(repos["sewa"], repos["pembayaran"], view)
    prc = PerawatanController(repos["perawatan"], repos["kendaraan"], view)
    lc = LaporanController(
        repos["sewa"], repos["denda"], repos["kendaraan"], repos["pelanggan"], view
    )

    def _flash_dari_view():
        if view.pesan:
            kategori = view.level if view.level in ("success", "danger") else "success"
            flash(view.pesan, kategori)
            view.pesan = None
            view.level = None

    def _render_aman(template_utama, template_fallback=None, html_fallback=None):
        try:
            return view.render(template_utama)
        except TemplateNotFound:
            if template_fallback:
                try:
                    return view.render(template_fallback)
                except TemplateNotFound:
                    pass
            if html_fallback:
                payload = dict(view.konteks)
                payload["pesan"] = view.pesan
                payload["level"] = view.level
                return render_template_string(html_fallback, **payload)
            raise

    @app.get("/")
    def dashboard():
        lc.ringkasan()
        return _render_aman("dashboard.html", template_fallback="laporan.html")

    @app.get("/laporan")
    def laporan():
        lc.ringkasan()
        lc.lihat_denda()
        return _render_aman("laporan.html")

    @app.get("/kendaraan")
    def daftar_kendaraan():
        jenis = request.args.get("jenis", "").strip()
        tersedia = request.args.get("tersedia", "").strip()
        if tersedia == "1":
            kc.cari_tersedia(jenis if jenis else None)
        else:
            daftar = kc.lihat_kendaraan()
            if jenis:
                hasil = [k for k in daftar if str(k.jenis).lower() == jenis.lower()]
                view.tampilkan_daftar_kendaraan(hasil)
        return _render_aman("kendaraan.html")

    @app.post("/kendaraan/tambah")
    def tambah_kendaraan():
        kc.tambah_dari_form(request.form.to_dict())
        _flash_dari_view()
        return redirect(url_for("daftar_kendaraan"))

    @app.post("/kendaraan/<id_kendaraan>/ubah")
    def ubah_kendaraan(id_kendaraan):
        kc.ubah_kendaraan(id_kendaraan, request.form.to_dict())
        _flash_dari_view()
        return redirect(url_for("daftar_kendaraan"))

    @app.post("/kendaraan/<id_kendaraan>/hapus")
    def hapus_kendaraan(id_kendaraan):
        kc.hapus_kendaraan(id_kendaraan)
        _flash_dari_view()
        return redirect(url_for("daftar_kendaraan"))

    @app.get("/pelanggan")
    def daftar_pelanggan():
        pc.lihat_pelanggan()
        return _render_aman("pelanggan.html")

    @app.post("/pelanggan/daftar")
    def daftar_pelanggan_post():
        pc.daftar(request.form.to_dict())
        _flash_dari_view()
        return redirect(url_for("daftar_pelanggan"))

    @app.get("/pelanggan/<id_pelanggan>/riwayat")
    def riwayat_pelanggan(id_pelanggan):
        sc.riwayat_pelanggan(id_pelanggan)
        _flash_dari_view()
        return _render_aman("sewa.html")

    @app.get("/reservasi")
    def daftar_reservasi():
        pc.lihat_pelanggan()
        kc.lihat_kendaraan()
        rc.lihat_reservasi()
        return _render_aman("reservasi.html")

    @app.post("/reservasi/buat")
    def buat_reservasi():
        form = request.form
        rc.buat_reservasi(
            id_reservasi=form.get("id_reservasi", ""),
            id_pelanggan=form.get("id_pelanggan", ""),
            id_kendaraan=form.get("id_kendaraan", ""),
            tgl_mulai=form.get("tgl_mulai", ""),
            tgl_selesai=form.get("tgl_selesai", ""),
        )
        _flash_dari_view()
        return redirect(url_for("daftar_reservasi"))

    @app.post("/reservasi/<id_reservasi>/batal")
    def batalkan_reservasi(id_reservasi):
        rc.batalkan_reservasi(id_reservasi)
        _flash_dari_view()
        return redirect(url_for("daftar_reservasi"))

    @app.get("/sewa")
    def daftar_sewa():
        rc.lihat_reservasi()
        sc.lihat_sewa()
        return _render_aman("sewa.html")

    @app.post("/sewa/proses")
    def proses_sewa():
        form = request.form
        sc.proses_sewa(
            id_reservasi=form.get("id_reservasi", ""),
            pegawai_nama=form.get("pegawai_nama", ""),
            tgl_ambil=form.get("tgl_ambil") or None,
        )
        _flash_dari_view()
        return redirect(url_for("daftar_sewa"))

    @app.post("/sewa/<id_sewa>/kembali")
    def proses_pengembalian(id_sewa):
        tgl_kembali = request.form.get("tgl_kembali") or None
        sc.proses_pengembalian(id_sewa=id_sewa, tgl_kembali=tgl_kembali)
        _flash_dari_view()
        return redirect(url_for("daftar_sewa"))

    @app.get("/pembayaran")
    def daftar_pembayaran():
        byc.lihat_pembayaran()
        return _render_aman("pembayaran.html")

    @app.post("/pembayaran/bayar")
    def bayar_sewa():
        form = request.form
        pembayaran = byc.bayar(
            id_sewa=form.get("id_sewa", ""),
            jumlah=form.get("jumlah", ""),
            metode=form.get("metode", ""),
            tgl_bayar=form.get("tgl_bayar") or None,
        )
        _flash_dari_view()
        if pembayaran is not None:
            return redirect(url_for("cetak_struk", id_bayar=pembayaran.id))
        return redirect(url_for("daftar_pembayaran"))

    @app.get("/pembayaran/<id_bayar>/struk")
    def cetak_struk(id_bayar):
        byc.cetak_struk(id_bayar)
        _flash_dari_view()
        return _render_aman("struk.html")

    @app.get("/perawatan")
    def daftar_perawatan():
        prc.lihat_perawatan()
        return _render_aman("perawatan.html")

    @app.post("/perawatan/catat")
    def catat_perawatan():
        form = request.form
        prc.catat(
            id_kendaraan=form.get("id_kendaraan", ""),
            tanggal=form.get("tanggal", ""),
            jenis=form.get("jenis", ""),
            biaya=form.get("biaya", ""),
        )
        _flash_dari_view()
        return redirect(url_for("daftar_perawatan"))

    @app.post("/perawatan/<id_kendaraan>/selesai")
    def selesai_perawatan(id_kendaraan):
        prc.selesai_perawatan(id_kendaraan)
        _flash_dari_view()
        return redirect(url_for("daftar_perawatan"))

    return app


if __name__ == "__main__":
    flask_app = create_app(gunakan_sqlite=True)
    flask_app.run(debug=True)

