from models.kendaraan import Mobil, Motor


class KendaraanController:
    """Mengatur alur CRUD kendaraan. Repository dan View diberikan lewat constructor."""

    def __init__(self, repo, view):
        self.repo = repo
        self.view = view

    def tambah_kendaraan(self, kendaraan):
        try:
            self.repo.tambah(kendaraan)
            pesan = f"Berhasil menambah {kendaraan.jenis} {kendaraan.plat_nomor}"
        except ValueError as e:
            pesan = f"Gagal: {e}"
        self.view.tampilkan_pesan(pesan)

    def tambah_kendaraan_dari_input(
        self,
        jenis,
        id_kendaraan,
        plat_nomor,
        merek,
        tahun,
        harga_per_hari,
        jumlah_kursi=None,
        transmisi=None,
        kapasitas_cc=None,
        jenis_motor=None,
    ):
        try:
            tahun_int = int(tahun)
            harga_num = float(harga_per_hari)
            jenis_bersih = (jenis or "").strip().lower()

            if jenis_bersih == "mobil":
                if jumlah_kursi is None or str(jumlah_kursi).strip() == "":
                    raise ValueError("Jumlah kursi wajib diisi untuk mobil")
                if not transmisi or not str(transmisi).strip():
                    raise ValueError("Transmisi wajib diisi untuk mobil")
                kendaraan = Mobil(
                    id_kendaraan=id_kendaraan,
                    plat_nomor=plat_nomor,
                    merek=merek,
                    tahun=tahun_int,
                    harga_per_hari=harga_num,
                    jumlah_kursi=int(jumlah_kursi),
                    transmisi=str(transmisi).strip(),
                )
            elif jenis_bersih == "motor":
                if kapasitas_cc is None or str(kapasitas_cc).strip() == "":
                    raise ValueError("Kapasitas CC wajib diisi untuk motor")
                if not jenis_motor or not str(jenis_motor).strip():
                    raise ValueError("Jenis motor wajib diisi untuk motor")
                kendaraan = Motor(
                    id_kendaraan=id_kendaraan,
                    plat_nomor=plat_nomor,
                    merek=merek,
                    tahun=tahun_int,
                    harga_per_hari=harga_num,
                    kapasitas_cc=int(kapasitas_cc),
                    jenis_motor=str(jenis_motor).strip(),
                )
            else:
                raise ValueError(f"Jenis kendaraan tidak valid: {jenis}")

            self.tambah_kendaraan(kendaraan)
        except ValueError as e:
            self.view.tampilkan_pesan(f"Gagal: {e}")

    def lihat_kendaraan(self):
        self.view.tampilkan_daftar_kendaraan(self.repo.semua())

    def cari_tersedia(self, jenis=None):
        self.view.tampilkan_daftar_kendaraan(self.repo.cari_tersedia(jenis))

    def ubah_kendaraan(
        self,
        id_kendaraan,
        plat_nomor,
        merek,
        tahun,
        harga_per_hari,
        **detail_jenis,
    ):
        try:
            lama = self.repo.cari(id_kendaraan)
            tahun_int = int(tahun)
            harga_num = float(harga_per_hari)

            if lama.jenis == "Mobil":
                kursi_raw = detail_jenis.get("jumlah_kursi", lama.jumlah_kursi)
                transmisi_raw = detail_jenis.get("transmisi", lama.transmisi)
                if kursi_raw is None or str(kursi_raw).strip() == "":
                    raise ValueError("Jumlah kursi wajib diisi untuk mobil")
                if not transmisi_raw or not str(transmisi_raw).strip():
                    raise ValueError("Transmisi wajib diisi untuk mobil")

                baru = Mobil(
                    id_kendaraan=lama.id,
                    plat_nomor=plat_nomor,
                    merek=merek,
                    tahun=tahun_int,
                    harga_per_hari=harga_num,
                    jumlah_kursi=int(kursi_raw),
                    transmisi=str(transmisi_raw).strip(),
                )
            elif lama.jenis == "Motor":
                cc_raw = detail_jenis.get("kapasitas_cc", lama.kapasitas_cc)
                jenis_motor_raw = detail_jenis.get("jenis_motor", lama.jenis_motor)
                if cc_raw is None or str(cc_raw).strip() == "":
                    raise ValueError("Kapasitas CC wajib diisi untuk motor")
                if not jenis_motor_raw or not str(jenis_motor_raw).strip():
                    raise ValueError("Jenis motor wajib diisi untuk motor")

                baru = Motor(
                    id_kendaraan=lama.id,
                    plat_nomor=plat_nomor,
                    merek=merek,
                    tahun=tahun_int,
                    harga_per_hari=harga_num,
                    kapasitas_cc=int(cc_raw),
                    jenis_motor=str(jenis_motor_raw).strip(),
                )
            else:
                raise ValueError(f"Jenis kendaraan tidak didukung: {lama.jenis}")

            baru.ubah_status(lama.status)
            self.repo.ubah(baru)
            pesan = f"Kendaraan {baru.id} ({baru.plat_nomor}) berhasil diperbarui"
        except ValueError as e:
            pesan = f"Gagal: {e}"
        self.view.tampilkan_pesan(pesan)

    def hapus_kendaraan(self, id_kendaraan):
        try:
            self.repo.hapus(id_kendaraan)
            pesan = f"Kendaraan {id_kendaraan} berhasil dihapus"
        except ValueError as e:
            pesan = f"Gagal: {e}"
        self.view.tampilkan_pesan(pesan)

    def hitung_tarif(self, id_kendaraan, jumlah_hari):
        try:
            hari_int = int(jumlah_hari)
            k = self.repo.cari(id_kendaraan)
            total = k.hitung_tarif(hari_int)
            pesan = (
                f"Tarif {k.jenis} {k.merek} selama {hari_int} hari = "
                f"Rp{total:,.0f}".replace(",", ".")
            )
        except ValueError as e:
            pesan = f"Gagal: {e}"
        self.view.tampilkan_pesan(pesan)
