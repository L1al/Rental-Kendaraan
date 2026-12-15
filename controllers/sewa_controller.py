from datetime import date

from models.sewa import Sewa


def format_rupiah(nilai):
    return f"Rp{float(nilai):,.0f}".replace(",", ".")


class SewaController:
    def __init__(
        self, repo_sewa, repo_reservasi, repo_kendaraan, repo_denda, view
    ):
        self.repo_sewa = repo_sewa
        self.repo_reservasi = repo_reservasi
        self.repo_kendaraan = repo_kendaraan
        self.repo_denda = repo_denda
        self.view = view

    @staticmethod
    def _bersihkan_teks(nilai):
        return nilai.strip() if isinstance(nilai, str) else ""

    @staticmethod
    def _parse_tanggal(nilai, default=None):
        if nilai is None or (isinstance(nilai, str) and not nilai.strip()):
            return default
        if isinstance(nilai, date):
            return nilai
        if isinstance(nilai, str):
            try:
                return date.fromisoformat(nilai.strip())
            except ValueError as exc:
                raise ValueError("Format tanggal harus YYYY-MM-DD") from exc
        raise ValueError("Format tanggal tidak valid")

    @staticmethod
    def _generate_id_otomatis(repo, awalan):
        angka_terbesar = 0
        if repo is not None:
            for item in repo.semua():
                id_str = str(
                    getattr(item, "id", "")
                    or getattr(item, "id_sewa", "")
                    or getattr(item, "id_denda", "")
                )
                if id_str.startswith(awalan):
                    bagian_angka = id_str[len(awalan) :]
                    if bagian_angka.isdigit():
                        angka_terbesar = max(angka_terbesar, int(bagian_angka))
        return f"{awalan}{angka_terbesar + 1:02d}"

    def proses_sewa(self, id_reservasi, pegawai_nama, tgl_ambil=None):
        try:
            id_res = self._bersihkan_teks(id_reservasi)
            nama_pegawai = self._bersihkan_teks(pegawai_nama)
            tanggal_ambil = self._parse_tanggal(tgl_ambil, default=date.today())

            reservasi = self.repo_reservasi.cari(id_res)
            id_sewa = self._generate_id_otomatis(self.repo_sewa, "S")

            sewa = Sewa(id_sewa, reservasi, nama_pegawai, tanggal_ambil)
            self.repo_sewa.tambah(sewa)
            self.repo_reservasi.ubah(reservasi)
            self.repo_kendaraan.ubah(sewa.kendaraan)

            total_rp = format_rupiah(sewa.hitung_total())
            self.view.tampilkan_pesan(
                f"Sewa {sewa.id} berhasil diproses. Total {total_rp}"
            )
            if hasattr(self.view, "tampilkan_sewa"):
                self.view.tampilkan_sewa(sewa)
            return sewa
        except ValueError as e:
            self.view.tampilkan_pesan(f"Gagal: {e}")
            return None

    def proses_pengembalian(self, id_sewa, tgl_kembali=None):
        try:
            id_s = self._bersihkan_teks(id_sewa)
            tanggal_kembali = self._parse_tanggal(tgl_kembali, default=date.today())

            sewa = self.repo_sewa.cari(id_s)
            id_denda = self._generate_id_otomatis(self.repo_denda, "D")
            denda = sewa.proses_pengembalian(tanggal_kembali, id_denda)

            self.repo_sewa.ubah(sewa)
            self.repo_kendaraan.ubah(sewa.kendaraan)
            if denda is not None and self.repo_denda is not None:
                self.repo_denda.tambah(denda)

            if denda is not None:
                denda_teks = f"Denda {format_rupiah(denda.nominal)}"
            else:
                denda_teks = "Tanpa denda"

            self.view.tampilkan_pesan(
                f"Pengembalian {sewa.id} berhasil. {denda_teks}"
            )
            if hasattr(self.view, "tampilkan_sewa"):
                self.view.tampilkan_sewa(sewa)
            return denda
        except ValueError as e:
            self.view.tampilkan_pesan(f"Gagal: {e}")
            return None

    def lihat_sewa(self):
        try:
            daftar = self.repo_sewa.semua()
            self.view.tampilkan_daftar_sewa(daftar)
            return daftar
        except ValueError as e:
            self.view.tampilkan_pesan(f"Gagal: {e}")
            return []

    def riwayat_pelanggan(self, id_pelanggan):
        try:
            id_p = self._bersihkan_teks(id_pelanggan)
            if hasattr(self.repo_sewa, "riwayat_pelanggan"):
                daftar = self.repo_sewa.riwayat_pelanggan(id_p)
            else:
                daftar = [
                    item
                    for item in self.repo_sewa.semua()
                    if getattr(getattr(item, "pelanggan", None), "id", None) == id_p
                ]
            self.view.tampilkan_daftar_sewa(daftar)
            return daftar
        except ValueError as e:
            self.view.tampilkan_pesan(f"Gagal: {e}")
            return []from datetime import date

