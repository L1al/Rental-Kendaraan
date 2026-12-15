from models.sewa import Sewa


class SewaController:
    def __init__(
        self,
        repo_sewa,
        repo_reservasi,
        repo_kendaraan,
        view,
        repo_pelanggan=None,
    ):
        self.repo_sewa = repo_sewa
        self.repo_reservasi = repo_reservasi
        self.repo_kendaraan = repo_kendaraan
        self.repo_pelanggan = repo_pelanggan
        self.view = view

    @staticmethod
    def _bersihkan_teks(nilai):
        return nilai.strip() if isinstance(nilai, str) else ""

    def mulai_sewa_dari_reservasi(self, id_sewa, id_reservasi):
        try:
            id_sewa_bersih = self._bersihkan_teks(id_sewa)
            id_res_bersih = self._bersihkan_teks(id_reservasi)

            reservasi = self.repo_reservasi.cari(id_res_bersih)
            sewa = Sewa(id_sewa_bersih, reservasi)

            if hasattr(sewa, "kendaraan") and sewa.kendaraan is not None:
                sewa.kendaraan.ubah_status("disewa")
                self.repo_kendaraan.ubah(sewa.kendaraan)

            self.repo_sewa.tambah(sewa)
            self.view.tampilkan_pesan(
                f"Sewa {id_sewa_bersih} berhasil dimulai"
            )
            if hasattr(self.view, "tampilkan_sewa"):
                self.view.tampilkan_sewa(sewa)
        except ValueError as e:
            self.view.tampilkan_pesan(f"Gagal: {e}")

    def hitung_total_sewa(self, id_sewa):
        try:
            sewa = self.repo_sewa.cari(self._bersihkan_teks(id_sewa))
            total = sewa.hitung_total()
            pesan = f"Total biaya sewa {sewa.id_sewa if hasattr(sewa, 'id_sewa') else id_sewa}: Rp{total:,.0f}".replace(
                ",", "."
            )
            self.view.tampilkan_pesan(pesan)
            return total
        except ValueError as e:
            self.view.tampilkan_pesan(f"Gagal: {e}")
            return None

    def selesaikan_sewa(self, id_sewa, status_kendaraan_akhir="tersedia"):
        try:
            id_sewa_bersih = self._bersihkan_teks(id_sewa)
            sewa = self.repo_sewa.cari(id_sewa_bersih)

            if hasattr(sewa, "selesaikan"):
                sewa.selesaikan()
            elif hasattr(sewa, "status"):
                sewa.status = "selesai"

            if hasattr(sewa, "kendaraan") and sewa.kendaraan is not None:
                sewa.kendaraan.ubah_status(status_kendaraan_akhir)
                self.repo_kendaraan.ubah(sewa.kendaraan)

            if hasattr(self.repo_sewa, "ubah"):
                self.repo_sewa.ubah(sewa)

            self.view.tampilkan_pesan(
                f"Sewa {id_sewa_bersih} berhasil diselesaikan"
            )
            if hasattr(self.view, "tampilkan_sewa"):
                self.view.tampilkan_sewa(sewa)
        except ValueError as e:
            self.view.tampilkan_pesan(f"Gagal: {e}")

    def lihat_semua_sewa(self):
        try:
            daftar = self.repo_sewa.semua()
            if hasattr(self.view, "tampilkan_daftar_sewa"):
                self.view.tampilkan_daftar_sewa(daftar)
            return daftar
        except ValueError as e:
            self.view.tampilkan_pesan(f"Gagal: {e}")
            return []
