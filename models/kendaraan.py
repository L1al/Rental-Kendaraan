from abc import ABC, abstractmethod
from models.perawatan import Perawatan


class Kendaraan(ABC):
    """Kelas abstrak: kendaraan yang disewa selalu berupa mobil atau motor."""

    STATUS_VALID = ("tersedia", "disewa", "perawatan")

    def __init__(self, id_kendaraan, plat_nomor, merek, tahun, harga_per_hari):
        if not id_kendaraan or not str(id_kendaraan).strip():
            raise ValueError("ID kendaraan tidak boleh kosong")
        if harga_per_hari <= 0:
            raise ValueError("Harga per hari harus lebih dari 0")
        if not plat_nomor or not str(plat_nomor).strip():
            raise ValueError("Plat nomor tidak boleh kosong")
        if not merek or not str(merek).strip():
            raise ValueError("Merek tidak boleh kosong")

        self.__id_kendaraan = str(id_kendaraan).strip()
        self.__plat_nomor = str(plat_nomor).strip().upper()
        self.__merek = str(merek).strip()
        self.__tahun = int(tahun)
        self.__harga_per_hari = float(harga_per_hari)
        self.__status = "tersedia"
        self.__daftar_perawatan = []

    @property
    def id(self):
        return self.__id_kendaraan

    @property
    def id_kendaraan(self):
        return self.__id_kendaraan

    @property
    def plat_nomor(self):
        return self.__plat_nomor

    @property
    def merek(self):
        return self.__merek

    @property
    def tahun(self):
        return self.__tahun

    @property
    def harga_per_hari(self):
        return self.__harga_per_hari

    @property
    def status(self):
        return self.__status

    @property
    def daftar_perawatan(self):
        return list(self.__daftar_perawatan)

    def cek_ketersediaan(self):
        return self.__status == "tersedia"

    def ubah_status(self, status_baru):
        if status_baru not in self.STATUS_VALID:
            raise ValueError(f"Status tidak valid: {status_baru}")
        self.__status = status_baru

    def ubah_data(self, plat_nomor=None, merek=None, tahun=None, harga_per_hari=None):
        if plat_nomor is not None:
            if not str(plat_nomor).strip():
                raise ValueError("Plat nomor tidak boleh kosong")
            self.__plat_nomor = str(plat_nomor).strip().upper()
        if merek is not None:
            if not str(merek).strip():
                raise ValueError("Merek tidak boleh kosong")
            self.__merek = str(merek).strip()
        if tahun is not None:
            self.__tahun = int(tahun)
        if harga_per_hari is not None:
            harga_baru = float(harga_per_hari)
            if harga_baru <= 0:
                raise ValueError("Harga per hari harus lebih dari 0")
            self.__harga_per_hari = harga_baru

    def tambah_perawatan(self, perawatan):
        if not isinstance(perawatan, Perawatan):
            raise ValueError("Objek perawatan harus berupa instance Perawatan")
        if self.__status == "disewa":
            raise ValueError("Kendaraan sedang disewa sehingga tidak dapat ditambah perawatan")
        perawatan.catat_perawatan(self)
        self.__daftar_perawatan.append(perawatan)

    @property
    @abstractmethod
    def jenis(self):
        """Nama jenis kendaraan (Mobil / Motor)."""

    @abstractmethod
    def hitung_tarif(self, jumlah_hari):
        """Polymorphism: tiap jenis kendaraan menghitung tarif dengan aturan sendiri."""

    def _validasi_hari(self, jumlah_hari):
        if jumlah_hari <= 0:
            raise ValueError("Jumlah hari sewa minimal 1")


class Mobil(Kendaraan):
    BIAYA_ASURANSI = 0.05  # 5% dari tarif dasar

    def __init__(
        self,
        id_kendaraan,
        plat_nomor,
        merek,
        tahun,
        harga_per_hari,
        jumlah_kursi,
        transmisi,
    ):
        super().__init__(id_kendaraan, plat_nomor, merek, tahun, harga_per_hari)
        if int(jumlah_kursi) <= 0:
            raise ValueError("Jumlah kursi minimal 1")
        if not transmisi or not str(transmisi).strip():
            raise ValueError("Transmisi tidak boleh kosong")
        self.__jumlah_kursi = int(jumlah_kursi)
        self.__transmisi = str(transmisi).strip()

    @property
    def jumlah_kursi(self):
        return self.__jumlah_kursi

    @property
    def transmisi(self):
        return self.__transmisi

    @property
    def jenis(self):
        return "Mobil"

    def hitung_tarif(self, jumlah_hari):
        self._validasi_hari(jumlah_hari)
        dasar = self.harga_per_hari * jumlah_hari
        return float(dasar + dasar * self.BIAYA_ASURANSI)


class Motor(Kendaraan):
    DISKON = 0.10  # diskon 10% bila sewa >= 3 hari
    MIN_HARI_DISKON = 3

    def __init__(
        self,
        id_kendaraan,
        plat_nomor,
        merek,
        tahun,
        harga_per_hari,
        kapasitas_cc,
        jenis_motor,
    ):
        super().__init__(id_kendaraan, plat_nomor, merek, tahun, harga_per_hari)
        if int(kapasitas_cc) <= 0:
            raise ValueError("Kapasitas CC minimal 1")
        if not jenis_motor or not str(jenis_motor).strip():
            raise ValueError("Jenis motor tidak boleh kosong")
        self.__kapasitas_cc = int(kapasitas_cc)
        self.__jenis_motor = str(jenis_motor).strip()

    @property
    def kapasitas_cc(self):
        return self.__kapasitas_cc

    @property
    def jenis_motor(self):
        return self.__jenis_motor

    @property
    def jenis(self):
        return "Motor"

    def hitung_tarif(self, jumlah_hari):
        self._validasi_hari(jumlah_hari)
        dasar = self.harga_per_hari * jumlah_hari
        if jumlah_hari >= self.MIN_HARI_DISKON:
            dasar -= dasar * self.DISKON
        return float(dasar)
