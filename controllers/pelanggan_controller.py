from models.pelanggan import Pelanggan


def format_rupiah(nilai):
    return f"Rp{float(nilai):,.0f}".replace(",", ".")


class PelangganController:
    def __init__(self, repo, view):
        self.repo = repo
        self.view = view

    @staticmethod
    def _bersihkan_teks(nilai):
        return nilai.strip() if isinstance(nilai, str) else ""

    @staticmethod
    def _generate_id_otomatis(repo, awalan="P"):
        angka_terbesar = 0
        if repo is not None:
            for item in repo.semua():
                id_str = str(
                    getattr(item, "id", "") or getattr(item, "id_pelanggan", "")
                )
                if id_str.startswith(awalan):
                    bagian_angka = id_str[len(awalan) :]
                    if bagian_angka.isdigit():
                        angka_terbesar = max(angka_terbesar, int(bagian_angka))
        return f"{awalan}{angka_terbesar + 1:02d}"

    def daftar(self, data: dict):
        try:
            if not isinstance(data, dict):
                raise ValueError("Data pelanggan tidak valid")

            id_input = self._bersihkan_teks(data.get("id_pelanggan", ""))
            id_pelanggan = (
                id_input if id_input else self._generate_id_otomatis(self.repo, "P")
            )
            nama = self._bersihkan_teks(data.get("nama", ""))
            alamat = self._bersihkan_teks(data.get("alamat", ""))
            no_telepon = self._bersihkan_teks(data.get("no_telepon", ""))
            no_sim = self._bersihkan_teks(data.get("no_sim", ""))

            pelanggan = Pelanggan(id_pelanggan, nama, alamat, no_telepon, no_sim)
            self.repo.tambah(pelanggan)
            self.view.tampilkan_pesan(f"Pelanggan {pelanggan.nama} berhasil didaftarkan")
            if hasattr(self.view, "tampilkan_pelanggan"):
                self.view.tampilkan_pelanggan(pelanggan)
            return pelanggan
        except ValueError as e:
            self.view.tampilkan_pesan(f"Gagal: {e}")
            return None

    def lihat_pelanggan(self):
        try:
            daftar = self.repo.semua()
            self.view.tampilkan_daftar_pelanggan(daftar)
            return daftar
        except ValueError as e:
            self.view.tampilkan_pesan(f"Gagal: {e}")
            return []
