from controllers.base_controller import BaseController


class LaporanController(BaseController):
    """Menyajikan ringkasan laporan sistem dan daftar denda."""

    def __init__(
        self, repo_sewa, repo_denda, repo_kendaraan, repo_pelanggan, view
    ):
        super().__init__(view)
        self.repo_sewa = repo_sewa
        self.repo_denda = repo_denda
        self.repo_kendaraan = repo_kendaraan
        self.repo_pelanggan = repo_pelanggan

    def ringkasan(self):
        try:
            data = dict(self.repo_sewa.ringkasan())
            semua_kendaraan = self.repo_kendaraan.semua()
            data["jumlah_kendaraan"] = len(semua_kendaraan)
            data["kendaraan_tersedia"] = len(self.repo_kendaraan.cari_tersedia())
            data["jumlah_pelanggan"] = len(self.repo_pelanggan.semua())
            self.view.tampilkan_laporan(data)
            return data
        except ValueError as e:
            self._pesan_gagal(e)
            return {}

    def lihat_denda(self):
        try:
            daftar = self.repo_denda.semua()
            self.view.tampilkan_daftar_denda(daftar)
            return daftar
        except ValueError as e:
            self._pesan_gagal(e)
            return []
