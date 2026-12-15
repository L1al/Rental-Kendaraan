from abc import ABC, abstractmethod


class BaseView(ABC):
    """Abstraksi View: Controller hanya bergantung pada antarmuka ini."""

    @abstractmethod
    def tampilkan_daftar_kendaraan(self, daftar): ...

    @abstractmethod
    def tampilkan_reservasi(self, reservasi): ...

    @abstractmethod
    def tampilkan_pesan(self, pesan): ...

    @abstractmethod
    def minta_input(self, label): ...
