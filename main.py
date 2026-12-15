from datetime import date

from controllers import (
    KendaraanController,
    LaporanController,
    PelangganController,
    PembayaranController,
    PerawatanController,
    ReservasiController,
    SewaController,
)
from models.kendaraan import Mobil, Motor
from models.repository import (
    DendaRepository,
    KendaraanRepository,
    PelangganRepository,
    PembayaranRepository,
    PerawatanRepository,
    ReservasiRepository,
    SewaRepository,
)
from views.console_view import ConsoleView


def main():
    view = ConsoleView()

    repo_kendaraan = KendaraanRepository()
    repo_pelanggan = PelangganRepository()
    repo_reservasi = ReservasiRepository()
    repo_sewa = SewaRepository(pelanggan_repo=repo_pelanggan)
    repo_pembayaran = PembayaranRepository()
    repo_denda = DendaRepository()
    repo_perawatan = PerawatanRepository()

    kc = KendaraanController(repo_kendaraan, view)
    pc = PelangganController(repo_pelanggan, view)
    rc = ReservasiController(repo_reservasi, repo_pelanggan, repo_kendaraan, view)
    sc = SewaController(
        repo_sewa, repo_reservasi, repo_kendaraan, repo_denda, view
    )
    byc = PembayaranController(repo_sewa, repo_pembayaran, view)
    prc = PerawatanController(repo_perawatan, repo_kendaraan, view)
    lc = LaporanController(
        repo_sewa, repo_denda, repo_kendaraan, repo_pelanggan, view
    )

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
    pc.daftar({
        "id_pelanggan": "P01",
        "nama": "Hilal",
        "alamat": "Kendari",
        "no_telepon": "081234567890",
        "no_sim": "SIM-001",
    })
    rc.buat_reservasi("R01", "P01", "K01", date(2026, 12, 20), date(2026, 12, 22))
    rc.buat_reservasi("R02", "P01", "K03", date(2026, 12, 25), date(2026, 12, 24))  # tanggal salah
    rc.buat_reservasi("R03", "P99", "K03", date(2026, 12, 20), date(2026, 12, 21))  # pelanggan tidak ada
    rc.lihat_reservasi()

    print("\n### 5. PROSES SEWA & PEMBAYARAN")
    sewa = sc.proses_sewa("R01", "Budi", date(2026, 12, 20))
    if sewa is not None:
        byc.bayar(sewa.id, 500000, "transfer", date(2026, 12, 20))
        byc.bayar(sewa.id, 999999999, "tunai", date(2026, 12, 20))  # melebihi sisa tagihan
    sc.lihat_sewa()
    byc.lihat_pembayaran()

    print("\n### 6. PENGEMBALIAN KENDARAAN (terlambat 1 hari -> kena denda)")
    sc.proses_pengembalian("S01", date(2026, 12, 23))
    sc.lihat_sewa()
    lc.lihat_denda()

    print("\n### 7. PERAWATAN KENDARAAN")
    prc.catat("K04", date(2026, 12, 16), "Ganti oli", 150000)
    prc.catat("K01", date(2026, 12, 16), "Cek rem", 100000)  # K01 sedang disewa
    prc.selesai_perawatan("K04")
    prc.lihat_perawatan()

    print("\n### 8. PENCARIAN, HAPUS & LAPORAN")
    kc.cari_tersedia("motor")
    kc.hapus_kendaraan("K04")
    kc.hapus_kendaraan("K99")
    kc.lihat_kendaraan()
    sc.riwayat_pelanggan("P01")
    lc.ringkasan()


if __name__ == "__main__":
    main()
