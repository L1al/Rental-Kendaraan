import sqlite3
from collections import Counter
from datetime import date

from models.repository import BaseRepository
from models.kendaraan import Mobil, Motor
from models.pelanggan import Pelanggan
from models.pegawai import Pegawai
from models.reservasi import Reservasi
from models.sewa import Sewa
from models.pembayaran import Pembayaran
from models.denda import Denda
from models.perawatan import Perawatan


class SQLiteRepository(BaseRepository):
    """Repository dasar berbasis SQLite yang menyamai kontrak BaseRepository & InMemoryRepository."""

    def __init__(self, db_path="rental_kendaraan.db", nama_entitas="Data"):
        self._db_path = db_path
        self._nama = nama_entitas
        self._conn = sqlite3.connect(self._db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._init_table()

    def _init_table(self):
        raise NotImplementedError("Subclass harus mengimplementasikan _init_table()")

    def _to_row(self, objek):
        raise NotImplementedError("Subclass harus mengimplementasikan _to_row()")

    def _from_row(self, row):
        raise NotImplementedError("Subclass harus mengimplementasikan _from_row()")

    def _get_id(self, objek):
        return objek.id

    def tutup_koneksi(self):
        if self._conn:
            self._conn.close()

    def tambah(self, objek):
        obj_id = self._get_id(objek)
        try:
            self.cari(obj_id)
            raise ValueError(f"{self._nama} dengan ID {obj_id} sudah ada")
        except ValueError as exc:
            if "tidak ditemukan" not in str(exc):
                raise

        sql, params = self._insert_query(objek)
        with self._conn:
            self._conn.execute(sql, params)

    def cari(self, id_objek):
        sql = self._select_by_id_query()
        cur = self._conn.execute(sql, (id_objek,))
        row = cur.fetchone()
        if row is None:
            raise ValueError(f"{self._nama} dengan ID {id_objek} tidak ditemukan")
        return self._from_row(row)

    def semua(self):
        sql = self._select_all_query()
        cur = self._conn.execute(sql)
        return [self._from_row(row) for row in cur.fetchall()]

    def ubah(self, objek):
        obj_id = self._get_id(objek)
        self.cari(obj_id)
        sql, params = self._update_query(objek)
        with self._conn:
            self._conn.execute(sql, params)

    def hapus(self, id_objek):
        self.cari(id_objek)
        sql = self._delete_by_id_query()
        with self._conn:
            self._conn.execute(sql, (id_objek,))

    def _insert_query(self, objek):
        raise NotImplementedError

    def _select_by_id_query(self):
        raise NotImplementedError

    def _select_all_query(self):
        raise NotImplementedError

    def _update_query(self, objek):
        raise NotImplementedError

    def _delete_by_id_query(self):
        raise NotImplementedError


class SQLiteKendaraanRepository(SQLiteRepository):
    def __init__(self, db_path="rental_kendaraan.db"):
        super().__init__(db_path=db_path, nama_entitas="Kendaraan")

    def _init_table(self):
        with self._conn:
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS kendaraan (
                    id_kendaraan TEXT PRIMARY KEY,
                    jenis TEXT NOT NULL,
                    plat_nomor TEXT NOT NULL,
                    merek TEXT NOT NULL,
                    tahun INTEGER NOT NULL,
                    harga_per_hari REAL NOT NULL,
                    status TEXT NOT NULL,
                    jumlah_kursi INTEGER,
                    transmisi TEXT,
                    kapasitas_cc INTEGER,
                    jenis_motor TEXT
                )
                """
            )
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS perawatan (
                    id_perawatan TEXT PRIMARY KEY,
                    id_kendaraan TEXT,
                    tanggal TEXT NOT NULL,
                    jenis TEXT NOT NULL,
                    biaya REAL NOT NULL
                )
                """
            )

    def _to_row(self, k):
        jenis_lower = str(k.jenis).lower()
        return (
            k.id,
            k.jenis,
            k.plat_nomor,
            k.merek,
            int(k.tahun),
            float(k.harga_per_hari),
            k.status,
            int(k.jumlah_kursi) if jenis_lower == "mobil" and getattr(k, "jumlah_kursi", None) is not None else None,
            k.transmisi if jenis_lower == "mobil" else None,
            int(k.kapasitas_cc) if jenis_lower == "motor" and getattr(k, "kapasitas_cc", None) is not None else None,
            k.jenis_motor if jenis_lower == "motor" else None,
        )

    def _from_row(self, row):
        jenis_lower = str(row["jenis"]).lower()
        if jenis_lower == "mobil":
            obj = Mobil(
                row["id_kendaraan"],
                row["plat_nomor"],
                row["merek"],
                row["tahun"],
                row["harga_per_hari"],
                row["jumlah_kursi"] if row["jumlah_kursi"] is not None else 4,
                row["transmisi"] if row["transmisi"] else "Manual",
            )
        elif jenis_lower == "motor":
            obj = Motor(
                row["id_kendaraan"],
                row["plat_nomor"],
                row["merek"],
                row["tahun"],
                row["harga_per_hari"],
                row["kapasitas_cc"] if row["kapasitas_cc"] is not None else 110,
                row["jenis_motor"] if row["jenis_motor"] else "Matic",
            )
        else:
            raise ValueError(f"Jenis kendaraan tidak dikenali pada database: {row['jenis']}")

        cur_p = self._conn.execute(
            "SELECT * FROM perawatan WHERE id_kendaraan = ?",
            (row["id_kendaraan"],),
        )
        for rp in cur_p.fetchall():
            perawatan = Perawatan(
                rp["id_perawatan"],
                date.fromisoformat(rp["tanggal"]),
                rp["jenis"],
                rp["biaya"],
                id_kendaraan=rp["id_kendaraan"],
            )
            perawatan.catat_perawatan()
            obj._Kendaraan__daftar_perawatan.append(perawatan)

        if row["status"] != obj.status:
            obj.ubah_status(row["status"])
        return obj

    def _insert_query(self, k):
        return (
            """
            INSERT INTO kendaraan (
                id_kendaraan, jenis, plat_nomor, merek, tahun, harga_per_hari,
                status, jumlah_kursi, transmisi, kapasitas_cc, jenis_motor
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            self._to_row(k),
        )

    def _select_by_id_query(self):
        return "SELECT * FROM kendaraan WHERE id_kendaraan = ?"

    def _select_all_query(self):
        return "SELECT * FROM kendaraan"

    def _update_query(self, k):
        row = self._to_row(k)
        params = row[1:] + (row[0],)
        return (
            """
            UPDATE kendaraan SET
                jenis = ?, plat_nomor = ?, merek = ?, tahun = ?,
                harga_per_hari = ?, status = ?, jumlah_kursi = ?,
                transmisi = ?, kapasitas_cc = ?, jenis_motor = ?
            WHERE id_kendaraan = ?
            """,
            params,
        )

    def _delete_by_id_query(self):
        return "DELETE FROM kendaraan WHERE id_kendaraan = ?"

    def cari_tersedia(self, jenis=None):
        hasil = [k for k in self.semua() if k.cek_ketersediaan()]
        if jenis:
            hasil = [k for k in hasil if str(k.jenis).lower() == str(jenis).lower()]
        return hasil


class SQLitePelangganRepository(SQLiteRepository):
    def __init__(self, db_path="rental_kendaraan.db"):
        super().__init__(db_path=db_path, nama_entitas="Pelanggan")

    def _init_table(self):
        with self._conn:
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS pelanggan (
                    id_pelanggan TEXT PRIMARY KEY,
                    nama TEXT NOT NULL,
                    alamat TEXT NOT NULL,
                    no_telepon TEXT NOT NULL,
                    no_sim TEXT NOT NULL
                )
                """
            )

    def _to_row(self, p):
        return (p.id, p.nama, p.alamat, p.no_telepon, p.no_sim)

    def _from_row(self, row):
        return Pelanggan(
            row["id_pelanggan"],
            row["nama"],
            row["alamat"],
            row["no_telepon"],
            row["no_sim"],
        )

    def _insert_query(self, p):
        return (
            """
            INSERT INTO pelanggan (id_pelanggan, nama, alamat, no_telepon, no_sim)
            VALUES (?, ?, ?, ?, ?)
            """,
            self._to_row(p),
        )

    def _select_by_id_query(self):
        return "SELECT * FROM pelanggan WHERE id_pelanggan = ?"

    def _select_all_query(self):
        return "SELECT * FROM pelanggan"

    def _update_query(self, p):
        row = self._to_row(p)
        return (
            """
            UPDATE pelanggan
            SET nama = ?, alamat = ?, no_telepon = ?, no_sim = ?
            WHERE id_pelanggan = ?
            """,
            row[1:] + (row[0],),
        )

    def _delete_by_id_query(self):
        return "DELETE FROM pelanggan WHERE id_pelanggan = ?"


