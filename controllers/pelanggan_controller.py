from models.pelanggan import Pelanggan


class PelangganController:
    def __init__(self, repo_pelanggan, view):
        self.repo_pelanggan = repo_pelanggan
        self.view = view

    @staticmethod
    def _bersihkan_teks(nilai):
        return nilai.strip() if isinstance(nilai, str) else ""

    def tambah_pelanggan(
        self, id_pelanggan, nama, alamat, no_telepon, no_sim
    ):
        try:
            pelanggan = Pelanggan(
                self._bersihkan_teks(id_pelanggan),
                self._bersihkan_teks(nama),
                self._bersihkan_teks(alamat),
                self._bersihkan_teks(no_telepon),
                self._bersihkan_teks(no_sim),
            )
            self.repo_pelanggan.tambah(pelanggan)
            self.view.tampilkan_pesan(
                f"Berhasil menambah pelanggan {pelanggan.nama}"
            )
            if hasattr(self.view, "tampilkan_pelanggan"):
                self.view.tampilkan_pelanggan(pelanggan)
        except ValueError as e:
            self.view.tampilkan_pesan(f"Gagal: {e}")

    def lihat_semua_pelanggan(self):
        try:
            daftar = self.repo_pelanggan.semua()
            if hasattr(self.view, "tampilkan_daftar_pelanggan"):
                self.view.tampilkan_daftar_pelanggan(daftar)
            return daftar
        except ValueError as e:
            self.view.tampilkan_pesan(f"Gagal: {e}")
            return []

    def cari_pelanggan(self, id_pelanggan):
        try:
            pelanggan = self.repo_pelanggan.cari(
                self._bersihkan_teks(id_pelanggan)
            )
            if hasattr(self.view, "tampilkan_pelanggan"):
                self.view.tampilkan_pelanggan(pelanggan)
            return pelanggan
        except ValueError as e:
            self.view.tampilkan_pesan(f"Gagal: {e}")
            return None

    def ubah_pelanggan(
        self, id_pelanggan, nama, alamat, no_telepon, no_sim
    ):
        try:
            pelanggan = self.repo_pelanggan.cari(
                self._bersihkan_teks(id_pelanggan)
            )
            nama_bersih = self._bersihkan_teks(nama)
            alamat_bersih = self._bersihkan_teks(alamat)
            telepon_bersih = self._bersihkan_teks(no_telepon)
            sim_bersih = self._bersihkan_teks(no_sim)

            # Validasi lewat konstruktor sementara agar aturan validasi Pelanggan tetap terjaga
            Pelanggan(
                pelanggan.id_pelanggan
                if hasattr(pelanggan, "id_pelanggan")
                else self._bersihkan_teks(id_pelanggan),
                nama_bersih,
                alamat_bersih,
                telepon_bersih,
                sim_bersih,
            )

            if hasattr(pelanggan, "nama"):
                pelanggan.nama = nama_bersih
            if hasattr(pelanggan, "alamat"):
                pelanggan.alamat = alamat_bersih
            if hasattr(pelanggan, "no_telepon"):
                pelanggan.no_telepon = telepon_bersih
            if hasattr(pelanggan, "no_sim"):
                pelanggan.no_sim = sim_bersih

            self.repo_pelanggan.ubah(pelanggan)
            self.view.tampilkan_pesan(
                f"Data pelanggan {id_pelanggan} berhasil diperbarui"
            )
            if hasattr(self.view, "tampilkan_pelanggan"):
                self.view.tampilkan_pelanggan(pelanggan)
        except ValueError as e:
            self.view.tampilkan_pesan(f"Gagal: {e}")

    def hapus_pelanggan(self, id_pelanggan):
        try:
            id_bersih = self._bersihkan_teks(id_pelanggan)
            self.repo_pelanggan.cari(id_bersih)
            self.repo_pelanggan.hapus(id_bersih)
            self.view.tampilkan_pesan(
                f"Pelanggan {id_bersih} berhasil dihapus"
            )
        except ValueError as e:
            self.view.tampilkan_pesan(f"Gagal: {e}")
