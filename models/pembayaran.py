from datetime import date


class Pembayaran:
    """Model pembayaran yang memiliki relasi Composition dengan Sewa."""

    METODE_VALID = {"tunai", "transfer", "qris"}

    def __init__(
        self,
        id_bayar,
        jumlah,
        metode,
        tgl_bayar=None,
        id_sewa=None,
        info_transaksi=None,
    ):
        if not id_bayar or not str(id_bayar).strip():
            raise ValueError("ID pembayaran tidak boleh kosong")

        jumlah_float = float(jumlah)
        if jumlah_float <= 0:
            raise ValueError("Jumlah pembayaran harus lebih dari 0")

        metode_norm = str(metode).strip().lower() if metode is not None else ""
        if metode_norm not in self.METODE_VALID:
            raise ValueError("Metode pembayaran harus tunai, transfer, atau qris")

        tanggal = tgl_bayar if tgl_bayar is not None else date.today()
        if not isinstance(tanggal, date):
            raise ValueError("Tanggal bayar harus berupa objek date")

        self.__id_bayar = str(id_bayar).strip()
        self.__jumlah = jumlah_float
        self.__metode = metode_norm
        self.__tgl_bayar = tanggal
        self.__id_sewa = str(id_sewa).strip() if id_sewa else None
        self.__info_transaksi = dict(info_transaksi) if info_transaksi else {}
        self.__lunas = False

    @property
    def id(self):
        return self.__id_bayar

    @property
    def id_bayar(self):
        return self.__id_bayar

    @property
    def jumlah(self):
        return self.__jumlah

    @property
    def metode(self):
        return self.__metode

    @property
    def tgl_bayar(self):
        return self.__tgl_bayar

    @property
    def id_sewa(self):
        return self.__id_sewa

    def proses_bayar(self):
        if self.__jumlah <= 0:
            raise ValueError("Jumlah pembayaran harus lebih dari 0")
        if self.__metode not in self.METODE_VALID:
            raise ValueError("Metode pembayaran harus tunai, transfer, atau qris")
        self.__lunas = True
        return True

    def _format_rupiah(self, nilai):
        return f"Rp{float(nilai):,.0f}".replace(",", ".")

    def buat_struk(self):
        pelanggan = self.__info_transaksi.get("pelanggan", "-")
        kendaraan = self.__info_transaksi.get("kendaraan", "-")
        total_tagihan = self.__info_transaksi.get("total_tagihan")
        sisa_tagihan = self.__info_transaksi.get("sisa_tagihan")

        garis = "=" * 38
        baris = [
            garis,
            "     STRUK PEMBAYARAN RENTAL",
            garis,
            f"ID Bayar      : {self.__id_bayar}",
            f"ID Sewa       : {self.__id_sewa or '-'}",
            f"Tanggal Bayar : {self.__tgl_bayar.isoformat()}",
            f"Pelanggan     : {pelanggan}",
            f"Kendaraan     : {kendaraan}",
            f"Metode        : {self.__metode.upper()}",
            f"Jumlah Bayar  : {self._format_rupiah(self.__jumlah)}",
        ]
        if total_tagihan is not None:
            baris.append(f"Total Tagihan : {self._format_rupiah(total_tagihan)}")
        if sisa_tagihan is not None:
            baris.append(f"Sisa Tagihan  : {self._format_rupiah(sisa_tagihan)}")
        baris.append(garis)
        return "\n".join(baris)