class SQLitePegawaiRepository(SQLiteRepository):
    def __init__(self, db_path="rental_kendaraan.db"):
        super().__init__(db_path=db_path, nama_entitas="Pegawai")

    def _init_table(self):
        with self._conn:
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS pegawai (
                    id_pegawai TEXT PRIMARY KEY,
                    nama TEXT NOT NULL,
                    jabatan TEXT NOT NULL
                )
                """
            )

    def _to_row(self, pg):
        return (pg.id, pg.nama, pg.jabatan)

    def _from_row(self, row):
        return Pegawai(row["id_pegawai"], row["nama"], row["jabatan"])

    def _insert_query(self, pg):
        return (
            "INSERT INTO pegawai (id_pegawai, nama, jabatan) VALUES (?, ?, ?)",
            self._to_row(pg),
        )

    def _select_by_id_query(self):
        return "SELECT * FROM pegawai WHERE id_pegawai = ?"

    def _select_all_query(self):
        return "SELECT * FROM pegawai"

    def _update_query(self, pg):
        row = self._to_row(pg)
        return (
            "UPDATE pegawai SET nama = ?, jabatan = ? WHERE id_pegawai = ?",
            row[1:] + (row[0],),
        )

    def _delete_by_id_query(self):
        return "DELETE FROM pegawai WHERE id_pegawai = ?"


class SQLiteReservasiRepository(SQLiteRepository):
    def __init__(self, db_path="rental_kendaraan.db", pelanggan_repo=None, kendaraan_repo=None):
        self._pelanggan_repo = pelanggan_repo or SQLitePelangganRepository(db_path)
        self._kendaraan_repo = kendaraan_repo or SQLiteKendaraanRepository(db_path)
        super().__init__(db_path=db_path, nama_entitas="Reservasi")

    def _init_table(self):
        with self._conn:
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS reservasi (
                    id_reservasi TEXT PRIMARY KEY,
                    id_pelanggan TEXT NOT NULL,
                    id_kendaraan TEXT NOT NULL,
                    tgl_pesan TEXT NOT NULL,
                    tgl_mulai TEXT NOT NULL,
                    tgl_selesai TEXT NOT NULL,
                    status TEXT NOT NULL
                )
                """
            )

    def _to_row(self, r):
        tgl_pesan_val = getattr(r, "tgl_pesan", date.today())
        tgl_pesan_str = tgl_pesan_val.isoformat() if isinstance(tgl_pesan_val, date) else str(tgl_pesan_val)
        return (
            r.id,
            r.pelanggan.id,
            r.kendaraan.id,
            tgl_pesan_str,
            r.tgl_mulai.isoformat(),
            r.tgl_selesai.isoformat(),
            r.status,
        )

    def _from_row(self, row):
        pelanggan = self._pelanggan_repo.cari(row["id_pelanggan"])
        kendaraan = self._kendaraan_repo.cari(row["id_kendaraan"])
        tgl_mulai = date.fromisoformat(row["tgl_mulai"])
        tgl_selesai = date.fromisoformat(row["tgl_selesai"])

        status_ken_asli = kendaraan.status
        if not kendaraan.cek_ketersediaan():
            kendaraan.ubah_status("tersedia")

        obj = Reservasi(row["id_reservasi"], pelanggan, kendaraan, tgl_mulai, tgl_selesai)

        if kendaraan.status != status_ken_asli:
            kendaraan.ubah_status(status_ken_asli)

        if "tgl_pesan" in row.keys() and row["tgl_pesan"] and hasattr(obj, "_Reservasi__tgl_pesan"):
            obj._Reservasi__tgl_pesan = date.fromisoformat(row["tgl_pesan"])

        if row["status"] == "dibatalkan" and obj.status != "dibatalkan":
            obj.batalkan()
        elif row["status"] == "disewa":
            if hasattr(obj, "tandai_disewa"):
                obj.tandai_disewa()
            elif hasattr(obj, "_Reservasi__status"):
                obj._Reservasi__status = "disewa"
        return obj

    def _insert_query(self, r):
        return (
            """
            INSERT INTO reservasi (
                id_reservasi, id_pelanggan, id_kendaraan, tgl_pesan, tgl_mulai, tgl_selesai, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            self._to_row(r),
        )

    def _select_by_id_query(self):
        return "SELECT * FROM reservasi WHERE id_reservasi = ?"

    def _select_all_query(self):
        return "SELECT * FROM reservasi"

    def _update_query(self, r):
        row = self._to_row(r)
        return (
            """
            UPDATE reservasi
            SET id_pelanggan = ?, id_kendaraan = ?, tgl_pesan = ?,
                tgl_mulai = ?, tgl_selesai = ?, status = ?
            WHERE id_reservasi = ?
            """,
            row[1:] + (row[0],),
        )

    def _delete_by_id_query(self):
        return "DELETE FROM reservasi WHERE id_reservasi = ?"


class SQLitePembayaranRepository(SQLiteRepository):
    def __init__(self, db_path="rental_kendaraan.db"):
        super().__init__(db_path=db_path, nama_entitas="Pembayaran")

    def _init_table(self):
        with self._conn:
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS pembayaran (
                    id_bayar TEXT PRIMARY KEY,
                    id_sewa TEXT,
                    jumlah REAL NOT NULL,
                    metode TEXT NOT NULL,
                    tgl_bayar TEXT NOT NULL
                )
                """
            )

    def _to_row(self, p):
        return (p.id, p.id_sewa, float(p.jumlah), p.metode, p.tgl_bayar.isoformat())

    def _from_row(self, row):
        obj = Pembayaran(
            id_bayar=row["id_bayar"],
            jumlah=row["jumlah"],
            metode=row["metode"],
            tgl_bayar=date.fromisoformat(row["tgl_bayar"]),
            id_sewa=row["id_sewa"],
        )
        obj.proses_bayar()
        return obj

    def _insert_query(self, p):
        return (
            "INSERT INTO pembayaran (id_bayar, id_sewa, jumlah, metode, tgl_bayar) VALUES (?, ?, ?, ?, ?)",
            self._to_row(p),
        )

    def _select_by_id_query(self):
        return "SELECT * FROM pembayaran WHERE id_bayar = ?"

    def _select_all_query(self):
        return "SELECT * FROM pembayaran"

    def _update_query(self, p):
        row = self._to_row(p)
        return (
            "UPDATE pembayaran SET id_sewa = ?, jumlah = ?, metode = ?, tgl_bayar = ? WHERE id_bayar = ?",
            row[1:] + (row[0],),
        )

    def _delete_by_id_query(self):
        return "DELETE FROM pembayaran WHERE id_bayar = ?"


