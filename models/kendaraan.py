from abc import ABC, abstractmethod


class Kendaraan(ABC):
    """Kelas abstrak: kendaraan yang disewa selalu berupa mobil atau motor."""

    STATUS_VALID = ("tersedia", "disewa", "perawatan")

    def __init__(self, id_kendaraan, plat_nomor, merek, tahun, harga_per_hari):
        if harga_per_hari <= 0:
            raise ValueError("Harga per hari harus lebih dari 0")
        if not plat_nomor.strip():
            raise ValueError("Plat nomor tidak boleh kosong")
        self.__id_kendaraan = id_kendaraan
        self.__plat_nomor = plat_nomor.upper()
        self.__merek = merek
        self.__tahun = tahun
        self.__harga_per_hari = harga_per_hari
        self.__status = "tersedia"

    # ----- Encapsulation: akses baca lewat property -----
    @property
    def id(self):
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

    # ----- Aturan bisnis -----
    def cek_ketersediaan(self):
        return self.__status == "tersedia"

    def ubah_status(self, status_baru):
        if status_baru not in self.STATUS_VALID:
            raise ValueError(f"Status tidak valid: {status_baru}")
        self.__status = status_baru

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

    def __init__(self, id_kendaraan, plat_nomor, merek, tahun,
                 harga_per_hari, jumlah_kursi, transmisi):
        super().__init__(id_kendaraan, plat_nomor, merek, tahun, harga_per_hari)
        self.__jumlah_kursi = jumlah_kursi
        self.__transmisi = transmisi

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
        return dasar + dasar * self.BIAYA_ASURANSI


class Motor(Kendaraan):
    DISKON = 0.10          # diskon 10% bila sewa >= 3 hari
    MIN_HARI_DISKON = 3

    def __init__(self, id_kendaraan, plat_nomor, merek, tahun,
                 harga_per_hari, kapasitas_cc, jenis_motor):
        super().__init__(id_kendaraan, plat_nomor, merek, tahun, harga_per_hari)
        self.__kapasitas_cc = kapasitas_cc
        self.__jenis_motor = jenis_motor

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
        return dasar
