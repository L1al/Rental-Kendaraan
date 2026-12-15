from models.reservasi import Reservasi


class ReservasiController:
    def __init__(self, repo_reservasi, repo_pelanggan, repo_kendaraan, view):
        self.repo_reservasi = repo_reservasi
        self.repo_pelanggan = repo_pelanggan
        self.repo_kendaraan = repo_kendaraan
        self.view = view

    def buat_reservasi(self, id_reservasi, id_pelanggan, id_kendaraan, tgl_mulai, tgl_selesai):
        try:
            pelanggan = self.repo_pelanggan.cari(id_pelanggan)
            kendaraan = self.repo_kendaraan.cari(id_kendaraan)
            reservasi = Reservasi(id_reservasi, pelanggan, kendaraan, tgl_mulai, tgl_selesai)
            self.repo_reservasi.tambah(reservasi)
            self.view.tampilkan_pesan("Reservasi berhasil dibuat")
            self.view.tampilkan_reservasi(reservasi)
        except ValueError as e:
            self.view.tampilkan_pesan(f"Gagal: {e}")

    def batalkan_reservasi(self, id_reservasi):
        try:
            self.repo_reservasi.cari(id_reservasi).batalkan()
            self.view.tampilkan_pesan(f"Reservasi {id_reservasi} dibatalkan")
        except ValueError as e:
            self.view.tampilkan_pesan(f"Gagal: {e}")
