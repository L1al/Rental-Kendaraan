import unittest
from datetime import date, timedelta

from controllers.kendaraan_controller import KendaraanController
from controllers.pelanggan_controller import PelangganController
from controllers.reservasi_controller import ReservasiController
from controllers.sewa_controller import SewaController
from models.kendaraan import Mobil, Motor
from models.pelanggan import Pelanggan
from models.repository import (
    KendaraanRepository,
    PelangganRepository,
    ReservasiRepository,
    SewaRepository,
)


class DummyView:
    """View tiruan untuk menangkap pesan dan data dari Controller."""

    def __init__(self):
        self.pesan_terakhir = None
        self.riwayat_pesan = []
        self.daftar_kendaraan = None
        self.daftar_pelanggan = None
        self.daftar_sewa = None
        self.reservasi_terakhir = None
        self.pelanggan_terakhir = None
        self.sewa_terakhir = None

    def tampilkan_pesan(self, pesan):
        self.pesan_terakhir = pesan
        self.riwayat_pesan.append(pesan)

    def tampilkan_daftar_kendaraan(self, daftar):
        self.daftar_kendaraan = daftar

    def tampilkan_daftar_pelanggan(self, daftar):
        self.daftar_pelanggan = daftar

    def tampilkan_daftar_sewa(self, daftar):
        self.daftar_sewa = daftar

    def tampilkan_reservasi(self, reservasi):
        self.reservasi_terakhir = reservasi

    def tampilkan_pelanggan(self, pelanggan):
        self.pelanggan_terakhir = pelanggan

    def tampilkan_sewa(self, sewa):
        self.sewa_terakhir = sewa