class SQLiteDendaRepository(SQLiteRepository):
    def __init__(self, db_path="rental_kendaraan.db"):
        super().__init__(db_path=db_path, nama_entitas="Denda")

    def _init_table(self):
        with self._conn:
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS denda (
                    id_denda TEXT PRIMARY KEY,
                    id_sewa TEXT,
                    jenis TEXT NOT NULL,
                    nominal REAL NOT NULL
                )
                """
            )

    def _to_row(self, d, id_sewa=None):
        return (d.id, id_sewa, d.jenis, float(d.nominal))

    def _from_row(self, row):
        return Denda(row["id_denda"], row["jenis"], row["nominal"])

    def simpan_dengan_sewa(self, denda, id_sewa):
        try:
            self.cari(denda.id)
            raise ValueError(f"{self._nama} dengan ID {denda.id} sudah ada")
        except ValueError as exc:
            if "tidak ditemukan" not in str(exc):
                raise
        with self._conn:
            self._conn.execute(
                "INSERT INTO denda (id_denda, id_sewa, jenis, nominal) VALUES (?, ?, ?, ?)",
                self._to_row(denda, id_sewa=id_sewa),
            )

    def _insert_query(self, d):
        return (
            "INSERT INTO denda (id_denda, id_sewa, jenis, nominal) VALUES (?, ?, ?, ?)",
            self._to_row(d),
        )

    def _select_by_id_query(self):
        return "SELECT * FROM denda WHERE id_denda = ?"

    def _select_all_query(self):
        return "SELECT * FROM denda"

    def _update_query(self, d):
        return (
            "UPDATE denda SET jenis = ?, nominal = ? WHERE id_denda = ?",
            (d.jenis, float(d.nominal), d.id),
        )

    def _delete_by_id_query(self):
        return "DELETE FROM denda WHERE id_denda = ?"


class SQLitePerawatanRepository(SQLiteRepository):
    def __init__(self, db_path="rental_kendaraan.db"):
        super().__init__(db_path=db_path, nama_entitas="Perawatan")

    def _init_table(self):
        with self._conn:
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS perawatan (
                    id_perawatan TEXT PRIMARY KEY,
                    id_kendaraan TEXT,
                    tanggal TEXT NOT NULL,
                    jenis TEXT NOT NULL,
                    biaya REAL NOT NULL
                )
                """
            )

    def _to_row(self, pr):
        return (pr.id, pr.id_kendaraan, pr.tanggal.isoformat(), pr.jenis, float(pr.biaya))

    def _from_row(self, row):
        return Perawatan(
            row["id_perawatan"],
            date.fromisoformat(row["tanggal"]),
            row["jenis"],
            row["biaya"],
            id_kendaraan=row["id_kendaraan"],
        )

    def _insert_query(self, pr):
        return (
            "INSERT INTO perawatan (id_perawatan, id_kendaraan, tanggal, jenis, biaya) VALUES (?, ?, ?, ?, ?)",
            self._to_row(pr),
        )

    def _select_by_id_query(self):
        return "SELECT * FROM perawatan WHERE id_perawatan = ?"

    def _select_all_query(self):
        return "SELECT * FROM perawatan"

    def _update_query(self, pr):
        row = self._to_row(pr)
        return (
            "UPDATE perawatan SET id_kendaraan = ?, tanggal = ?, jenis = ?, biaya = ? WHERE id_perawatan = ?",
            row[1:] + (row[0],),
        )

    def _delete_by_id_query(self):
        return "DELETE FROM perawatan WHERE id_perawatan = ?"


