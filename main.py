from datetime import date

from models.kendaraan import Mobil, Motor
from models.pelanggan import Pelanggan
from models.repository import KendaraanRepository, PelangganRepository, ReservasiRepository
from views.console_view import ConsoleView
from controllers.kendaraan_controller import KendaraanController
from controllers.reservasi_controller import ReservasiController

def main():
    view = ConsoleView()
    repo_kendaraan = KendaraanRepository()
    repo_pelanggan = PelangganRepository()
    repo_reservasi = ReservasiRepository()

    kc = KendaraanController(repo_kendaraan, view)
    rc = ReservasiController(repo_reservasi, repo_pelanggan, repo_kendaraan, view)

    print("\n### 1. TAMBAH KENDARAAN (Create)")
    kc.tambah_kendaraan(Mobil("K01", "DT 1234 AB", "Avanza", 2021, 350000, 7, "Manual"))
    kc.tambah_kendaraan(Mobil("K02", "DT 5678 CD", "Brio", 2022, 300000, 5, "Matic"))
    kc.tambah_kendaraan(Motor("K03", "DT 1111 EF", "Vario", 2023, 80000, 125, "Matic"))
    kc.tambah_kendaraan(Motor("K04", "DT 2222 GH", "NMAX", 2022, 120000, 155, "Matic"))
    kc.tambah_kendaraan(Motor("K03", "DT 9999 ZZ", "Beat", 2020, 70000, 110, "Matic"))  # ID duplikat

    print("\n### 2. LIHAT SEMUA KENDARAAN (Read)")
    kc.lihat_kendaraan()

    print("\n### 3. POLIMORFISME: hitung_tarif() berbeda tiap jenis (3 hari)")
    kc.hitung_tarif("K01", 3)   # Mobil: dasar + asuransi 5%
    kc.hitung_tarif("K03", 3)   # Motor: diskon 10% (>= 3 hari)
    kc.hitung_tarif("K03", 0)   # validasi: hari tidak valid

    print("\n### 4. DAFTAR PELANGGAN & RESERVASI")
    repo_pelanggan.tambah(Pelanggan("P01", "Hilal", "Kendari", "081234567890", "SIM-001"))
    rc.buat_reservasi("R01", "P01", "K01", date(2026, 12, 20), date(2026, 12, 22))
    rc.buat_reservasi("R02", "P01", "K03", date(2026, 12, 25), date(2026, 12, 24))  # tanggal salah
    rc.buat_reservasi("R03", "P99", "K03", date(2026, 12, 20), date(2026, 12, 21))  # pelanggan tidak ada

    print("\n### 5. PENCARIAN: motor yang tersedia")
    kc.cari_tersedia("motor")

    print("\n### 6. HAPUS KENDARAAN (Delete)")
    kc.hapus_kendaraan("K04")
    kc.hapus_kendaraan("K99")
    kc.lihat_kendaraan()
if __name__ == "__main__":
    main()