from models.sewa import Sewa


def format_rupiah(nilai):
    return f"Rp{float(nilai):,.0f}".replace(",", ".")


class SewaController:
    def __init__(
        self, repo_sewa, repo_reservasi, repo_kendaraan, repo_denda, view
    ):
        self.repo_sewa = repo_sewa
        self.repo_reservasi = repo_reservasi
        self.repo_kendaraan = repo_kendaraan
        self.repo_denda = repo_denda
        self.view = view

    @staticmethod
    def _bersihkan_teks(nilai):
        return nilai.strip() if isinstance(nilai, str) else ""

    @staticmethod
    def _parse_tanggal(nilai, default=None):
        if nilai is None or (isinstance(nilai, str) and not nilai.strip()):
            return default
        if isinstance(nilai, date):
            return nilai
        if isinstance(nilai, str):
            try:
                return date.fromisoformat(nilai.strip())
            except ValueError as exc:
                raise ValueError("Format tanggal harus YYYY-MM-DD") from exc
        raise ValueError("Format tanggal tidak valid")

    @staticmethod
    def _generate_id_otomatis(repo, awalan):
        angka_terbesar = 0
        if repo is not None:
            for item in repo.semua():
                id_str = str(
                    getattr(item, "id", "")
                    or getattr(item, "id_sewa", "")
                    or getattr(item, "id_denda", "")
                )
                if id_str.startswith(awalan):
                    bagian_angka = id_str[len(awalan) :]
                    if bagian_angka.isdigit():
                        angka_terbesar = max(angka_terbesar, int(bagian_angka))
        return f"{awalan}{angka_terbesar + 1:02d}"

    def proses_sewa(self, id_reservasi, pegawai_nama, tgl_ambil=None):
        try:
            id_res = self._bersihkan_teks(id_reservasi)
            nama_pegawai = self._bersihkan_teks(pegawai_nama)
            tanggal_ambil = self._parse_tanggal(tgl_ambil, default=date.today())

            reservasi = self.repo_reservasi.cari(id_res)
            id_sewa = self._generate_id_otomatis(self.repo_sewa, "S")

            sewa = Sewa(id_sewa, reservasi, nama_pegawai, tanggal_ambil)
            self.repo_sewa.tambah(sewa)
            self.repo_reservasi.ubah(reservasi)
            self.repo_kendaraan.ubah(sewa.kendaraan)

            total_rp = format_rupiah(sewa.hitung_total())
            self.view.tampilkan_pesan(
                f"Sewa {sewa.id} berhasil diproses. Total {total_rp}"
            )
            if hasattr(self.view, "tampilkan_sewa"):
                self.view.tampilkan_sewa(sewa)
            return sewa
        except ValueError as e:
            self.view.tampilkan_pesan(f"Gagal: {e}")
            return None

    def proses_pengembalian(self, id_sewa, tgl_kembali=None):
        try:
            id_s = self._bersihkan_teks(id_sewa)
            tanggal_kembali = self._parse_tanggal(tgl_kembali, default=date.today())

            sewa = self.repo_sewa.cari(id_s)
            id_denda = self._generate_id_otomatis(self.repo_denda, "D")
            denda = sewa.proses_pengembalian(tanggal_kembali, id_denda)

            self.repo_sewa.ubah(sewa)
            self.repo_kendaraan.ubah(sewa.kendaraan)
            if denda is not None and self.repo_denda is not None:
                self.repo_denda.tambah(denda)

            if denda is not None:
                denda_teks = f"Denda {format_rupiah(denda.nominal)}"
            else:
                denda_teks = "Tanpa denda"

            self.view.tampilkan_pesan(
                f"Pengembalian {sewa.id} berhasil. {denda_teks}"
            )
            if hasattr(self.view, "tampilkan_sewa"):
                self.view.tampilkan_sewa(sewa)
            return denda
        except ValueError as e:
            self.view.tampilkan_pesan(f"Gagal: {e}")
            return None

    def lihat_sewa(self):
        try:
            daftar = self.repo_sewa.semua()
            self.view.tampilkan_daftar_sewa(daftar)
            return daftar
        except ValueError as e:
            self.view.tampilkan_pesan(f"Gagal: {e}")
            return []

    def riwayat_pelanggan(self, id_pelanggan):
        try:
            id_p = self._bersihkan_teks(id_pelanggan)
            if hasattr(self.repo_sewa, "riwayat_pelanggan"):
                daftar = self.repo_sewa.riwayat_pelanggan(id_p)
            else:
                daftar = [
                    item
                    for item in self.repo_sewa.semua()
                    if getattr(getattr(item, "pelanggan", None), "id", None) == id_p
                ]
            self.view.tampilkan_daftar_sewa(daftar)
            return daftar
        except ValueError as e:
            self.view.tampilkan_pesan(f"Gagal: {e}")
            return []