class SQLiteSewaRepository(SQLiteRepository):
    """Repository SQLite untuk Sewa beserta relasi Pembayaran, Denda, dan method laporan."""

    def __init__(self, db_path="rental_kendaraan.db", reservasi_repo=None, pelanggan_repo=None):
        self._pelanggan_repo = pelanggan_repo or SQLitePelangganRepository(db_path)
        self._reservasi_repo = reservasi_repo or SQLiteReservasiRepository(
            db_path, pelanggan_repo=self._pelanggan_repo
        )
        super().__init__(db_path=db_path, nama_entitas="Sewa")

    def _init_table(self):
        with self._conn:
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS sewa (
                    id_sewa TEXT PRIMARY KEY,
                    id_reservasi TEXT NOT NULL,
                    pegawai_nama TEXT NOT NULL,
                    tgl_ambil TEXT NOT NULL,
                    tgl_kembali TEXT,
                    status TEXT NOT NULL
                )
                """
            )
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS pembayaran (
                    id_bayar TEXT PRIMARY KEY,
                    id_sewa TEXT,
                    jumlah REAL NOT NULL,
                    metode TEXT NOT NULL,
                    tgl_bayar TEXT NOT NULL
                )
                """
            )
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS denda (
                    id_denda TEXT PRIMARY KEY,
                    id_sewa TEXT,
                    jenis TEXT NOT NULL,
                    nominal REAL NOT NULL
                )
                """
            )

    def _to_row(self, s):
        tgl_kembali_str = s.tgl_kembali.isoformat() if s.tgl_kembali is not None else None
        return (
            s.id,
            s.reservasi.id,
            s.pegawai_nama,
            s.tgl_ambil.isoformat(),
            tgl_kembali_str,
            s.status,
        )

    def _from_row(self, row):
        reservasi = self._reservasi_repo.cari(row["id_reservasi"])
        status_res_asli = reservasi.status
        status_ken_asli = reservasi.kendaraan.status

        if hasattr(reservasi, "_Reservasi__status"):
            reservasi._Reservasi__status = "aktif"
        if not reservasi.kendaraan.cek_ketersediaan():
            reservasi.kendaraan.ubah_status("tersedia")

        obj = Sewa(
            row["id_sewa"],
            reservasi,
            row["pegawai_nama"],
            tgl_ambil=date.fromisoformat(row["tgl_ambil"]),
        )

        if hasattr(reservasi, "_Reservasi__status"):
            reservasi._Reservasi__status = status_res_asli
        reservasi.kendaraan.ubah_status(status_ken_asli)

        obj._Sewa__status = row["status"]
        if row["tgl_kembali"]:
            obj._Sewa__tgl_kembali = date.fromisoformat(row["tgl_kembali"])

        cur_b = self._conn.execute("SELECT * FROM pembayaran WHERE id_sewa = ?", (row["id_sewa"],))
        for rb in cur_b.fetchall():
            bayar = Pembayaran(
                id_bayar=rb["id_bayar"],
                jumlah=rb["jumlah"],
                metode=rb["metode"],
                tgl_bayar=date.fromisoformat(rb["tgl_bayar"]),
                id_sewa=rb["id_sewa"],
            )
            bayar.proses_bayar()
            obj._lampirkan_pembayaran(bayar)

        cur_d = self._conn.execute("SELECT * FROM denda WHERE id_sewa = ?", (row["id_sewa"],))
        for rd in cur_d.fetchall():
            denda = Denda(rd["id_denda"], rd["jenis"], rd["nominal"])
            obj._lampirkan_denda(denda)

        return obj

    def _insert_query(self, s):
        return (
            """
            INSERT INTO sewa (
                id_sewa, id_reservasi, pegawai_nama, tgl_ambil, tgl_kembali, status
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            self._to_row(s),
        )

    def _select_by_id_query(self):
        return "SELECT * FROM sewa WHERE id_sewa = ?"

    def _select_all_query(self):
        return "SELECT * FROM sewa"

    def _update_query(self, s):
        row = self._to_row(s)
        return (
            """
            UPDATE sewa
            SET id_reservasi = ?, pegawai_nama = ?, tgl_ambil = ?, tgl_kembali = ?, status = ?
            WHERE id_sewa = ?
            """,
            row[1:] + (row[0],),
        )

    def _delete_by_id_query(self):
        return "DELETE FROM sewa WHERE id_sewa = ?"

    def riwayat_pelanggan(self, id_pelanggan):
        self._pelanggan_repo.cari(id_pelanggan)
        return [s for s in self.semua() if s.pelanggan.id == id_pelanggan]

    def ringkasan(self):
        semua_sewa = self.semua()
        total_sewa = len(semua_sewa)
        sewa_berjalan = sum(1 for s in semua_sewa if s.status == "berjalan")
        total_pendapatan = float(sum(s.total_dibayar() for s in semua_sewa))
        total_denda = float(sum(s.total_denda() for s in semua_sewa))

        penghitung = Counter(
            f"{s.kendaraan.merek} ({s.kendaraan.plat_nomor})" for s in semua_sewa
        )
        kendaraan_terpopuler = penghitung.most_common()

        return {
            "total_sewa": total_sewa,
            "sewa_berjalan": sewa_berjalan,
            "total_pendapatan": total_pendapatan,
            "total_denda": total_denda,
            "kendaraan_terpopuler": kendaraan_terpopuler,
        }


def seed_data_awal(kendaraan_repo, pelanggan_repo=None, pegawai_repo=None):
    """Mengisi data awal (seed) jika tabel masih kosong agar aman dipanggil berulang."""
    if not kendaraan_repo.semua():
        data_awal = [
            Mobil("K01", "DT 1234 AB", "Avanza", 2021, 350000, 7, "Manual"),
            Mobil("K02", "DT 5678 CD", "Brio", 2022, 300000, 5, "Matic"),
            Motor("K03", "DT 1111 EF", "Vario", 2023, 80000, 125, "Matic"),
            Motor("K04", "DT 2222 GH", "NMAX", 2022, 120000, 155, "Matic"),
        ]
        for item in data_awal:
            kendaraan_repo.tambah(item)

    if pelanggan_repo is not None and not pelanggan_repo.semua():
        pelanggan_repo.tambah(
            Pelanggan("P01", "Hilal", "Kendari", "081234567890", "SIM-001")
        )

    if pegawai_repo is not None and not pegawai_repo.semua():
        pegawai_repo.tambah(
            Pegawai("PG01", "Raditya", "Admin Rental")
        )