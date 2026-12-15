from controllers.base_controller import BaseController, format_rupiah


class PembayaranController(BaseController):
    """Mengatur pencatatan pembayaran, cetak struk, dan daftar pembayaran."""

    def __init__(self, repo_sewa, repo_pembayaran, view):
        super().__init__(view)
        self.repo_sewa = repo_sewa
        self.repo_pembayaran = repo_pembayaran

    def bayar(self, id_sewa, jumlah, metode, tgl_bayar=None, id_bayar=None):
        try:
            id_s = self._bersihkan_teks(id_sewa)
            nominal = self._parse_float(jumlah, "Jumlah pembayaran")
            metode_bersih = self._bersihkan_teks(metode)
            tanggal_bayar = self._parse_tanggal(tgl_bayar, default=None)

            id_b_input = self._bersihkan_teks(id_bayar)
            id_b = (
                id_b_input
                if id_b_input
                else self._generate_id_otomatis(self.repo_pembayaran, "B")
            )

            sewa = self.repo_sewa.cari(id_s)
            pembayaran = sewa.catat_pembayaran(
                id_bayar=id_b,
                jumlah=nominal,
                metode=metode_bersih,
                tgl_bayar=tanggal_bayar,
            )

            self.repo_pembayaran.tambah(pembayaran)
            self.repo_sewa.ubah(sewa)

            self._pesan_sukses(
                f"Pembayaran {format_rupiah(pembayaran.jumlah)} berhasil dicatat"
            )
            self.view.tampilkan_struk(pembayaran.buat_struk())
            return pembayaran
        except ValueError as e:
            self._pesan_gagal(e)
            return None

    def cetak_struk(self, id_bayar):
        try:
            id_b = self._bersihkan_teks(id_bayar)
            pembayaran = self.repo_pembayaran.cari(id_b)
            teks = pembayaran.buat_struk()
            self.view.tampilkan_struk(teks)
            return teks
        except ValueError as e:
            self._pesan_gagal(e)
            return None

    def lihat_pembayaran(self):
        try:
            daftar = self.repo_pembayaran.semua()
            self.view.tampilkan_daftar_pembayaran(daftar)
            return daftar
        except ValueError as e:
            self._pesan_gagal(e)
            return []
