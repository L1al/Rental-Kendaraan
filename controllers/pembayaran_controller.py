from datetime import date


def format_rupiah(nilai):
    return f"Rp{float(nilai):,.0f}".replace(",", ".")


class PembayaranController:
    def __init__(self, repo_pembayaran, repo_sewa, view):
        self.repo_pembayaran = repo_pembayaran
        self.repo_sewa = repo_sewa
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
    def _generate_id_otomatis(repo, awalan="BYR"):
        angka_terbesar = 0
        if repo is not None:
            for item in repo.semua():
                id_str = str(
                    getattr(item, "id", "") or getattr(item, "id_bayar", "")
                )
                if id_str.startswith(awalan):
                    bagian_angka = id_str[len(awalan) :]
                    if bagian_angka.isdigit():
                        angka_terbesar = max(angka_terbesar, int(bagian_angka))
        return f"{awalan}{angka_terbesar + 1:02d}"

    def proses_pembayaran(
        self, id_sewa, jumlah, metode, id_bayar=None, tgl_bayar=None
    ):
        try:
            id_s = self._bersihkan_teks(id_sewa)
            id_b_input = self._bersihkan_teks(id_bayar)
            id_b = (
                id_b_input
                if id_b_input
                else self._generate_id_otomatis(self.repo_pembayaran, "BYR")
            )
            metode_bersih = self._bersihkan_teks(metode)
            tanggal_bayar = self._parse_tanggal(tgl_bayar, default=date.today())

            sewa = self.repo_sewa.cari(id_s)
            pembayaran = sewa.catat_pembayaran(
                id_b, jumlah, metode_bersih, tanggal_bayar
            )

            self.repo_pembayaran.tambah(pembayaran)
            self.repo_sewa.ubah(sewa)

            self.view.tampilkan_pesan(
                f"Pembayaran {pembayaran.id} berhasil ({format_rupiah(pembayaran.jumlah)})"
            )
            if hasattr(self.view, "tampilkan_pesan"):
                self.view.tampilkan_pesan(pembayaran.buat_struk())
            return pembayaran
        except ValueError as e:
            self.view.tampilkan_pesan(f"Gagal: {e}")
            return None

    def lihat_pembayaran(self):
        try:
            daftar = self.repo_pembayaran.semua()
            if hasattr(self.view, "tampilkan_daftar_pembayaran"):
                self.view.tampilkan_daftar_pembayaran(daftar)
            return daftar
        except ValueError as e:
            self.view.tampilkan_pesan(f"Gagal: {e}")
            return []
