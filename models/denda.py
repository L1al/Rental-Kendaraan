class Denda:
    """Model denda yang memiliki relasi Aggregation dengan Sewa (1 : 0..*)."""

    JENIS_VALID = {"keterlambatan", "kerusakan"}
    TARIF_DENDA_HARIAN = 0.50

    def __init__(self, id_denda, jenis, nominal):
        if not id_denda or not str(id_denda).strip():
            raise ValueError("ID denda tidak boleh kosong")

        jenis_norm = str(jenis).strip().lower() if jenis is not None else ""
        if jenis_norm not in self.JENIS_VALID:
            raise ValueError("Jenis denda harus keterlambatan atau kerusakan")

        nominal_float = float(nominal)
        if nominal_float < 0:
            raise ValueError("Nominal denda tidak boleh negatif")

        self.__id_denda = str(id_denda).strip()
        self.__jenis = jenis_norm
        self.__nominal = nominal_float

    @property
    def id(self):
        return self.__id_denda

    @property
    def id_denda(self):
        return self.__id_denda

    @property
    def jenis(self):
        return self.__jenis

    @property
    def nominal(self):
        return self.__nominal

    @staticmethod
    def hitung_denda(hari_terlambat, harga_per_hari):
        hari_int = int(hari_terlambat)
        if hari_int < 0:
            raise ValueError("Hari terlambat tidak boleh negatif")

        harga_float = float(harga_per_hari)
        if harga_float <= 0:
            raise ValueError("Harga sewa per hari harus lebih dari 0")

        return float(hari_int * harga_float * Denda.TARIF_DENDA_HARIAN)
