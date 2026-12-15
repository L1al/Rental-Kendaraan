from datetime import date


class Perawatan:
    """Model perawatan yang memiliki relasi Aggregation dengan Kendaraan (1 : 0..*)."""

    def __init__(self, id_perawatan, tanggal, jenis, biaya, id_kendaraan=None):
        if not id_perawatan or not str(id_perawatan).strip():
            raise ValueError("ID perawatan tidak boleh kosong")

        if not isinstance(tanggal, date):
            raise ValueError("Tanggal perawatan harus berupa objek date")

        if not jenis or not str(jenis).strip():
            raise ValueError("Jenis perawatan tidak boleh kosong")

        biaya_float = float(biaya)
        if biaya_float < 0:
            raise ValueError("Biaya perawatan tidak boleh negatif")

        self.__id_perawatan = str(id_perawatan).strip()
        self.__tanggal = tanggal
        self.__jenis = str(jenis).strip()
        self.__biaya = biaya_float
        self.__id_kendaraan = str(id_kendaraan).strip() if id_kendaraan else None
        self.__tercatat = False

    @property
    def id(self):
        return self.__id_perawatan

    @property
    def id_perawatan(self):
        return self.__id_perawatan

    @property
    def tanggal(self):
        return self.__tanggal

    @property
    def jenis(self):
        return self.__jenis

    @property
    def biaya(self):
        return self.__biaya

    @property
    def id_kendaraan(self):
        return self.__id_kendaraan

    def catat_perawatan(self, kendaraan=None):
        if kendaraan is not None:
            if kendaraan.status == "disewa":
                raise ValueError("Kendaraan sedang disewa sehingga tidak dapat dicatat perawatannya")
            self.__id_kendaraan = kendaraan.id
        self.__tercatat = True
