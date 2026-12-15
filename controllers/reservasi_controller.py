from datetime import date

from models.reservasi import Reservasi


def format_rupiah(nilai):
    return f"Rp{float(nilai):,.0f}".replace(",", ".")


class ReservasiController:
    def __init__(self, repo_reservasi, repo_pelanggan, repo_kendaraan, view):
        self.repo_reservasi = repo_reservasi
        self.repo_pelanggan = repo_pelanggan
        self.repo_kendaraan = repo_kendaraan
        self.view = view

    @staticmethod
    def _bersihkan_teks(nilai):
        return nilai.strip() if isinstance(nilai, str) else ""

    @staticmethod
    def _parse_tanggal(nilai):
        if isinstance(nilai, date):
            return nilai
        if isinstance(nilai, str):
            try:
                return date.fromisoformat(nilai.strip())
            except ValueError as exc:
                raise ValueError("Format tanggal harus YYYY-MM-DD") from exc
        raise ValueError("Format tanggal tidak valid")

    def buat_reservasi(
        self, id_reservasi, id_pelanggan, id_kendaraan, tgl_mulai, tgl_selesai
    ):
        try:
            id_res = self._bersihkan_teks(id_reservasi)
            id_pel = self._bersihkan_teks(id_pelanggan)
            id_kend = self._bersihkan_teks(id_kendaraan)
            tanggal_mulai = self._parse_tanggal(tgl_mulai)
            tanggal_selesai = self._parse_tanggal(tgl_selesai)

            pelanggan = self.repo_pelanggan.cari(id_pel)
            kendaraan = self.repo_kendaraan.cari(id_kend)

            reservasi = Reservasi(
                id_res, pelanggan, kendaraan, tanggal_mulai, tanggal_selesai
            )
            self.repo_reservasi.tambah(reservasi)
            if hasattr(pelanggan, "tambah_reservasi"):
                pelanggan.tambah_reservasi(reservasi)
                if hasattr(self.repo_pelanggan, "ubah"):
                    self.repo_pelanggan.ubah(pelanggan)

            estimasi_rp = format_rupiah(reservasi.estimasi_biaya())
            self.view.tampilkan_pesan(
                f"Reservasi {reservasi.id} berhasil dibuat. Estimasi {estimasi_rp}"
            )
            if hasattr(self.view, "tampilkan_reservasi"):
                self.view.tampilkan_reservasi(reservasi)
            return reservasi
        except ValueError as e:
            self.view.tampilkan_pesan(f"Gagal: {e}")
            return None

    def lihat_reservasi(self):
        try:
            daftar = self.repo_reservasi.semua()
            if hasattr(self.view, "tampilkan_daftar_reservasi"):
                self.view.tampilkan_daftar_reservasi(daftar)
            return daftar
        except ValueError as e:
            self.view.tampilkan_pesan(f"Gagal: {e}")
            return []

    def batalkan_reservasi(self, id_reservasi):
        try:
            id_res = self._bersihkan_teks(id_reservasi)
            reservasi = self.repo_reservasi.cari(id_res)

            if hasattr(reservasi, "batalkan"):
                reservasi.batalkan()
            elif hasattr(reservasi, "_Reservasi__status"):
                reservasi._Reservasi__status = "dibatalkan"

            self.repo_reservasi.ubah(reservasi)
            self.view.tampilkan_pesan(f"Reservasi {reservasi.id} berhasil dibatalkan")
            if hasattr(self.view, "tampilkan_reservasi"):
                self.view.tampilkan_reservasi(reservasi)
            return reservasi
        except ValueError as e:
            self.view.tampilkan_pesan(f"Gagal: {e}")
            return None
