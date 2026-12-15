from abc import ABC, abstractmethod


class BaseRepository(ABC):
    """Abstraksi penyimpanan data. Bisa diganti SQLite/JSON tanpa mengubah Controller."""

    @abstractmethod
    def tambah(self, objek): ...

    @abstractmethod
    def cari(self, id_objek): ...

    @abstractmethod
    def semua(self): ...

    @abstractmethod
    def ubah(self, objek): ...

    @abstractmethod
    def hapus(self, id_objek): ...


class InMemoryRepository(BaseRepository):
    def __init__(self, nama_entitas="Data"):
        self.__data = {}
        self.__nama = nama_entitas

    def tambah(self, objek):
        if objek.id in self.__data:
            raise ValueError(f"{self.__nama} dengan ID {objek.id} sudah ada")
        self.__data[objek.id] = objek

    def cari(self, id_objek):
        if id_objek not in self.__data:
            raise ValueError(f"{self.__nama} dengan ID {id_objek} tidak ditemukan")
        return self.__data[id_objek]

    def semua(self):
        return list(self.__data.values())

    def ubah(self, objek):
        self.cari(objek.id)
        self.__data[objek.id] = objek

    def hapus(self, id_objek):
        self.cari(id_objek)
        del self.__data[id_objek]


class KendaraanRepository(InMemoryRepository):
    def __init__(self):
        super().__init__("Kendaraan")

    def cari_tersedia(self, jenis=None):
        hasil = [k for k in self.semua() if k.cek_ketersediaan()]
        if jenis:
            hasil = [k for k in hasil if k.jenis.lower() == jenis.lower()]
        return hasil


class PelangganRepository(InMemoryRepository):
    def __init__(self):
        super().__init__("Pelanggan")


class ReservasiRepository(InMemoryRepository):
    def __init__(self):
        super().__init__("Reservasi")
