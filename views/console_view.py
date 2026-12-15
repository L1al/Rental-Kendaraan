from datetime import date, datetime
from views.base_view import BaseView


def _rupiah(nilai) -> str:
    try:
        angka = int(round(float(nilai)))
    except (TypeError, ValueError):
        angka = 0
    return "Rp" + f"{angka:,}".replace(",", ".")


def _tanggal_iso(nilai) -> str:
    if not nilai:
        return "-"
    if isinstance(nilai, datetime):
        return nilai.date().isoformat()
    if isinstance(nilai, date):
        return nilai.isoformat()
    return str(nilai)[:10]

class ConsoleView(BaseView):
    def _fmt_tgl(self, nilai) -> str:
        return _tanggal_iso(nilai)

    def _fmt_tgl(self, nilai) -> str:
        if not nilai:
            return "-"
        return tanggal(nilai, fmt="%Y-%m-%d")

    def tampilkan_pesan(self, pesan: str) -> None:
        teks = str(pesan)
        if teks.startswith("Gagal:"):
            print(f"[ERROR] {teks}")
        else:
            print(f"[INFO] {teks}")

    def minta_input(self, label: str) -> str:
        return input(label)

    def tampilkan_daftar_kendaraan(self, daftar: list) -> None:
        print("\n=== DAFTAR KENDARAAN ===")
        if not daftar:
            print("Tidak ada data kendaraan.")
            return
        for k in daftar:
            kid = getattr(k, "id", getattr(k, "id_kendaraan", "-"))
            jenis = getattr(k, "jenis", k.__class__.__name__)
            plat = getattr(k, "plat_nomor", "-")
            merek = getattr(k, "merek", "-")
            tarif = _rupiah(getattr(k, "harga_per_hari", 0))
            status = getattr(k, "status", "-")
            print(f"- [{kid}] {jenis} | {plat} | {merek} | {tarif}/hari | Status: {status}")

    def tampilkan_reservasi(self, reservasi) -> None:
        print("\n=== DETAIL RESERVASI ===")
        if not reservasi:
            print("Data reservasi tidak ditemukan.")
            return
        rid = getattr(reservasi, "id", getattr(reservasi, "id_reservasi", "-"))
        pel = getattr(reservasi, "pelanggan", None)
        ken = getattr(reservasi, "kendaraan", None)
        nama_pel = getattr(pel, "nama", "-") if pel else "-"
        info_ken = f"{getattr(ken, 'plat_nomor', '-')} ({getattr(ken, 'merek', '-')})" if ken else "-"
        tgl_mulai = _tanggal_iso(getattr(reservasi, "tgl_mulai", None))
        tgl_selesai = _tanggal_iso(getattr(reservasi, "tgl_selesai", None))
        estimasi = reservasi.estimasi_biaya() if hasattr(reservasi, "estimasi_biaya") else 0
        status = getattr(reservasi, "status", "-")
        print(f"ID          : {rid}")
        print(f"Pelanggan   : {nama_pel}")
        print(f"Kendaraan   : {info_ken}")
        print(f"Periode     : {tgl_mulai} s.d. {tgl_selesai}")
        print(f"Estimasi    : {_rupiah(estimasi)}")
        print(f"Status      : {status}")

    def tampilkan_daftar_pelanggan(self, daftar: list) -> None:
        print("\n=== DAFTAR PELANGGAN ===")
        if not daftar:
            print("Tidak ada data pelanggan.")
            return
        for p in daftar:
            pid = getattr(p, "id", getattr(p, "id_pelanggan", "-"))
            nama = getattr(p, "nama", "-")
            telp = getattr(p, "no_telepon", "-")
            sim = getattr(p, "no_sim", "-")
            alamat = getattr(p, "alamat", "-")
            print(f"- [{pid}] {nama} | Telp: {telp} | SIM: {sim} | {alamat}")

    def tampilkan_daftar_reservasi(self, daftar: list) -> None:
        print("\n=== DAFTAR RESERVASI ===")
        if not daftar:
            print("Tidak ada data reservasi.")
            return
        for r in daftar:
            rid = getattr(r, "id", getattr(r, "id_reservasi", "-"))
            pel = getattr(r, "pelanggan", None)
            ken = getattr(r, "kendaraan", None)
            nama_pel = getattr(pel, "nama", "-") if pel else "-"
            plat = getattr(ken, "plat_nomor", "-") if ken else "-"
            mulai = _tanggal_iso(getattr(r, "tgl_mulai", None))
            selesai = _tanggal_iso(getattr(r, "tgl_selesai", None))
            status = getattr(r, "status", "-")
            print(f"- [{rid}] {nama_pel} | {plat} | {mulai} s.d. {selesai} | Status: {status}")

    def tampilkan_daftar_sewa(self, daftar: list) -> None:
        print("\n=== DAFTAR SEWA ===")
        if not daftar:
            print("Tidak ada data sewa.")
            return
        for s in daftar:
            sid = getattr(s, "id", getattr(s, "id_sewa", "-"))
            pel = getattr(s, "pelanggan", None)
            ken = getattr(s, "kendaraan", None)
            nama_pel = getattr(pel, "nama", "-") if pel else "-"
            plat = getattr(ken, "plat_nomor", "-") if ken else "-"
            total = s.hitung_total() if hasattr(s, "hitung_total") else 0
            sisa = s.sisa_tagihan() if hasattr(s, "sisa_tagihan") else 0
            status = getattr(s, "status", "-")
            print(f"- [{sid}] {nama_pel} | {plat} | Total: {_rupiah(total)} | Sisa: {_rupiah(sisa)} | Status: {status}")

    def tampilkan_daftar_pembayaran(self, daftar: list) -> None:
        print("\n=== DAFTAR PEMBAYARAN ===")
        if not daftar:
            print("Tidak ada data pembayaran.")
            return
        for b in daftar:
            bid = getattr(b, "id", getattr(b, "id_bayar", "-"))
            tgl = _tanggal_iso(getattr(b, "tgl_bayar", None))
            metode = getattr(b, "metode", "-")
            jumlah = _rupiah(getattr(b, "jumlah", 0))
            print(f"- [{bid}] {tgl} | {metode} | {jumlah}")

    def tampilkan_struk(self, teks: str) -> None:
        print("\n=== STRUK PEMBAYARAN ===")
        print(teks or "")

    def tampilkan_daftar_denda(self, daftar: list) -> None:
        print("\n=== DAFTAR DENDA ===")
        if not daftar:
            print("Tidak ada data denda.")
            return
        for d in daftar:
            did = getattr(d, "id", getattr(d, "id_denda", "-"))
            jenis = getattr(d, "jenis", "-")
            nominal = _rupiah(getattr(d, "nominal", 0))
            print(f"- [{did}] {jenis} | {nominal}")

    def tampilkan_daftar_perawatan(self, daftar: list) -> None:
        print("\n=== DAFTAR PERAWATAN ===")
        if not daftar:
            print("Tidak ada data perawatan.")
            return
        for m in daftar:
            mid = getattr(m, "id", getattr(m, "id_perawatan", "-"))
            tgl = _tanggal_iso(getattr(m, "tanggal", None))
            jenis = getattr(m, "jenis", "-")
            biaya = _rupiah(getattr(m, "biaya", 0))
            print(f"- [{mid}] {tgl} | {jenis} | {biaya}")

    def tampilkan_laporan(self, data: dict) -> None:
        print("\n=== LAPORAN RINGKASAN ===")
        lap = data or {}
        print(f"Total Kendaraan     : {lap.get('jumlah_kendaraan', 0)}")
        print(f"Kendaraan Tersedia  : {lap.get('kendaraan_tersedia', 0)}")
        print(f"Jumlah Pelanggan    : {lap.get('jumlah_pelanggan', 0)}")
        print(f"Total Sewa          : {lap.get('total_sewa', 0)}")
        print(f"Sewa Berjalan       : {lap.get('sewa_berjalan', 0)}")
        print(f"Total Pendapatan    : {_rupiah(lap.get('total_pendapatan', 0))}")
        print(f"Total Denda         : {_rupiah(lap.get('total_denda', 0))}")
        terpopuler = lap.get("kendaraan_terpopuler", [])
        if terpopuler:
            print("Kendaraan Terpopuler:")
            for nama, jumlah in terpopuler:
                print(f"  - {nama}: {jumlah}")
