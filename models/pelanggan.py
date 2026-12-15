class Pelanggan:
    """Model pelanggan yang memiliki relasi Association (membuat, 1 : 0..*) ke Reservasi."""

    def __init__(self, id_pelanggan, nama, alamat, no_telepon, no_sim):
        if not id_pelanggan or not str(id_pelanggan).strip():
            raise ValueError("ID pelanggan tidak boleh kosong")
        if not nama or not str(nama).strip():
            raise ValueError("Nama pelanggan tidak boleh kosong")
        if not alamat or not str(alamat).strip():
            raise ValueError("Alamat pelanggan tidak boleh kosong")

        telepon_str = str(no_telepon).strip() if no_telepon is not None else ""
        if not telepon_str.isdigit():
            raise ValueError("No telepon hanya boleh berisi angka")

        if not no_sim or not str(no_sim).strip():
            raise ValueError("No SIM wajib diisi")

        self.__id_pelanggan = str(id_pelanggan).strip()
        self.__nama = str(nama).strip()
        self.__alamat = str(alamat).strip()
        self.__no_telepon = telepon_str
        self.__no_sim = str(no_sim).strip()
        self.__daftar_reservasi = []

    @property
    def id(self):
        return self.__id_pelanggan

    @property
    def id_pelanggan(self):
        return self.__id_pelanggan

    @property
    def nama(self):
        return self.__nama

    @property
    def alamat(self):
        return self.__alamat

    @property
    def no_telepon(self):
        return self.__no_telepon

    @property
    def no_sim(self):
        return self.__no_sim

    @property
    def daftar_reservasi(self):
        return list(self.__daftar_reservasi)

    def tambah_reservasi(self, reservasi):
        if reservasi is None:
            raise ValueError("Reservasi tidak boleh kosong")
        if reservasi not in self.__daftar_reservasi:
            self.__daftar_reservasi.append(reservasi)
