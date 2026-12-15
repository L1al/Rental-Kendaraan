class KendaraanController:
    """Mengatur alur CRUD kendaraan. Repository dan View diberikan lewat constructor."""

    def __init__(self, repo, view):
        self.repo = repo
        self.view = view

    def tambah_kendaraan(self, kendaraan):
        try:
            self.repo.tambah(kendaraan)
            pesan = f"Berhasil menambah {kendaraan.jenis} {kendaraan.plat_nomor}"
        except ValueError as e:
            pesan = f"Gagal: {e}"
        self.view.tampilkan_pesan(pesan)

    def lihat_kendaraan(self):
        self.view.tampilkan_daftar_kendaraan(self.repo.semua())

    def cari_tersedia(self, jenis=None):
        self.view.tampilkan_daftar_kendaraan(self.repo.cari_tersedia(jenis))

    def hapus_kendaraan(self, id_kendaraan):
        try:
            self.repo.hapus(id_kendaraan)
            pesan = f"Kendaraan {id_kendaraan} berhasil dihapus"
        except ValueError as e:
            pesan = f"Gagal: {e}"
        self.view.tampilkan_pesan(pesan)

    def hitung_tarif(self, id_kendaraan, jumlah_hari):
        try:
            k = self.repo.cari(id_kendaraan)
            total = k.hitung_tarif(jumlah_hari)
            pesan = f"Tarif {k.jenis} {k.merek} selama {jumlah_hari} hari = Rp{total:,.0f}".replace(",", ".")
        except ValueError as e:
            pesan = f"Gagal: {e}"
        self.view.tampilkan_pesan(pesan)
