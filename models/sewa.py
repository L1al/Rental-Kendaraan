from datetime import date


class Sewa:
    """Transaksi sewa kendaraan dengan dukungan pembayaran, denda, dan pengembalian."""

    def __init__(self, id_sewa, reservasi, pegawai_nama, tgl_ambil=None):
        if not id_sewa or not str(id_sewa).strip():
            raise ValueError("ID sewa wajib diisi")
        if reservasi is None:
            raise ValueError("Reservasi wajib diisi")
        if reservasi.status != "aktif":
            raise ValueError("Reservasi tidak aktif, tidak dapat diproses menjadi sewa")
        if not pegawai_nama or not str(pegawai_nama).strip():
            raise ValueError("Nama pegawai wajib diisi")

        kendaraan = reservasi.kendaraan
        if not kendaraan.cek_ketersediaan():
            raise ValueError("Kendaraan sedang tidak tersedia untuk disewa")

        tanggal_ambil = tgl_ambil if tgl_ambil is not None else date.today()
        if not isinstance(tanggal_ambil, date):
            raise ValueError("Tanggal ambil harus berupa objek date")
        if tanggal_ambil < reservasi.tgl_mulai:
            raise ValueError("Tanggal ambil tidak boleh lebih awal dari tanggal mulai reservasi")

        self.__id_sewa = str(id_sewa).strip()
        self.__reservasi = reservasi
        self.__pegawai_nama = str(pegawai_nama).strip()
        self.__tgl_ambil = tanggal_ambil
        self.__tgl_kembali = None
        self.__status = "berlangsung"
        self.__pembayaran_list = []
        self.__denda_list = []

        kendaraan.ubah_status("disewa")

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

    @property
    def status(self):
        return self.__status

    @property
    def pembayaran_list(self):
        return list(self.__pembayaran_list)

    @property
    def denda_list(self):
        return list(self.__denda_list)

    def tambah_pembayaran(self, pembayaran):
        if pembayaran is None:
            raise ValueError("Objek pembayaran tidak boleh kosong")
        if self.__status == "dibatalkan":
            raise ValueError("Tidak dapat menambah pembayaran pada sewa yang dibatalkan")
        self.__pembayaran_list.append(pembayaran)

    def tambah_denda(self, denda):
        if denda is None:
            raise ValueError("Objek denda tidak boleh kosong")
        self.__denda_list.append(denda)

    def total_denda(self):
        total = 0.0
        for denda in self.__denda_list:
            if hasattr(denda, "hitung_denda"):
                total += float(denda.hitung_denda())
            elif hasattr(denda, "nominal"):
                total += float(denda.nominal)
        return total

    def total_dibayar(self):
        total = 0.0
        for bayar in self.__pembayaran_list:
            status_lunas = getattr(bayar, "lunas", True)
            if status_lunas:
                total += float(bayar.jumlah)
        return total

    def hitung_total(self):
        biaya_sewa = float(self.__reservasi.estimasi_biaya())
        return biaya_sewa + self.total_denda()

    def sisa_pembayaran(self):
        sisa = self.hitung_total() - self.total_dibayar()
        return max(0.0, sisa)

    def proses_pengembalian(self, tgl_kembali=None, status_kendaraan="tersedia"):
        if self.__status == "selesai":
            raise ValueError("Sewa sudah selesai dan kendaraan telah dikembalikan")
        if self.__status == "dibatalkan":
            raise ValueError("Sewa yang dibatalkan tidak dapat diproses pengembaliannya")

        tanggal_kembali = tgl_kembali if tgl_kembali is not None else date.today()
        if not isinstance(tanggal_kembali, date):
            raise ValueError("Tanggal kembali harus berupa objek date")
        if tanggal_kembali < self.__tgl_ambil:
            raise ValueError("Tanggal kembali tidak boleh lebih awal dari tanggal ambil")

        status_valid = {"tersedia", "dalam perawatan"}
        if status_kendaraan not in status_valid:
            raise ValueError("Status kendaraan setelah pengembalian tidak valid")

        self.__tgl_kembali = tanggal_kembali
        self.__status = "selesai"
        self.__reservasi.kendaraan.ubah_status(status_kendaraan)
        return self.hitung_total()


