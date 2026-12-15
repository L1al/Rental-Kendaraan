from views.base_view import BaseView


def rupiah(angka):
    return "Rp{:,.0f}".format(angka).replace(",", ".")


class ConsoleView(BaseView):
    def tampilkan_daftar_kendaraan(self, daftar):
        print("=" * 62)
        print(f"{'ID':<6}{'Jenis':<8}{'Plat':<12}{'Merek':<12}{'Tarif/hari':<14}{'Status'}")
        print("-" * 62)
        for k in daftar:
            print(f"{k.id:<6}{k.jenis:<8}{k.plat_nomor:<12}{k.merek:<12}"
                  f"{rupiah(k.harga_per_hari):<14}{k.status}")
        print("=" * 62)

    def tampilkan_reservasi(self, r):
        print("--- RESERVASI ---")
        print(f"ID         : {r.id}")
        print(f"Pelanggan  : {r.pelanggan.nama}")
        print(f"Kendaraan  : {r.kendaraan.jenis} {r.kendaraan.merek} ({r.kendaraan.plat_nomor})")
        print(f"Periode    : {r.tgl_mulai} s.d. {r.tgl_selesai} ({r.jumlah_hari} hari)")
        print(f"Est. biaya : {rupiah(r.estimasi_biaya())}")
        print(f"Status     : {r.status}")

    def tampilkan_pesan(self, pesan):
        print(">>", pesan)

    def minta_input(self, label):
        return input(f"{label}: ")
