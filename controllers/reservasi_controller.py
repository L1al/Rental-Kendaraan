from datetime import date, datetime

from models.reservasi import Reservasi


class ReservasiController:
    def __init__(self, repo_reservasi, repo_pelanggan, repo_kendaraan, view):
        self.repo_reservasi = repo_reservasi
        self.repo_pelanggan = repo_pelanggan
        self.repo_kendaraan = repo_kendaraan
        self.view = view

    @staticmethod
    def _parse_tanggal(nilai, nama_field):
        if isinstance(nilai, datetime):
            return nilai.date()
        if isinstance(nilai, date):
            return nilai
        if isinstance(nilai, str):
            teks = nilai.strip()
            if not teks:
                raise ValueError(f"{nama_field} wajib diisi")
            try:
                return date.fromisoformat(teks)
            except ValueError as exc:
                raise ValueError(
                    f"Format {nama_field} tidak valid ('{teks}'), gunakan YYYY-MM-DD"
                ) from exc
        raise ValueError(f"Tipe {nama_field} tidak valid")

    def buat_reservasi(
        self, id_reservasi, id_pelanggan, id_kendaraan, tgl_mulai, tgl_selesai
    ):
        try:
            tgl_mulai_obj = self._parse_tanggal(tgl_mulai, "Tanggal mulai")
            tgl_selesai_obj = self._parse_tanggal(tgl_selesai, "Tanggal selesai")

            pelanggan = self.repo_pelanggan.cari(id_pelanggan)
            kendaraan = self.repo_kendaraan.cari(id_kendaraan)
            reservasi = Reservasi(
                id_reservasi,
                pelanggan,
                kendaraan,
                tgl_mulai_obj,
                tgl_selesai_obj,
            )
            self.repo_reservasi.tambah(reservasi)
            self.view.tampilkan_pesan("Reservasi berhasil dibuat")
            self.view.tampilkan_reservasi(reservasi)
        except ValueError as e:
            self.view.tampilkan_pesan(f"Gagal: {e}")

    def batalkan_reservasi(self, id_reservasi):
        try:
            reservasi = self.repo_reservasi.cari(id_reservasi)
            reservasi.batalkan()
            self.repo_reservasi.ubah(reservasi)
            self.view.tampilkan_pesan(f"Reservasi {id_reservasi} dibatalkan")
        except ValueError as e:
            self.view.tampilkan_pesan(f"Gagal: {e}")
