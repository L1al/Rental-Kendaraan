from datetime import date


class Reservasi:
    """Association: Reservasi dibuat oleh Pelanggan dan memesan Kendaraan."""

    def __init__(self, id_reservasi, pelanggan, kendaraan, tgl_mulai, tgl_selesai):
        if tgl_selesai < tgl_mulai:
            raise ValueError("Tanggal selesai tidak boleh lebih awal dari tanggal mulai")
        if not kendaraan.cek_ketersediaan():
            raise ValueError(f"Kendaraan {kendaraan.plat_nomor} sedang tidak tersedia")
        self.__id_reservasi = id_reservasi
        self.__pelanggan = pelanggan
        self.__kendaraan = kendaraan
        self.__tgl_pesan = date.today()
        self.__tgl_mulai = tgl_mulai
        self.__tgl_selesai = tgl_selesai
        self.__status = "aktif"

    @property
    def id(self):
        return self.__id_reservasi

    @property
    def pelanggan(self):
        return self.__pelanggan

    @property
    def kendaraan(self):
        return self.__kendaraan

    @property
    def tgl_pesan(self):
        return self.__tgl_pesan

    @property
    def tgl_mulai(self):
        return self.__tgl_mulai

    @property
    def tgl_selesai(self):
        return self.__tgl_selesai

    @property
    def status(self):
        return self.__status

    @property
    def jumlah_hari(self):
        return (self.__tgl_selesai - self.__tgl_mulai).days + 1

    def estimasi_biaya(self):
        return self.__kendaraan.hitung_tarif(self.jumlah_hari)

    def batalkan(self):
        if self.__status != "aktif":
            raise ValueError("Hanya reservasi aktif yang dapat dibatalkan")
        self.__status = "batal"
