from datetime import date


class Reservasi:
    """Association: Reservasi dibuat oleh Pelanggan dan memesan Kendaraan."""

    def __init__(self, id_reservasi, pelanggan, kendaraan, tgl_mulai, tgl_selesai):
        if not id_reservasi or not str(id_reservasi).strip():
            raise ValueError("ID reservasi tidak boleh kosong")
        if pelanggan is None:
            raise ValueError("Pelanggan wajib diisi")
        if kendaraan is None:
            raise ValueError("Kendaraan wajib diisi")
        if not isinstance(tgl_mulai, date) or not isinstance(tgl_selesai, date):
            raise ValueError("Tanggal mulai dan tanggal selesai harus berupa objek date")
        if tgl_selesai < tgl_mulai:
            raise ValueError("Tanggal selesai tidak boleh lebih awal dari tanggal mulai")
        if not kendaraan.cek_ketersediaan():
            raise ValueError(f"Kendaraan {kendaraan.plat_nomor} sedang tidak tersedia")

        self.__id_reservasi = str(id_reservasi).strip()
        self.__pelanggan = pelanggan
        self.__kendaraan = kendaraan
        self.__tgl_pesan = date.today()
        self.__tgl_mulai = tgl_mulai
        self.__tgl_selesai = tgl_selesai
        self.__status = "aktif"

        if hasattr(self.__pelanggan, "tambah_reservasi"):
            self.__pelanggan.tambah_reservasi(self)

    @property
    def id(self):
        return self.__id_reservasi

    @property
    def id_reservasi(self):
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
        return float(self.__kendaraan.hitung_tarif(self.jumlah_hari))

    def tandai_disewa(self):
        if self.__status != "aktif":
            raise ValueError("Hanya reservasi aktif yang dapat diproses menjadi sewa")
        self.__status = "disewa"

    def batalkan(self):
        if self.__status != "aktif":
            raise ValueError("Hanya reservasi aktif yang dapat dibatalkan")
        self.__status = "dibatalkan"