class TestSemuaController(unittest.TestCase):
    def setUp(self):
        self.repo_k = KendaraanRepository()
        self.repo_p = PelangganRepository()
        self.repo_r = ReservasiRepository()
        self.repo_s = SewaRepository()
        self.view = DummyView()

        self.kc = KendaraanController(self.repo_k, self.view)
        self.pc = PelangganController(self.repo_p, self.view)
        self.rc = ReservasiController(
            self.repo_r, self.repo_p, self.repo_k, self.view
        )
        self.sc = SewaController(
            self.repo_s, self.repo_r, self.repo_k, self.view, self.repo_p
        )

        self.mobil = Mobil("K01", "dt 1234 aa", "Avanza", 2022, 300000, 7, "Manual")
        self.motor = Motor("K02", "dt 5678 bb", "Vario", 2023, 100000, 150, "Matic")
        self.pelanggan = Pelanggan(
            "P01", "Budi", "Jl. Merdeka", "08123456789", "SIM123"
        )
        self.repo_p.tambah(self.pelanggan)

    # --- Pengujian KendaraanController ---

    def test_tambah_dari_input_mentah_mobil_dan_motor(self):
        self.kc.tambah_kendaraan_dari_input(
            jenis="Mobil",
            id_kendaraan="K10",
            plat_nomor="dt 1111 xx",
            merek="Brio",
            tahun="2024",
            harga_per_hari="250000",
            jumlah_kursi="5",
            transmisi="AT",
        )
        self.assertIn(
            "Berhasil menambah Mobil DT 1111 XX", self.view.pesan_terakhir
        )

        self.kc.tambah_kendaraan_dari_input(
            jenis="Motor",
            id_kendaraan="K11",
            plat_nomor="dt 2222 yy",
            merek="NMAX",
            tahun="2024",
            harga_per_hari="120000",
            kapasitas_cc="155",
            jenis_motor="Matic",
        )
        self.assertIn(
            "Berhasil menambah Motor DT 2222 YY", self.view.pesan_terakhir
        )

    def test_ubah_kendaraan_dan_pertahankan_status_disewa(self):
        self.kc.tambah_kendaraan(self.mobil)
        besok = (date.today() + timedelta(days=1)).isoformat()
        lusa = (date.today() + timedelta(days=3)).isoformat()
        self.rc.buat_reservasi("R01", "P01", "K01", besok, lusa)

        k = self.repo_k.cari("K01")
        k.ubah_status("disewa")
        self.repo_k.ubah(k)

        self.kc.ubah_kendaraan(
            id_kendaraan="K01",
            plat_nomor="dt 9999 zz",
            merek="Avanza Veloz",
            tahun="2023",
            harga_per_hari="350000",
            jumlah_kursi="7",
            transmisi="CVT",
        )
        self.assertIn("berhasil diperbarui", self.view.pesan_terakhir)

        updated = self.repo_k.cari("K01")
        self.assertEqual(updated.plat_nomor, "DT 9999 ZZ")
        self.assertEqual(updated.merek, "Avanza Veloz")
        self.assertEqual(updated.status, "disewa")

    def test_gagal_ubah_kendaraan_tidak_ditemukan(self):
        self.kc.ubah_kendaraan(
            id_kendaraan="K999",
            plat_nomor="dt 0000 aa",
            merek="Xenia",
            tahun="2022",
            harga_per_hari="250000",
            jumlah_kursi="7",
            transmisi="Manual",
        )
        self.assertTrue(self.view.pesan_terakhir.startswith("Gagal:"))

    def test_hitung_tarif_mobil_dan_motor(self):
        self.kc.tambah_kendaraan(self.mobil)
        self.kc.tambah_kendaraan(self.motor)

        self.kc.hitung_tarif("K01", "2")
        self.assertIn("Rp630.000", self.view.pesan_terakhir)

        self.kc.hitung_tarif("K02", "3")
        self.assertIn("Rp270.000", self.view.pesan_terakhir)

    def test_hapus_kendaraan(self):
        self.kc.tambah_kendaraan(self.mobil)
        self.kc.hapus_kendaraan("K01")
        self.assertIn("berhasil dihapus", self.view.pesan_terakhir)

        self.kc.hapus_kendaraan("K01")
        self.assertTrue(self.view.pesan_terakhir.startswith("Gagal:"))

    # --- Pengujian ReservasiController ---

    def test_buat_reservasi_dengan_string_tanggal_iso(self):
        self.kc.tambah_kendaraan(self.mobil)
        tgl_mulai = (date.today() + timedelta(days=1)).isoformat()
        tgl_selesai = (date.today() + timedelta(days=2)).isoformat()

        self.rc.buat_reservasi("R01", "P01", "K01", tgl_mulai, tgl_selesai)
        self.assertEqual(self.view.pesan_terakhir, "Reservasi berhasil dibuat")
        self.assertIsNotNone(self.view.reservasi_terakhir)
        self.assertEqual(self.view.reservasi_terakhir.jumlah_hari, 2)

    def test_gagal_reservasi_format_tanggal_salah(self):
        self.kc.tambah_kendaraan(self.mobil)
        self.rc.buat_reservasi("R02", "P01", "K01", "20-12-2026", "22-12-2026")
        self.assertTrue(self.view.pesan_terakhir.startswith("Gagal:"))

    def test_gagal_reservasi_tanggal_selesai_sebelum_mulai(self):
        self.kc.tambah_kendaraan(self.mobil)
        besok = (date.today() + timedelta(days=1)).isoformat()
        hari_ini = date.today().isoformat()

        self.rc.buat_reservasi("R03", "P01", "K01", besok, hari_ini)
        self.assertTrue(self.view.pesan_terakhir.startswith("Gagal:"))

    def test_batalkan_reservasi_dan_gagal_batal_dua_kali(self):
        self.kc.tambah_kendaraan(self.mobil)
        besok = date.today() + timedelta(days=1)
        lusa = date.today() + timedelta(days=2)

        self.rc.buat_reservasi("R04", "P01", "K01", besok, lusa)
        self.rc.batalkan_reservasi("R04")
        self.assertIn("dibatalkan", self.view.pesan_terakhir)

        self.rc.batalkan_reservasi("R04")
        self.assertTrue(self.view.pesan_terakhir.startswith("Gagal:"))

    # --- Pengujian PelangganController ---

    def test_tambah_lihat_ubah_dan_hapus_pelanggan(self):
        self.pc.tambah_pelanggan(
            "P02", "Sari", "Jl. Diponegoro", "08987654321", "SIM456"
        )
        self.assertIn("Berhasil menambah pelanggan Sari", self.view.pesan_terakhir)

        daftar = self.pc.lihat_semua_pelanggan()
        self.assertEqual(len(daftar), 2)

        self.pc.ubah_pelanggan(
            "P02", "Sari Wijaya", "Jl. Ahmad Yani", "08987654321", "SIM456"
        )
        self.assertIn("berhasil diperbarui", self.view.pesan_terakhir)
        self.assertEqual(self.repo_p.cari("P02").nama, "Sari Wijaya")

        self.pc.hapus_pelanggan("P02")
        self.assertIn("berhasil dihapus", self.view.pesan_terakhir)

    def test_gagal_pelanggan_tidak_ditemukan(self):
        self.pc.cari_pelanggan("P999")
        self.assertTrue(self.view.pesan_terakhir.startswith("Gagal:"))

    # --- Pengujian SewaController ---

    def test_mulai_hitung_dan_selesaikan_sewa(self):
        self.kc.tambah_kendaraan(self.mobil)
        besok = date.today() + timedelta(days=1)
        lusa = date.today() + timedelta(days=3)  # 2 hari: 2 * 300.000 + 5% = 630.000

        self.rc.buat_reservasi("R10", "P01", "K01", besok, lusa)
        self.sc.mulai_sewa_dari_reservasi("S10", "R10")
        self.assertIn("berhasil dimulai", self.view.pesan_terakhir)
        self.assertEqual(self.repo_k.cari("K01").status, "disewa")

        total = self.sc.hitung_total_sewa("S10")
        self.assertEqual(total, 630000)
        self.assertIn("Rp630.000", self.view.pesan_terakhir)

        self.sc.selesaikan_sewa("S10", status_kendaraan_akhir="tersedia")
        self.assertIn("berhasil diselesaikan", self.view.pesan_terakhir)
        self.assertEqual(self.repo_k.cari("K01").status, "tersedia")


if __name__ == "__main__":
    unittest.main(verbosity=2)
