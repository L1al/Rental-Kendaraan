from controllers.base_controller import BaseController
from models.pelanggan import Pelanggan


class PelangganController(BaseController):
    """Mengatur pendaftaran dan daftar Pelanggan."""

    def __init__(self, repo, view):
        super().__init__(view)
        self.repo = repo

    def daftar(self, data: dict):
        try:
            if not isinstance(data, dict):
                raise ValueError("Data pelanggan tidak valid")

            id_input = self._bersihkan_teks(data.get("id_pelanggan", ""))
            id_pelanggan = (
                id_input if id_input else self._generate_id_otomatis(self.repo, "P")
            )
            nama = self._bersihkan_teks(data.get("nama", ""))
            alamat = self._bersihkan_teks(data.get("alamat", ""))
            no_telepon = self._bersihkan_teks(data.get("no_telepon", ""))
            no_sim = self._bersihkan_teks(data.get("no_sim", ""))

            pelanggan = Pelanggan(
                id_pelanggan=id_pelanggan,
                nama=nama,
                alamat=alamat,
                no_telepon=no_telepon,
                no_sim=no_sim,
            )
            self.repo.tambah(pelanggan)
            self._pesan_sukses(f"Pelanggan {pelanggan.nama} berhasil didaftarkan")
            return pelanggan
        except ValueError as e:
            self._pesan_gagal(e)
            return None

    def lihat_pelanggan(self):
        try:
            daftar = self.repo.semua()
            self.view.tampilkan_daftar_pelanggan(daftar)
            return daftar
        except ValueError as e:
            self._pesan_gagal(e)
            return []
