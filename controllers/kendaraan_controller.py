from controllers.base_controller import BaseController, format_rupiah
from models.kendaraan import Mobil, Motor


class KendaraanController(BaseController):
    """Mengatur alur data Kendaraan antara Repository dan View."""

    def __init__(self, repo, view):
        super().__init__(view)
        self.repo = repo

    def tambah_kendaraan(self, kendaraan):
        try:
            if kendaraan is None:
                raise ValueError("Data kendaraan tidak boleh kosong")
            self.repo.tambah(kendaraan)
            self._pesan_sukses(f"Berhasil menambah {kendaraan.jenis} {kendaraan.plat_nomor}")
            return kendaraan
        except ValueError as e:
            self._pesan_gagal(e)
            return None

    def tambah_dari_form(self, data: dict):
        try:
            if not isinstance(data, dict):
                raise ValueError("Data form kendaraan tidak valid")

            jenis = self._bersihkan_teks(data.get("jenis", "")).lower()
            id_input = self._bersihkan_teks(data.get("id_kendaraan", ""))
            id_kendaraan = (
                id_input if id_input else self._generate_id_otomatis(self.repo, "K")
            )
            plat_nomor = self._bersihkan_teks(data.get("plat_nomor", ""))
            merek = self._bersihkan_teks(data.get("merek", ""))
            tahun = self._parse_int(data.get("tahun"), "Tahun")
            harga_per_hari = self._parse_float(
                data.get("harga_per_hari"), "Harga per hari"
            )

            if jenis == "mobil":
                jumlah_kursi = self._parse_int(
                    data.get("jumlah_kursi"), "Jumlah kursi"
                )
                transmisi = self._bersihkan_teks(data.get("transmisi", ""))
                kendaraan = Mobil(
                    id_kendaraan=id_kendaraan,
                    plat_nomor=plat_nomor,
                    merek=merek,
                    tahun=tahun,
                    harga_per_hari=harga_per_hari,
                    jumlah_kursi=jumlah_kursi,
                    transmisi=transmisi,
                )
            elif jenis == "motor":
                kapasitas_cc = self._parse_int(
                    data.get("kapasitas_cc"), "Kapasitas CC"
                )
                jenis_motor = self._bersihkan_teks(data.get("jenis_motor", ""))
                kendaraan = Motor(
                    id_kendaraan=id_kendaraan,
                    plat_nomor=plat_nomor,
                    merek=merek,
                    tahun=tahun,
                    harga_per_hari=harga_per_hari,
                    kapasitas_cc=kapasitas_cc,
                    jenis_motor=jenis_motor,
                )
            else:
                raise ValueError(f"Jenis kendaraan tidak valid: {data.get('jenis')}")

            self.repo.tambah(kendaraan)
            self._pesan_sukses(
                f"Berhasil menambah {kendaraan.jenis} {kendaraan.plat_nomor}"
            )
            return kendaraan
        except ValueError as e:
            self._pesan_gagal(e)
            return None

    def lihat_kendaraan(self):
        try:
            daftar = self.repo.semua()
            self.view.tampilkan_daftar_kendaraan(daftar)
            return daftar
        except ValueError as e:
            self._pesan_gagal(e)
            return []

    def cari_tersedia(self, jenis=None):
        try:
            jenis_bersih = self._bersihkan_teks(jenis) or None
            daftar = self.repo.cari_tersedia(jenis_bersih)
            self.view.tampilkan_daftar_kendaraan(daftar)
            return daftar
        except ValueError as e:
            self._pesan_gagal(e)
            return []

    def ubah_kendaraan(self, id_kendaraan, perubahan: dict):
        try:
            id_k = self._bersihkan_teks(id_kendaraan)
            kendaraan = self.repo.cari(id_k)
            p = perubahan or {}

            merek_val = self._bersihkan_teks(p.get("merek", ""))
            merek_baru = merek_val if merek_val else None
            tahun_baru = self._parse_int(
                p.get("tahun"), "Tahun", wajib=False, default=None
            )
            harga_baru = self._parse_float(
                p.get("harga_per_hari"), "Harga per hari", wajib=False, default=None
            )

            kendaraan.ubah_data(
                merek=merek_baru,
                tahun=tahun_baru,
                harga_per_hari=harga_baru,
            )
            self.repo.ubah(kendaraan)
            self._pesan_sukses(f"Kendaraan {kendaraan.plat_nomor} berhasil diperbarui")
            return kendaraan
        except ValueError as e:
            self._pesan_gagal(e)
            return None

    def hapus_kendaraan(self, id_kendaraan):
        try:
            id_k = self._bersihkan_teks(id_kendaraan)
            self.repo.hapus(id_k)
            self._pesan_sukses(f"Kendaraan {id_k} berhasil dihapus")
            return True
        except ValueError as e:
            self._pesan_gagal(e)
            return False

    def hitung_tarif(self, id_kendaraan, jumlah_hari):
        try:
            id_k = self._bersihkan_teks(id_kendaraan)
            hari_int = self._parse_int(jumlah_hari, "Jumlah hari")
            kendaraan = self.repo.cari(id_k)
            total = kendaraan.hitung_tarif(hari_int)
            self._pesan_sukses(
                f"Tarif {kendaraan.jenis} {kendaraan.merek} selama {hari_int} hari = {format_rupiah(total)}"
            )
            return total
        except ValueError as e:
            self._pesan_gagal(e)
            return None
