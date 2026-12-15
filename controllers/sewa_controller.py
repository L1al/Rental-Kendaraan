from controllers.base_controller import BaseController, format_rupiah
from models.sewa import Sewa


class SewaController(BaseController):
    """Mengatur proses sewa, pengembalian kendaraan, daftar sewa, dan riwayat pelanggan."""

    def __init__(
        self, repo_sewa, repo_reservasi, repo_kendaraan, repo_denda, view
    ):
        super().__init__(view)
        self.repo_sewa = repo_sewa
        self.repo_reservasi = repo_reservasi
        self.repo_kendaraan = repo_kendaraan
        self.repo_denda = repo_denda

    def proses_sewa(self, id_reservasi, pegawai_nama, tgl_ambil=None):
        try:
            id_res = self._bersihkan_teks(id_reservasi)
            nama_pegawai = self._bersihkan_teks(pegawai_nama)
            tanggal_ambil = self._parse_tanggal(tgl_ambil, default=None)

            reservasi = self.repo_reservasi.cari(id_res)
            id_sewa = self._generate_id_otomatis(self.repo_sewa, "S")

            sewa = Sewa(
                id_sewa=id_sewa,
                reservasi=reservasi,
                pegawai_nama=nama_pegawai,
                tgl_ambil=tanggal_ambil,
            )
            self.repo_sewa.tambah(sewa)
            self.repo_reservasi.ubah(reservasi)
            self.repo_kendaraan.ubah(sewa.kendaraan)

            total_rp = format_rupiah(sewa.hitung_total())
            self._pesan_sukses(
                f"Sewa {sewa.id} berhasil diproses. Total {total_rp}"
            )
            return sewa
        except ValueError as e:
            self._pesan_gagal(e)
            return None

    def proses_pengembalian(self, id_sewa, tgl_kembali=None):
        try:
            id_s = self._bersihkan_teks(id_sewa)
            tanggal_kembali = self._parse_tanggal(tgl_kembali, default=None)

            sewa = self.repo_sewa.cari(id_s)
            id_denda = self._generate_id_otomatis(self.repo_denda, "D")
            denda = sewa.proses_pengembalian(tanggal_kembali, id_denda)

            self.repo_sewa.ubah(sewa)
            self.repo_kendaraan.ubah(sewa.kendaraan)
            if denda is not None and self.repo_denda is not None:
                if hasattr(self.repo_denda, "simpan_dengan_sewa"):
                    self.repo_denda.simpan_dengan_sewa(denda, sewa.id)
                else:
                    self.repo_denda.tambah(denda)

            if denda is not None:
                denda_teks = f"Denda {format_rupiah(denda.nominal)}"
            else:
                denda_teks = "Tanpa denda"

            self._pesan_sukses(
                f"Pengembalian {sewa.id} berhasil. {denda_teks}"
            )
            return denda
        except ValueError as e:
            self._pesan_gagal(e)
            return None

    def lihat_sewa(self):
        try:
            daftar = self.repo_sewa.semua()
            self.view.tampilkan_daftar_sewa(daftar)
            return daftar
        except ValueError as e:
            self._pesan_gagal(e)
            return []

    def riwayat_pelanggan(self, id_pelanggan):
        try:
            id_p = self._bersihkan_teks(id_pelanggan)
            daftar = self.repo_sewa.riwayat_pelanggan(id_p)
            self.view.tampilkan_daftar_sewa(daftar)
            return daftar
        except ValueError as e:
            self._pesan_gagal(e)
            return []
