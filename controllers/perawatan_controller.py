from datetime import date

from models.perawatan import Perawatan


def format_rupiah(nilai):
    return f"Rp{float(nilai):,.0f}".replace(",", ".")


class PerawatanController:
    def __init__(self, repo_perawatan, repo_kendaraan, view):
        self.repo_perawatan = repo_perawatan
        self.repo_kendaraan = repo_kendaraan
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
    def _generate_id_otomatis(repo, awalan="PRW"):
        angka_terbesar = 0
        if repo is not None:
            for item in repo.semua():
                id_str = str(
                    getattr(item, "id", "") or getattr(item, "id_perawatan", "")
                )
                if id_str.startswith(awalan):
                    bagian_angka = id_str[len(awalan) :]
                    if bagian_angka.isdigit():
                        angka_terbesar = max(angka_terbesar, int(bagian_angka))
        return f"{awalan}{angka_terbesar + 1:02d}"

    def catat_perawatan(
        self, id_kendaraan, jenis, biaya, id_perawatan=None, tanggal=None
    ):
        try:
            id_k = self._bersihkan_teks(id_kendaraan)
            jenis_bersih = self._bersihkan_teks(jenis)
            id_p_input = self._bersihkan_teks(id_perawatan)
            id_p = (
                id_p_input
                if id_p_input
                else self._generate_id_otomatis(self.repo_perawatan, "PRW")
            )
            tgl_perawatan = self._parse_tanggal(tanggal, default=date.today())

            kendaraan = self.repo_kendaraan.cari(id_k)
            perawatan = Perawatan(
                id_p, tgl_perawatan, jenis_bersih, biaya, kendaraan.id
            )
            perawatan.catat_perawatan(kendaraan)

            self.repo_perawatan.tambah(perawatan)
            self.repo_kendaraan.ubah(kendaraan)

            self.view.tampilkan_pesan(
                f"Perawatan {perawatan.id} untuk kendaraan {kendaraan.id} tercatat ({format_rupiah(perawatan.biaya)})"
            )
            return perawatan
        except ValueError as e:
            self.view.tampilkan_pesan(f"Gagal: {e}")
            return None

    def lihat_perawatan(self):
        try:
            daftar = self.repo_perawatan.semua()
            if hasattr(self.view, "tampilkan_daftar_perawatan"):
                self.view.tampilkan_daftar_perawatan(daftar)
            return daftar
        except ValueError as e:
            self.view.tampilkan_pesan(f"Gagal: {e}")
            return []
