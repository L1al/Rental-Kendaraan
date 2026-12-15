class Pegawai:
    """Model pegawai yang memiliki relasi Association (melayani, 0..* : 1) dengan Sewa."""

    def __init__(self, id_pegawai, nama, jabatan):
        if not id_pegawai or not str(id_pegawai).strip():
            raise ValueError("ID pegawai tidak boleh kosong")

        if not nama or not str(nama).strip():
            raise ValueError("Nama pegawai tidak boleh kosong")

        if not jabatan or not str(jabatan).strip():
            raise ValueError("Jabatan pegawai tidak boleh kosong")

        self.__id_pegawai = str(id_pegawai).strip()
        self.__nama = str(nama).strip()
        self.__jabatan = str(jabatan).strip()

    @property
    def id(self):
        return self.__id_pegawai

    @property
    def id_pegawai(self):
        return self.__id_pegawai

    @property
    def nama(self):
        return self.__nama

    @property
    def jabatan(self):
        return self.__jabatan
