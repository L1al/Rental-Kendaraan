from controllers.base_controller import BaseController, format_rupiah
from models.perawatan import Perawatan


class PerawatanController(BaseController):
    """Mengatur pencatatan perawatan kendaraan dan penyelesaian perawatan."""

    def __init__(self, repo_perawatan, repo_kendaraan, view):
        super().__init__(view)
        self.repo_perawatan = repo_perawatan
        self.repo_kendaraan = repo_kendaraan

    def catat(self, id_kendaraan, tanggal, jenis, biaya, id_perawatan=None):
        try:
            id_k = self._bersihkan_teks(id_kendaraan)
            tgl = self._parse_tanggal(tanggal, default=None)
            jenis_bersih = self._bersihkan_teks(jenis)
            biaya_num = self._parse_float(biaya, "Biaya perawatan")

            id_p_input = self._bersihkan_teks(id_perawatan)
            id_p = (
                id_p_input
                if id_p_input
                else self._generate_id_otomatis(self.repo_perawatan, "M")
            )

            kendaraan = self.repo_kendaraan.cari(id_k)
            if kendaraan.status == "disewa":
                raise ValueError(
                    "Kendaraan sedang disewa sehingga tidak dapat ditambah perawatan"
                )

            perawatan = Perawatan(
                id_perawatan=id_p,
                tanggal=tgl,
                jenis=jenis_bersih,
                biaya=biaya_num,
                id_kendaraan=kendaraan.id,
            )
            kendaraan.tambah_perawatan(perawatan)
            kendaraan.ubah_status("perawatan")

            self.repo_perawatan.tambah(perawatan)
            self.repo_kendaraan.ubah(kendaraan)

            self._pesan_sukses(
                f"Perawatan {kendaraan.plat_nomor} dicatat ({format_rupiah(perawatan.biaya)})"
            )
            return perawatan
        except ValueError as e:
            self._pesan_gagal(e)
            return None

    def selesai_perawatan(self, id_kendaraan):
        try:
            id_k = self._bersihkan_teks(id_kendaraan)
            kendaraan = self.repo_kendaraan.cari(id_k)
            kendaraan.ubah_status("tersedia")
            self.repo_kendaraan.ubah(kendaraan)
            self._pesan_sukses(f"{kendaraan.plat_nomor} kembali tersedia")
            return kendaraan
        except ValueError as e:
            self._pesan_gagal(e)
            return None

    def lihat_perawatan(self):
        try:
            daftar = self.repo_perawatan.semua()
            self.view.tampilkan_daftar_perawatan(daftar)
            return daftar
        except ValueError as e:
            self._pesan_gagal(e)
            return []
