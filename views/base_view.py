from abc import ABC, abstractmethod


class BaseView(ABC):
    @abstractmethod
    def tampilkan_pesan(self, pesan: str) -> None:
        raise NotImplementedError

    @abstractmethod
    def minta_input(self, label: str) -> str:
        raise NotImplementedError

    @abstractmethod
    def tampilkan_daftar_kendaraan(self, daftar: list) -> None:
        raise NotImplementedError

    @abstractmethod
    def tampilkan_reservasi(self, reservasi) -> None:
        raise NotImplementedError

    @abstractmethod
    def tampilkan_daftar_pelanggan(self, daftar: list) -> None:
        raise NotImplementedError

    @abstractmethod
    def tampilkan_daftar_reservasi(self, daftar: list) -> None:
        raise NotImplementedError

    @abstractmethod
    def tampilkan_daftar_sewa(self, daftar: list) -> None:
        raise NotImplementedError

    @abstractmethod
    def tampilkan_daftar_pembayaran(self, daftar: list) -> None:
        raise NotImplementedError

    @abstractmethod
    def tampilkan_struk(self, teks: str) -> None:
        raise NotImplementedError

    @abstractmethod
    def tampilkan_daftar_denda(self, daftar: list) -> None:
        raise NotImplementedError

    @abstractmethod
    def tampilkan_daftar_perawatan(self, daftar: list) -> None:
        raise NotImplementedError

    @abstractmethod
    def tampilkan_laporan(self, data: dict) -> None:
        raise NotImplementedError
