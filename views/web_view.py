from datetime import date, datetime
from flask import render_template, request
from views.base_view import BaseView

BULAN_ID = {
    1: "Jan",
    2: "Feb",
    3: "Mar",
    4: "Apr",
    5: "Mei",
    6: "Jun",
    7: "Jul",
    8: "Agu",
    9: "Sep",
    10: "Okt",
    11: "Nov",
    12: "Des",
}


def format_rupiah(nilai) -> str:
    try:
        angka = int(round(float(nilai)))
    except (TypeError, ValueError):
        angka = 0
    return "Rp" + f"{angka:,}".replace(",", ".")


def format_tanggal_web(nilai) -> str:
    if not nilai:
        return "-"
    obj_tgl = None
    if isinstance(nilai, datetime):
        obj_tgl = nilai.date()
    elif isinstance(nilai, date):
        obj_tgl = nilai
    else:
        teks = str(nilai)[:10]
        try:
            obj_tgl = datetime.strptime(teks, "%Y-%m-%d").date()
        except ValueError:
            return str(nilai)
    nama_bulan = BULAN_ID.get(obj_tgl.month, f"{obj_tgl.month:02d}")
    return f"{obj_tgl.day:02d} {nama_bulan} {obj_tgl.year}"


class WebView(BaseView):
    def __init__(self):
        self.pesan = None
        self.level = None
        self.konteks = {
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

    def tampilkan_pesan(self, pesan: str) -> None:
        teks = str(pesan)
        self.pesan = teks
        self.level = "danger" if teks.startswith("Gagal:") else "success"

    def minta_input(self, label: str):
        return request.form.get(label)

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
        data_render = dict(self.konteks)
        data_render["pesan"] = self.pesan
        data_render["level"] = self.level
        return render_template(nama_template, **data_render)
