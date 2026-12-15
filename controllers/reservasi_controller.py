from controllers.base_controller import BaseController, format_rupiah
from models.reservasi import Reservasi


class ReservasiController(BaseController):
    """Mengatur pembuatan, pembatalan, dan daftar Reservasi."""

    def __init__(self, repo_reservasi, repo_pelanggan, repo_kendaraan, view):
        super().__init__(view)
        self.repo_reservasi = repo_reservasi
        self.repo_pelanggan = repo_pelanggan
        self.repo_kendaraan = repo_kendaraan

    def buat_reservasi(
        self, id_reservasi, id_pelanggan, id_kendaraan, tgl_mulai, tgl_selesai
    ):
        try:
            id_input = self._bersihkan_teks(id_reservasi)
            id_res = (
                id_input
                if id_input
                else self._generate_id_otomatis(self.repo_reservasi, "R")
            )
            id_pel = self._bersihkan_teks(id_pelanggan)
            id_kend = self._bersihkan_teks(id_kendaraan)
            tanggal_mulai = self._parse_tanggal(tgl_mulai)
            tanggal_selesai = self._parse_tanggal(tgl_selesai)

            pelanggan = self.repo_pelanggan.cari(id_pel)
            kendaraan = self.repo_kendaraan.cari(id_kend)

            reservasi = Reservasi(
                id_reservasi=id_res,
                pelanggan=pelanggan,
                kendaraan=kendaraan,
                tgl_mulai=tanggal_mulai,
                tgl_selesai=tanggal_selesai,
            )
            self.repo_reservasi.tambah(reservasi)
            if hasattr(self.repo_pelanggan, "ubah"):
                self.repo_pelanggan.ubah(pelanggan)

            estimasi_rp = format_rupiah(reservasi.estimasi_biaya())
            self._pesan_sukses(
                f"Reservasi berhasil dibuat. Estimasi {estimasi_rp}"
            )
            self.view.tampilkan_reservasi(reservasi)
            return reservasi
        except ValueError as e:
            self._pesan_gagal(e)
            return None

    def lihat_reservasi(self):
        try:
            daftar = self.repo_reservasi.semua()
            self.view.tampilkan_daftar_reservasi(daftar)
            return daftar
        except ValueError as e:
            self._pesan_gagal(e)
            return []

    def batalkan_reservasi(self, id_reservasi):
        try:
            id_res = self._bersihkan_teks(id_reservasi)
            reservasi = self.repo_reservasi.cari(id_res)
            reservasi.batalkan()
            self.repo_reservasi.ubah(reservasi)
            self._pesan_sukses(f"Reservasi {reservasi.id} dibatalkan")
            self.view.tampilkan_reservasi(reservasi)
            return reservasi
        except ValueError as e:
            self._pesan_gagal(e)
            return None
