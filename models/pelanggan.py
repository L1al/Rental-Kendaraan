class Pelanggan:
    def __init__(self, id_pelanggan, nama, alamat, no_telepon, no_sim):
        if not nama.strip():
            raise ValueError("Nama pelanggan tidak boleh kosong")
        if not no_telepon.isdigit():
            raise ValueError("No telepon hanya boleh berisi angka")
        if not no_sim.strip():
            raise ValueError("No SIM wajib diisi")
        self.__id_pelanggan = id_pelanggan
        self.__nama = nama
        self.__alamat = alamat
        self.__no_telepon = no_telepon
        self.__no_sim = no_sim

    @property
    def id(self):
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
