from datetime import date
from models.pembayaran import Pembayaran
from models.denda import Denda


class Sewa:
    """Transaksi sewa kendaraan sesuai kontrak antarmuka MVC."""

    def __init__(self, id_sewa, reservasi, pegawai_nama, tgl_ambil=None):
        if not id_sewa or not str(id_sewa).strip():
            raise ValueError("ID sewa tidak boleh kosong")
        if reservasi is None:
            raise ValueError("Reservasi wajib diisi")
        if reservasi.status != "aktif":
            raise ValueError("Reservasi tidak aktif, tidak dapat diproses menjadi sewa")
        if not pegawai_nama or not str(pegawai_nama).strip():
            raise ValueError("Nama pegawai tidak boleh kosong")
        if not reservasi.kendaraan.cek_ketersediaan():
            raise ValueError("Kendaraan sedang tidak tersedia")

        tanggal_ambil = tgl_ambil if tgl_ambil is not None else date.today()
        if not isinstance(tanggal_ambil, date):
            raise ValueError("Tanggal ambil harus berupa objek date")

        self.__id_sewa = str(id_sewa).strip()
        self.__reservasi = reservasi
        self.__pegawai_nama = str(pegawai_nama).strip()
        self.__tgl_ambil = tanggal_ambil
        self.__tgl_kembali = None
        self.__status = "berjalan"
        self.__pembayaran = []
        self.__denda = []

        if hasattr(self.__reservasi, "tandai_disewa"):
            self.__reservasi.tandai_disewa()
        elif hasattr(self.__reservasi, "_Reservasi__status"):
            self.__reservasi._Reservasi__status = "disewa"

        self.__reservasi.kendaraan.ubah_status("disewa")

    @property
    def id(self):
        return self.__id_sewa

    @property
    def id_sewa(self):
        return self.__id_sewa

    @property
    def reservasi(self):
        return self.__reservasi

    @property
    def kendaraan(self):
        return self.__reservasi.kendaraan

    @property
    def pelanggan(self):
        return self.__reservasi.pelanggan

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
    def pembayaran(self):
        return list(self.__pembayaran)

    @property
    def denda(self):
        return list(self.__denda)

    def hitung_total(self):
        return float(self.__reservasi.estimasi_biaya())

    def total_denda(self):
        return float(sum(d.nominal for d in self.__denda))

    def total_dibayar(self):
        return float(sum(p.jumlah for p in self.__pembayaran))

    def sisa_tagihan(self):
        return float(self.hitung_total() + self.total_denda() - self.total_dibayar())

    def _lampirkan_pembayaran(self, pembayaran):
        self.__pembayaran.append(pembayaran)

    def _lampirkan_denda(self, denda):
        self.__denda.append(denda)

    def catat_pembayaran(self, id_bayar, jumlah, metode, tgl_bayar=None):
        jumlah_float = float(jumlah)
        sisa = self.sisa_tagihan()
        if jumlah_float > sisa:
            raise ValueError("Pembayaran melebihi sisa tagihan")

        sisa_setelah = sisa - jumlah_float
        info_transaksi = {
            "pelanggan": self.pelanggan.nama,
            "kendaraan": f"{self.kendaraan.jenis} {self.kendaraan.merek} ({self.kendaraan.plat_nomor})",
            "total_tagihan": self.hitung_total() + self.total_denda(),
            "sisa_tagihan": sisa_setelah,
        }
        pembayaran_baru = Pembayaran(
            id_bayar=id_bayar,
            jumlah=jumlah_float,
            metode=metode,
            tgl_bayar=tgl_bayar,
            id_sewa=self.__id_sewa,
            info_transaksi=info_transaksi,
        )
        pembayaran_baru.proses_bayar()
        self.__pembayaran.append(pembayaran_baru)
        return pembayaran_baru

    def proses_pengembalian(self, tgl_kembali=None, id_denda=None):
        if self.__status != "berjalan":
            raise ValueError("Pengembalian hanya dapat diproses untuk sewa yang sedang berjalan")

        tanggal_kembali = tgl_kembali if tgl_kembali is not None else date.today()
        if not isinstance(tanggal_kembali, date):
            raise ValueError("Tanggal kembali harus berupa objek date")
        if tanggal_kembali < self.__tgl_ambil:
            raise ValueError("Tanggal kembali tidak boleh sebelum tanggal ambil")

        self.__tgl_kembali = tanggal_kembali
        self.__status = "selesai"
        self.kendaraan.ubah_status("tersedia")

        hari_terlambat = (tanggal_kembali - self.__reservasi.tgl_selesai).days
        if hari_terlambat > 0:
            kode_denda = id_denda if id_denda else f"D-{self.__id_sewa}"
            nominal_denda = Denda.hitung_denda(hari_terlambat, self.kendaraan.harga_per_hari)
            denda_baru = Denda(kode_denda, "keterlambatan", nominal_denda)
            self.__denda.append(denda_baru)
            return denda_baru

        return None
