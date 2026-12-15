from abc import ABC, abstractmethod
from collections import Counter


class BaseRepository(ABC):
    """Abstraksi penyimpanan data. Bisa diganti SQLite/JSON tanpa mengubah Controller."""[cite: 2, 3]

    @abstractmethod
    def tambah(self, objek): ...[cite: 2, 3]

    @abstractmethod
    def cari(self, id_objek): ...[cite: 2, 3]

    @abstractmethod
    def semua(self): ...[cite: 2, 3]

    @abstractmethod
    def ubah(self, objek): ...[cite: 2, 3]

    @abstractmethod
    def hapus(self, id_objek): ...[cite: 2, 3]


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


class PegawaiRepository(InMemoryRepository):
    def __init__(self):
        super().__init__("Pegawai")


class PembayaranRepository(InMemoryRepository):
    def __init__(self):
        super().__init__("Pembayaran")


class DendaRepository(InMemoryRepository):
    def __init__(self):
        super().__init__("Denda")


class PerawatanRepository(InMemoryRepository):
    def __init__(self):
        super().__init__("Perawatan")


class SewaRepository(InMemoryRepository):
    def __init__(self, pelanggan_repo=None):
        super().__init__("Sewa")
        self.__pelanggan_repo = pelanggan_repo

    def riwayat_pelanggan(self, id_pelanggan):
        if self.__pelanggan_repo is not None:
            self.__pelanggan_repo.cari(id_pelanggan)
        hasil = [s for s in self.semua() if s.pelanggan.id == id_pelanggan]
        if self.__pelanggan_repo is None and not hasil:
            raise ValueError(f"Pelanggan dengan ID {id_pelanggan} tidak ditemukan")
        return hasil

    def ringkasan(self):
        semua_sewa = self.semua()
        total_sewa = len(semua_sewa)
        sewa_berjalan = sum(1 for s in semua_sewa if s.status == "berjalan")
        total_pendapatan = float(sum(s.total_dibayar() for s in semua_sewa))
        total_denda = float(sum(s.total_denda() for s in semua_sewa))

        penghitung = Counter(
            f"{s.kendaraan.merek} ({s.kendaraan.plat_nomor})" for s in semua_sewa
        )
        kendaraan_terpopuler = penghitung.most_common()

        return {
            "total_sewa": total_sewa,
            "sewa_berjalan": sewa_berjalan,
            "total_pendapatan": total_pendapatan,
            "total_denda": total_denda,
            "kendaraan_terpopuler": kendaraan_terpopuler,
        }
