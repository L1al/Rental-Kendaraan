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
from views.web_view import WebView


def buat_repositori(gunakan_sqlite=True, db_path="rental_kendaraan.db"):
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
    app = Flask(__name__)
    app.secret_key = os.environ.get("SECRET_KEY", "kunci-rahasia-rental-kelompok5")

    view = WebView(app)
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
            flash(view.pesan, view.level if view.level in ("success", "danger") else "success")
            view.pesan = None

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
        return _render_aman(
            "dashboard.html",
            template_fallback="laporan.html",
            html_fallback="""
            {% extends "base.html" %}
            {% block title %}Dashboard - Sistem Rental Kendaraan{% endblock %}
            {% block content %}
            {% set lap = laporan or {} %}
            <div class="page-header"><h1>Dashboard Sistem Rental Kendaraan</h1></div>
            <div class="grid-cards">
              <div class="card"><div class="stat-label">Total Kendaraan</div><div class="stat-value">{{ lap.get('jumlah_kendaraan', 0) }}</div></div>
              <div class="card"><div class="stat-label">Kendaraan Tersedia</div><div class="stat-value">{{ lap.get('kendaraan_tersedia', 0) }}</div></div>
              <div class="card"><div class="stat-label">Jumlah Pelanggan</div><div class="stat-value">{{ lap.get('jumlah_pelanggan', 0) }}</div></div>
              <div class="card"><div class="stat-label">Total Pendapatan</div><div class="stat-value">{{ lap.get('total_pendapatan', 0) | rupiah }}</div></div>
            </div>
            {% endblock %}
            """,
        )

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
        return _render_aman(
            "pelanggan.html",
            html_fallback="""
            {% extends "base.html" %}
            {% block title %}Data Pelanggan - Sistem Rental Kendaraan{% endblock %}
            {% block content %}
            <div class="page-header"><h1>Manajemen Pelanggan</h1></div>
            <div class="card">
              <h2>Daftar Pelanggan Baru</h2>
              <form action="/pelanggan/daftar" method="POST">
                <div class="form-grid">
                  <div class="form-group"><label>ID Pelanggan (Opsional)</label><input type="text" name="id_pelanggan" placeholder="P01" /></div>
                  <div class="form-group"><label>Nama *</label><input type="text" name="nama" required /></div>
                  <div class="form-group"><label>Alamat *</label><input type="text" name="alamat" required /></div>
                  <div class="form-group"><label>No. Telepon *</label><input type="text" name="no_telepon" required /></div>
                  <div class="form-group"><label>No. SIM *</label><input type="text" name="no_sim" required /></div>
                </div>
                <div class="mt-1"><button type="submit" class="btn btn-primary">Simpan Pelanggan</button></div>
              </form>
            </div>
            <div class="card">
              <h2>Daftar Pelanggan</h2>
              <div class="table-wrap">
                <table>
                  <thead><tr><th>ID</th><th>Nama</th><th>Alamat</th><th>Telepon</th><th>No. SIM</th><th>Riwayat</th></tr></thead>
                  <tbody>
                    {% for p in daftar_pelanggan or [] %}
                    <tr>
                      <td>{{ p.id }}</td><td>{{ p.nama }}</td><td>{{ p.alamat }}</td><td>{{ p.no_telepon }}</td><td>{{ p.no_sim }}</td>
                      <td><a href="/pelanggan/{{ p.id }}/riwayat" class="btn btn-secondary btn-sm">Riwayat</a></td>
                    </tr>
                    {% else %}
                    <tr><td colspan="6" class="text-muted">Belum ada data pelanggan.</td></tr>
                    {% endfor %}
                  </tbody>
                </table>
              </div>
            </div>
            {% endblock %}
            """,
        )

    @app.post("/pelanggan/daftar")
    def daftar_pelanggan_post():
        pc.daftar(request.form.to_dict())
        _flash_dari_view()
        return redirect(url_for("daftar_pelanggan"))

    @app.get("/pelanggan/<id_pelanggan>/riwayat")
    def riwayat_pelanggan(id_pelanggan):
        sc.riwayat_pelanggan(id_pelanggan)
        return _render_aman("sewa.html")

    @app.get("/reservasi")
    def daftar_reservasi():
        rc.lihat_reservasi()
        view.tampilkan_daftar_pelanggan(repos["pelanggan"].semua())
        view.tampilkan_daftar_kendaraan(repos["kendaraan"].semua())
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
        sc.lihat_sewa()
        view.tampilkan_daftar_reservasi(repos["reservasi"].semua())
        return _render_aman("sewa.html")

    @app.post("/sewa/proses")
    def proses_sewa():
        form = request.form
        sc.proses_sewa(
            id_reservasi=form.get
