from datetime import date, datetime
from flask import render_template, request
from views.base_view import BaseView


def _filter_rupiah(nilai) -> str:
    try:
        angka = int(round(float(nilai)))
    except (TypeError, ValueError):
        angka = 0
    return "Rp" + f"{angka:,}".replace(",", ".")


def _filter_tanggal(nilai) -> str:
    if not nilai:
        return "-"
    if isinstance(nilai, datetime):
        tgl = nilai.date()
    elif isinstance(nilai, date):
        tgl = nilai
    elif isinstance(nilai, str):
        teks = nilai.strip()[:10]
        if not teks:
            return "-"
        try:
            tgl = date.fromisoformat(teks)
        except ValueError:
            return nilai
    else:
        return str(nilai)

    bulan_id = {
        1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr", 5: "Mei", 6: "Jun",
        7: "Jul", 8: "Agu", 9: "Sep", 10: "Okt", 11: "Nov", 12: "Des",
    }
    return f"{tgl.day:02d} {bulan_id[tgl.month]} {tgl.year}"


class WebView(BaseView):
    def __init__(self, app=None):
        self.pesan: str | None = None
        self.level: str = "success"
        self.konteks: dict = {
            "daftar_kendaraan": [],
            "reservasi": None,
            "daftar_reservasi": [],
            "daftar_pelanggan": [],
            "daftar_sewa": [],
            "daftar_pembayaran": [],
            "struk": None,
            "daftar_denda": [],
            "daftar_perawatan": [],
            "laporan": {},
        }
        if app is not None:
            self.init_app(app)

    def init_app(self, app) -> None:
        app.jinja_env.filters["rupiah"] = _filter_rupiah
        app.jinja_env.filters["tanggal"] = _filter_tanggal

    def tampilkan_pesan(self, pesan: str) -> None:
        teks = str(pesan)
        self.pesan = teks
        self.level = "danger" if teks.startswith("Gagal:") else "success"

    def minta_input(self, label: str):
        if label in request.form:
            return request.form.get(label)
        if label in request.args:
            return request.args.get(label)
        return None

    def tampilkan_daftar_kendaraan(self, daftar: list) -> None:
        self.konteks["daftar_kendaraan"] = daftar or []

    def tampilkan_reservasi(self, reservasi) -> None:
        self.konteks["reservasi"] = reservasi

    def tampilkan_daftar_pelanggan(self, daftar: list) -> None:
        self.konteks["daftar_pelanggan"] = daftar or []

    def tampilkan_daftar_reservasi(self, daftar: list) -> None:
        self.konteks["daftar_reservasi"] = daftar or []

    def tampilkan_daftar_sewa(self, daftar: list) -> None:
        self.konteks["daftar_sewa"] = daftar or []

    def tampilkan_daftar_pembayaran(self, daftar: list) -> None:
        self.konteks["daftar_pembayaran"] = daftar or []

    def tampilkan_struk(self, teks: str) -> None:
        self.konteks["struk"] = teks

    def tampilkan_daftar_denda(self, daftar: list) -> None:
        self.konteks["daftar_denda"] = daftar or []

    def tampilkan_daftar_perawatan(self, daftar: list) -> None:
        self.konteks["daftar_perawatan"] = daftar or []

    def tampilkan_laporan(self, data: dict) -> None:
        self.konteks["laporan"] = data or {}

    def render(self, nama_template: str):
        payload = dict(self.konteks)
        payload["pesan"] = self.pesan
        payload["level"] = self.level
        return render_template(nama_template, **payload)
