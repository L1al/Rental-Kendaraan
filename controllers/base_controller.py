from datetime import date, datetime
import re


def format_rupiah(nilai) -> str:
    """Format nilai uang ke Rupiah tanpa desimal (contoh: Rp1.102.500)."""
    try:
        angka = int(round(float(nilai)))
    except (TypeError, ValueError):
        angka = 0
    return "Rp" + f"{angka:,}".replace(",", ".")


class BaseController:
    """Kelas dasar seluruh Controller yang membungkus View dan helper validasi/konversi."""

    def __init__(self, view):
        self.view = view

    @staticmethod
    def _bersihkan_teks(nilai):
        if nilai is None:
            return ""
        return str(nilai).strip()

    @staticmethod
    def _parse_tanggal(nilai, default=None):
        if nilai is None or (isinstance(nilai, str) and not nilai.strip()):
            return default
        if isinstance(nilai, datetime):
            return nilai.date()
        if isinstance(nilai, date):
            return nilai
        if isinstance(nilai, str):
            try:
                return date.fromisoformat(nilai.strip())
            except ValueError as exc:
                raise ValueError("Format tanggal harus YYYY-MM-DD") from exc
        raise ValueError("Format tanggal tidak valid")

    @staticmethod
    def _parse_int(nilai, nama_field="Nilai", wajib=True, default=None):
        if nilai is None or (isinstance(nilai, str) and not nilai.strip()):
            if wajib:
                raise ValueError(f"{nama_field} wajib diisi")
            return default
        try:
            return int(str(nilai).strip())
        except (TypeError, ValueError) as exc:
            raise ValueError(f"{nama_field} harus berupa angka bulat") from exc

    @staticmethod
    def _parse_float(nilai, nama_field="Nilai", wajib=True, default=None):
        if nilai is None or (isinstance(nilai, str) and not nilai.strip()):
            if wajib:
                raise ValueError(f"{nama_field} wajib diisi")
            return default
        try:
            return float(str(nilai).strip())
        except (TypeError, ValueError) as exc:
            raise ValueError(f"{nama_field} harus berupa angka") from exc

    @staticmethod
    def _generate_id_otomatis(repo, awalan, lebar=2):
        """Hasilkan ID berikutnya dengan format <AWALAN><ANGKA>, misal K01, P02, S01."""
        angka_terbesar = 0
        pola = re.compile(rf"^{re.escape(awalan)}(\d+)$", re.IGNORECASE)
        if repo is not None:
            for item in repo.semua():
                id_str = str(getattr(item, "id", "") or "").strip()
                cocok = pola.match(id_str)
                if cocok:
                    angka_terbesar = max(angka_terbesar, int(cocok.group(1)))
        return f"{awalan}{angka_terbesar + 1:0{lebar}d}"

    def _pesan_sukses(self, pesan: str):
        self.view.tampilkan_pesan(pesan)

    def _pesan_gagal(self, err):
        teks = str(err).strip()
        if not teks.startswith("Gagal:"):
            teks = f"Gagal: {teks}"
        self.view.tampilkan_pesan(teks)
