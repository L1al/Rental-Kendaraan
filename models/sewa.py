from datetime import date


class Sewa:
    """Kerangka awal transaksi sewa (Pembayaran, Denda menyusul di progres berikutnya)."""

    def __init__(self, id_sewa, reservasi, pegawai_nama):
        if reservasi.status != "aktif":
            raise ValueError("Reservasi tidak aktif, tidak dapat diproses menjadi sewa")
        self.__id_sewa = id_sewa
        self.__reservasi = reservasi
        self.__pegawai_nama = pegawai_nama
        self.__tgl_ambil = date.today()
        self.__tgl_kembali = None
        reservasi.kendaraan.ubah_status("disewa")

    @property
    def id(self):
        return self.__id_sewa

    @property
    def reservasi(self):
        return self.__reservasi

    @property
    def pegawai_nama(self):
        return self.__pegawai_nama

    @property
    def tgl_ambil(self):
        return self.__tgl_ambil

    @property
    def tgl_kembali(self):
        return self.__tgl_kembali

    def hitung_total(self):
        return self.__reservasi.estimasi_biaya()
