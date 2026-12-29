"""
database.py
-----------
Lapisan akses data SQLite (DatabaseManager) untuk database `db_uas_laundry_df2.db`.
Menggunakan library bawaan Python (`sqlite3`) sehingga aplikasi dapat berjalan
mandiri tanpa server Laragon/XAMPP maupun instalasi driver database tambahan.

Saat pertama kali dijalankan, database, seluruh tabel ber-constraint
(PRIMARY KEY, UNIQUE, CHECK, FOREIGN KEY), SQL VIEW `v_total_bayar_pelanggan`,
dan data awal otomatis dibuat.
"""

import os
import sqlite3
import sys

from exceptions import DatabaseOperationError, LaundryValidationError
from models import ItemLayanan, buat_objek_transaksi


def _tentukan_path_db(nama_file: str = "db_uas_laundry_df2.db") -> str:
    """Menentukan lokasi file SQLite yang selalu dapat ditulis (writeable)."""
    if getattr(sys, "frozen", False):
        # Saat berjalan sebagai aplikasi terinstal (.exe), simpan di LocalAppData
        # agar data aman meski diinstal di folder Program Files dan tidak hilang saat update.
        appdata = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
        folder_data = os.path.join(appdata, "LaundryDF2")
        os.makedirs(folder_data, exist_ok=True)
        return os.path.join(folder_data, nama_file)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), nama_file)


class DatabaseManager:
    """Mengelola koneksi dan seluruh operasi CRUD pada database SQLite db_uas_laundry_df2.db."""

    def __init__(self, db_path: str | None = None) -> None:
        self.__db_path = db_path or _tentukan_path_db()
        self._inisialisasi_database()

    @property
    def db_path(self) -> str:
        """Lokasi file database SQLite aktif."""
        return self.__db_path

    def _get_connection(self) -> sqlite3.Connection:
        """Membuka koneksi baru ke SQLite dengan FOREIGN KEY selalu aktif."""
        try:
            conn = sqlite3.connect(self.__db_path, timeout=10.0)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON;")
            return conn
        except sqlite3.Error as exc:
            raise DatabaseOperationError(
                f"Gagal membuka database SQLite ({self.__db_path}): {exc}",
            ) from exc

    def _inisialisasi_database(self) -> None:
        """Membuat skema tabel, view, dan data awal jika database belum ada / kosong."""
        folder = os.path.dirname(self.__db_path)
        if folder:
            os.makedirs(folder, exist_ok=True)

        baru_dibuat = (not os.path.isfile(self.__db_path)) or (os.path.getsize(self.__db_path) == 0)
        conn = None
        try:
            conn = self._get_connection()
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS pelanggan (
                    id_pelanggan   TEXT NOT NULL PRIMARY KEY,
                    nama_pelanggan TEXT NOT NULL,
                    CONSTRAINT chk_nama_pelanggan
                        CHECK (LENGTH(TRIM(nama_pelanggan)) > 0)
                );

                CREATE TABLE IF NOT EXISTS layanan (
                    id_layanan   TEXT NOT NULL PRIMARY KEY,
                    nama_layanan TEXT NOT NULL UNIQUE,
                    harga_satuan REAL NOT NULL DEFAULT 0,
                    satuan       TEXT NOT NULL DEFAULT 'kg',
                    CONSTRAINT chk_harga_satuan CHECK (harga_satuan >= 0)
                );

                CREATE TABLE IF NOT EXISTS nota (
                    no_nota      INTEGER NOT NULL PRIMARY KEY,
                    tgl_selesai  TEXT NOT NULL DEFAULT (DATE('now', 'localtime')),
                    id_pelanggan TEXT NOT NULL,
                    total_harga  REAL NOT NULL DEFAULT 0,
                    CONSTRAINT fk_nota_pelanggan
                        FOREIGN KEY (id_pelanggan) REFERENCES pelanggan (id_pelanggan)
                        ON UPDATE CASCADE ON DELETE RESTRICT,
                    CONSTRAINT chk_total_harga CHECK (total_harga >= 0)
                );

                CREATE TABLE IF NOT EXISTS detail_nota (
                    no_nota    INTEGER NOT NULL,
                    id_layanan TEXT NOT NULL,
                    jumlah     REAL NOT NULL DEFAULT 1,
                    PRIMARY KEY (no_nota, id_layanan),
                    CONSTRAINT fk_detail_nota
                        FOREIGN KEY (no_nota) REFERENCES nota (no_nota)
                        ON UPDATE CASCADE ON DELETE CASCADE,
                    CONSTRAINT fk_detail_layanan
                        FOREIGN KEY (id_layanan) REFERENCES layanan (id_layanan)
                        ON UPDATE CASCADE ON DELETE RESTRICT,
                    CONSTRAINT chk_jumlah CHECK (jumlah > 0)
                );

                CREATE VIEW IF NOT EXISTS v_total_bayar_pelanggan AS
                SELECT p.id_pelanggan,
                       p.nama_pelanggan,
                       COUNT(n.no_nota)              AS jumlah_nota,
                       IFNULL(SUM(n.total_harga), 0) AS total_bayar
                FROM pelanggan p
                LEFT JOIN nota n ON p.id_pelanggan = n.id_pelanggan
                GROUP BY p.id_pelanggan, p.nama_pelanggan;
                """
            )

            if baru_dibuat:
                self._isi_data_awal(conn)

            conn.commit()
        except sqlite3.Error as exc:
            if conn:
                conn.rollback()
            raise DatabaseOperationError(
                f"Gagal menginisialisasi database SQLite: {exc}",
            ) from exc
        finally:
            if conn:
                conn.close()

    def _isi_data_awal(self, conn: sqlite3.Connection) -> None:
        """Mengisi data awal Laundry DF 2 (sama persis dengan db_uas_laundry_df2.sql)."""
        pelanggan_awal = [
            ("P01", "Ninda"),
            ("P02", "Lely"),
            ("P03", "Nafi"),
            ("P04", "Airin"),
            ("P05", "Okta"),
            ("P06", "Fatah"),
            ("P07", "Arya"),
            ("P08", "Ponari"),
            ("P09", "Chelsi"),
            ("P10", "Ana"),
            ("P11", "Amel"),
            ("P12", "Bowo"),
            ("P13", "Ibu Jum"),
            ("P14", "Rayyan"),
        ]
        layanan_awal = [
            ("L01", "Cuci", 5000, "kg"),
            ("L02", "Setrika", 4500, "kg"),
            ("L03", "Cuci Setrika", 7000, "kg"),
            ("L04", "Karpet Kecil", 50000, "karpet"),
            ("L05", "Karpet Besar", 100000, "karpet"),
            ("L06", "Selimut", 15000, "selimut"),
            ("L07", "Seprai", 10000, "seprai"),
            ("L08", "Bedcover", 25000, "bedcover"),
            ("L09", "Sepatu", 25000, "sepasang"),
            ("L10", "Antar Jemput", 0, "kali"),
        ]
        nota_awal = [
            (1, "2026-11-03", "P01", 27000),
            (2, "2026-11-12", "P01", 99000),
            (3, "2026-11-22", "P01", 76000),
            (4, "2026-11-25", "P02", 25000),
            (5, "2026-11-25", "P03", 36000),
            (6, "2026-11-27", "P04", 130000),
            (7, "2026-11-28", "P05", 25000),
            (8, "2026-11-28", "P06", 130000),
            (9, "2026-11-28", "P07", 20000),
            (10, "2026-11-29", "P08", 105000),
            (11, "2026-11-29", "P09", 21000),
            (12, "2026-11-29", "P10", 119000),
            (13, "2026-11-29", "P11", 27000),
            (14, "2026-11-29", "P12", 17000),
            (15, "2026-11-29", "P13", 100000),
            (16, "2026-11-29", "P14", 36000),
        ]
        detail_awal = [
            (1, "L02", 6),
            (2, "L02", 22),
            (3, "L02", 17),
            (4, "L02", 5.5),
            (5, "L02", 8),
            (6, "L02", 29),
            (7, "L02", 5.5),
            (8, "L02", 29),
            (9, "L01", 4),
            (10, "L03", 15),
            (11, "L03", 3),
            (12, "L03", 17),
            (13, "L02", 6),
            (14, "L03", 2.5),
            (15, "L05", 1),
            (16, "L02", 8),
        ]

        conn.executemany(
            "INSERT INTO pelanggan (id_pelanggan, nama_pelanggan) VALUES (?, ?)",
            pelanggan_awal,
        )
        conn.executemany(
            "INSERT INTO layanan (id_layanan, nama_layanan, harga_satuan, satuan) VALUES (?, ?, ?, ?)",
            layanan_awal,
        )
        conn.executemany(
            "INSERT INTO nota (no_nota, tgl_selesai, id_pelanggan, total_harga) VALUES (?, ?, ?, ?)",
            nota_awal,
        )
        conn.executemany(
            "INSERT INTO detail_nota (no_nota, id_layanan, jumlah) VALUES (?, ?, ?)",
            detail_awal,
        )

    def cek_koneksi(self) -> bool:
        """Memastikan file database SQLite dan tabel utamanya dapat diakses."""
        conn = None
        try:
            conn = self._get_connection()
            conn.execute("SELECT 1 FROM pelanggan LIMIT 1")
            return True
        except sqlite3.Error as exc:
            raise DatabaseOperationError(
                f"Database SQLite bermasalah: {exc}",
            ) from exc
        finally:
            if conn:
                conn.close()

    # ------------------------------------------------------------------
    # DATA REFERENSI DROPDOWN (COMBOBOX)
    # ------------------------------------------------------------------
    def get_all_pelanggan(self) -> list[dict]:
        """Mengambil seluruh data pelanggan untuk dropdown ComboBox."""
        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.execute(
                """
                SELECT id_pelanggan, nama_pelanggan
                FROM pelanggan
                ORDER BY id_pelanggan ASC
                """
            )
            return [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error as exc:
            raise DatabaseOperationError(f"Gagal memuat data pelanggan: {exc}") from exc
        finally:
            if conn:
                conn.close()

    def get_all_layanan(self) -> list[dict]:
        """Mengambil seluruh data layanan untuk dropdown ComboBox."""
        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.execute(
                """
                SELECT id_layanan, nama_layanan, harga_satuan, satuan
                FROM layanan
                ORDER BY id_layanan ASC
                """
            )
            rows = [dict(row) for row in cursor.fetchall()]
            for row in rows:
                row["harga_satuan"] = float(row["harga_satuan"])
            return rows
        except sqlite3.Error as exc:
            raise DatabaseOperationError(f"Gagal memuat data layanan: {exc}") from exc
        finally:
            if conn:
                conn.close()

    def get_nomor_nota_berikutnya(self) -> int:
        """Mengambil rekomendasi nomor nota berikutnya (MAX + 1)."""
        conn = None
        try:
            conn = self._get_connection()
            hasil = conn.execute("SELECT IFNULL(MAX(no_nota), 0) + 1 FROM nota").fetchone()
            return int(hasil[0]) if hasil else 1
        except sqlite3.Error as exc:
            raise DatabaseOperationError(f"Gagal mengambil nomor nota berikutnya: {exc}") from exc
        finally:
            if conn:
                conn.close()

    # ------------------------------------------------------------------
    # CRUD TRANSAKSI NOTA (nota + detail_nota)
    # ------------------------------------------------------------------
    def tambah_transaksi(self, obj_layanan: ItemLayanan) -> None:
        """INSERT transaksi ke tabel `nota` dan `detail_nota` dalam satu transaksi."""
        if not isinstance(obj_layanan, ItemLayanan):
            raise LaundryValidationError("Objek transaksi harus turunan ItemLayanan.")

        conn = None
        total_harga = obj_layanan.hitung_subtotal()
        try:
            conn = self._get_connection()

            ada = conn.execute(
                "SELECT no_nota FROM nota WHERE no_nota = ?",
                (obj_layanan.no_nota,),
            ).fetchone()
            if ada is not None:
                raise LaundryValidationError(
                    f"Nomor Nota {obj_layanan.no_nota} sudah terdaftar! "
                    "Gunakan nomor nota lain atau klik Ubah untuk memperbarui data.",
                    field="No. Nota",
                )

            conn.execute(
                """
                INSERT INTO nota (no_nota, tgl_selesai, id_pelanggan, total_harga)
                VALUES (?, ?, ?, ?)
                """,
                (
                    obj_layanan.no_nota,
                    obj_layanan.tgl_selesai,
                    obj_layanan.id_pelanggan,
                    total_harga,
                ),
            )
            conn.execute(
                """
                INSERT INTO detail_nota (no_nota, id_layanan, jumlah)
                VALUES (?, ?, ?)
                """,
                (
                    obj_layanan.no_nota,
                    obj_layanan.id_layanan,
                    obj_layanan.jumlah,
                ),
            )
            conn.commit()
        except LaundryValidationError:
            if conn:
                conn.rollback()
            raise
        except sqlite3.IntegrityError as exc:
            if conn:
                conn.rollback()
            msg = str(exc)
            if "UNIQUE" in msg or "PRIMARY KEY" in msg:
                raise LaundryValidationError(
                    f"Nomor Nota {obj_layanan.no_nota} duplikat atau layanan sudah ada pada nota ini.",
                    field="No. Nota",
                ) from exc
            if "FOREIGN KEY" in msg:
                raise LaundryValidationError(
                    "ID Pelanggan atau ID Layanan tidak terdaftar di database.",
                    field="Relasi Database",
                ) from exc
            if "CHECK" in msg:
                raise LaundryValidationError(
                    "Data melanggar aturan CHECK database (pastikan jumlah > 0 dan harga >= 0).",
                    field="Constraint Database",
                ) from exc
            raise DatabaseOperationError(f"Gagal menambahkan transaksi: {exc}") from exc
        except sqlite3.Error as exc:
            if conn:
                conn.rollback()
            raise DatabaseOperationError(f"Gagal menambahkan transaksi: {exc}") from exc
        finally:
            if conn:
                conn.close()

    def get_semua_transaksi(self, kata_kunci: str = "") -> list[ItemLayanan]:
        """SELECT INNER JOIN 4 tabel -> mengembalikan list of objects (Collections)."""
        conn = None
        daftar_objek: list[ItemLayanan] = []
        try:
            conn = self._get_connection()
            base_query = """
                SELECT
                    n.no_nota,
                    n.tgl_selesai,
                    p.id_pelanggan,
                    p.nama_pelanggan,
                    l.id_layanan,
                    l.nama_layanan,
                    l.harga_satuan,
                    l.satuan,
                    d.jumlah,
                    n.total_harga
                FROM nota n
                INNER JOIN pelanggan   p ON n.id_pelanggan = p.id_pelanggan
                INNER JOIN detail_nota d ON n.no_nota      = d.no_nota
                INNER JOIN layanan     l ON d.id_layanan   = l.id_layanan
            """
            keyword = kata_kunci.strip()
            if keyword:
                like_param = f"%{keyword}%"
                base_query += """
                    WHERE CAST(n.no_nota AS TEXT) LIKE ?
                       OR p.nama_pelanggan LIKE ?
                       OR l.nama_layanan LIKE ?
                    ORDER BY n.no_nota ASC
                """
                rows = conn.execute(base_query, (like_param, like_param, like_param)).fetchall()
            else:
                base_query += " ORDER BY n.no_nota ASC"
                rows = conn.execute(base_query).fetchall()

            for row in rows:
                obj = buat_objek_transaksi(
                    no_nota=row["no_nota"],
                    tgl_selesai=row["tgl_selesai"],
                    id_pelanggan=row["id_pelanggan"],
                    nama_pelanggan=row["nama_pelanggan"],
                    id_layanan=row["id_layanan"],
                    nama_layanan=row["nama_layanan"],
                    harga_satuan=float(row["harga_satuan"]),
                    satuan=row["satuan"],
                    jumlah=float(row["jumlah"]),
                )
                daftar_objek.append(obj)
            return daftar_objek
        except sqlite3.Error as exc:
            raise DatabaseOperationError(f"Gagal membaca data transaksi: {exc}") from exc
        finally:
            if conn:
                conn.close()

    def ubah_transaksi(
        self,
        obj_layanan: ItemLayanan,
        id_layanan_lama: str | None = None,
    ) -> None:
        """UPDATE transaksi pada tabel `nota` dan `detail_nota`."""
        if not isinstance(obj_layanan, ItemLayanan):
            raise LaundryValidationError("Objek transaksi harus turunan ItemLayanan.")

        conn = None
        total_harga = obj_layanan.hitung_subtotal()
        try:
            conn = self._get_connection()
            ada = conn.execute(
                "SELECT no_nota FROM nota WHERE no_nota = ?",
                (obj_layanan.no_nota,),
            ).fetchone()
            if ada is None:
                raise LaundryValidationError(
                    f"Nomor Nota {obj_layanan.no_nota} tidak ditemukan. "
                    "Pilih baris pada tabel terlebih dahulu untuk mengubah data.",
                    field="No. Nota",
                )

            conn.execute(
                """
                UPDATE nota
                SET tgl_selesai = ?,
                    id_pelanggan = ?,
                    total_harga = ?
                WHERE no_nota = ?
                """,
                (
                    obj_layanan.tgl_selesai,
                    obj_layanan.id_pelanggan,
                    total_harga,
                    obj_layanan.no_nota,
                ),
            )

            if id_layanan_lama:
                cur = conn.execute(
                    """
                    UPDATE detail_nota
                    SET id_layanan = ?,
                        jumlah = ?
                    WHERE no_nota = ? AND id_layanan = ?
                    """,
                    (
                        obj_layanan.id_layanan,
                        obj_layanan.jumlah,
                        obj_layanan.no_nota,
                        id_layanan_lama,
                    ),
                )
                if cur.rowcount == 0:
                    conn.execute(
                        """
                        UPDATE detail_nota
                        SET id_layanan = ?,
                            jumlah = ?
                        WHERE no_nota = ?
                        """,
                        (
                            obj_layanan.id_layanan,
                            obj_layanan.jumlah,
                            obj_layanan.no_nota,
                        ),
                    )
            else:
                conn.execute(
                    """
                    UPDATE detail_nota
                    SET id_layanan = ?,
                        jumlah = ?
                    WHERE no_nota = ?
                    """,
                    (
                        obj_layanan.id_layanan,
                        obj_layanan.jumlah,
                        obj_layanan.no_nota,
                    ),
                )

            conn.commit()
        except LaundryValidationError:
            if conn:
                conn.rollback()
            raise
        except sqlite3.IntegrityError as exc:
            if conn:
                conn.rollback()
            msg = str(exc)
            if "UNIQUE" in msg or "PRIMARY KEY" in msg:
                raise LaundryValidationError(
                    "Kombinasi No. Nota dan Layanan sudah ada di database.",
                    field="Layanan",
                ) from exc
            if "CHECK" in msg:
                raise LaundryValidationError(
                    "Data melanggar aturan CHECK database (pastikan jumlah > 0 dan harga >= 0).",
                    field="Constraint Database",
                ) from exc
            raise DatabaseOperationError(f"Gagal mengubah transaksi: {exc}") from exc
        except sqlite3.Error as exc:
            if conn:
                conn.rollback()
            raise DatabaseOperationError(f"Gagal mengubah transaksi: {exc}") from exc
        finally:
            if conn:
                conn.close()

    def hapus_transaksi(self, no_nota: int) -> None:
        """DELETE transaksi pada tabel `nota` (detail_nota ikut terhapus via ON DELETE CASCADE)."""
        conn = None
        try:
            conn = self._get_connection()
            cur = conn.execute("DELETE FROM nota WHERE no_nota = ?", (no_nota,))
            if cur.rowcount == 0:
                raise LaundryValidationError(
                    f"Nomor Nota {no_nota} tidak ditemukan di database.",
                    field="No. Nota",
                )
            conn.commit()
        except LaundryValidationError:
            if conn:
                conn.rollback()
            raise
        except sqlite3.Error as exc:
            if conn:
                conn.rollback()
            raise DatabaseOperationError(f"Gagal menghapus transaksi: {exc}") from exc
        finally:
            if conn:
                conn.close()

    # ------------------------------------------------------------------
    # CRUD MASTER PELANGGAN
    # ------------------------------------------------------------------
    def tambah_pelanggan(self, id_pelanggan: str, nama_pelanggan: str) -> None:
        """INSERT pelanggan baru ke tabel `pelanggan`."""
        pid = str(id_pelanggan).strip()
        nama = str(nama_pelanggan).strip()
        if not pid:
            raise LaundryValidationError("ID Pelanggan wajib diisi.", field="ID Pelanggan")
        if len(pid) > 5:
            raise LaundryValidationError(
                "ID Pelanggan maksimal 5 karakter (contoh: P15).", field="ID Pelanggan"
            )
        if not nama:
            raise LaundryValidationError("Nama Pelanggan wajib diisi.", field="Nama Pelanggan")
        if len(nama) > 50:
            raise LaundryValidationError(
                "Nama Pelanggan maksimal 50 karakter.", field="Nama Pelanggan"
            )

        conn = None
        try:
            conn = self._get_connection()
            conn.execute(
                "INSERT INTO pelanggan (id_pelanggan, nama_pelanggan) VALUES (?, ?)",
                (pid, nama),
            )
            conn.commit()
        except sqlite3.IntegrityError as exc:
            if conn:
                conn.rollback()
            msg = str(exc)
            if "UNIQUE" in msg or "PRIMARY KEY" in msg:
                raise LaundryValidationError(
                    f"ID Pelanggan '{pid}' sudah terdaftar. Gunakan ID lain.",
                    field="ID Pelanggan",
                ) from exc
            if "CHECK" in msg:
                raise LaundryValidationError(
                    "Nama Pelanggan tidak boleh kosong.",
                    field="Nama Pelanggan",
                ) from exc
            raise DatabaseOperationError(f"Gagal menambah pelanggan: {exc}") from exc
        except sqlite3.Error as exc:
            if conn:
                conn.rollback()
            raise DatabaseOperationError(f"Gagal menambah pelanggan: {exc}") from exc
        finally:
            if conn:
                conn.close()

    def ubah_pelanggan(self, id_pelanggan: str, nama_pelanggan: str) -> None:
        """UPDATE nama pelanggan berdasarkan `id_pelanggan`."""
        pid = str(id_pelanggan).strip()
        nama = str(nama_pelanggan).strip()
        if not pid:
            raise LaundryValidationError(
                "Pilih pelanggan dari tabel terlebih dahulu.", field="ID Pelanggan"
            )
        if not nama:
            raise LaundryValidationError("Nama Pelanggan wajib diisi.", field="Nama Pelanggan")
        if len(nama) > 50:
            raise LaundryValidationError(
                "Nama Pelanggan maksimal 50 karakter.", field="Nama Pelanggan"
            )

        conn = None
        try:
            conn = self._get_connection()
            cur = conn.execute(
                "UPDATE pelanggan SET nama_pelanggan = ? WHERE id_pelanggan = ?",
                (nama, pid),
            )
            if cur.rowcount == 0:
                ada = conn.execute(
                    "SELECT id_pelanggan FROM pelanggan WHERE id_pelanggan = ?",
                    (pid,),
                ).fetchone()
                if ada is None:
                    raise LaundryValidationError(
                        f"ID Pelanggan '{pid}' tidak ditemukan.",
                        field="ID Pelanggan",
                    )
            conn.commit()
        except LaundryValidationError:
            if conn:
                conn.rollback()
            raise
        except sqlite3.Error as exc:
            if conn:
                conn.rollback()
            raise DatabaseOperationError(f"Gagal mengubah pelanggan: {exc}") from exc
        finally:
            if conn:
                conn.close()

    def hapus_pelanggan(self, id_pelanggan: str) -> None:
        """DELETE pelanggan (dilindungi FOREIGN KEY ON DELETE RESTRICT)."""
        pid = str(id_pelanggan).strip()
        if not pid:
            raise LaundryValidationError("Pilih pelanggan yang akan dihapus.", field="ID Pelanggan")

        conn = None
        try:
            conn = self._get_connection()
            cur = conn.execute("DELETE FROM pelanggan WHERE id_pelanggan = ?", (pid,))
            if cur.rowcount == 0:
                raise LaundryValidationError(
                    f"ID Pelanggan '{pid}' tidak ditemukan.",
                    field="ID Pelanggan",
                )
            conn.commit()
        except LaundryValidationError:
            if conn:
                conn.rollback()
            raise
        except sqlite3.IntegrityError as exc:
            if conn:
                conn.rollback()
            if "FOREIGN KEY" in str(exc):
                raise LaundryValidationError(
                    f"Pelanggan '{pid}' tidak bisa dihapus karena masih memiliki transaksi nota.\n"
                    "(Constraint FOREIGN KEY ON DELETE RESTRICT aktif.)",
                    field="Relasi Database",
                ) from exc
            raise DatabaseOperationError(f"Gagal menghapus pelanggan: {exc}") from exc
        except sqlite3.Error as exc:
            if conn:
                conn.rollback()
            raise DatabaseOperationError(f"Gagal menghapus pelanggan: {exc}") from exc
        finally:
            if conn:
                conn.close()

    # ------------------------------------------------------------------
    # CRUD KATALOG LAYANAN
    # ------------------------------------------------------------------
    def _validasi_layanan(
        self,
        id_layanan: str,
        nama_layanan: str,
        harga_satuan,
        satuan: str,
    ) -> tuple[str, str, float, str]:
        lid = str(id_layanan).strip()
        nama = str(nama_layanan).strip()
        sat = str(satuan).strip()

        if not lid:
            raise LaundryValidationError("ID Layanan wajib diisi.", field="ID Layanan")
        if len(lid) > 5:
            raise LaundryValidationError(
                "ID Layanan maksimal 5 karakter (contoh: L11).", field="ID Layanan"
            )
        if not nama:
            raise LaundryValidationError("Nama Layanan wajib diisi.", field="Nama Layanan")
        if len(nama) > 30:
            raise LaundryValidationError(
                "Nama Layanan maksimal 30 karakter.", field="Nama Layanan"
            )
        if not sat:
            raise LaundryValidationError(
                "Satuan layanan wajib diisi (contoh: kg, pcs, karpet).", field="Satuan"
            )
        if len(sat) > 15:
            raise LaundryValidationError("Satuan maksimal 15 karakter.", field="Satuan")

        harga_teks = str(harga_satuan).strip().replace(",", ".")
        if not harga_teks:
            raise LaundryValidationError("Harga Satuan wajib diisi.", field="Harga Satuan")
        try:
            harga = float(harga_teks)
        except ValueError as exc:
            raise LaundryValidationError(
                "Harga Satuan harus berupa angka.", field="Harga Satuan"
            ) from exc
        if harga < 0:
            raise LaundryValidationError(
                "Harga Satuan tidak boleh negatif (boleh 0 untuk layanan gratis).",
                field="Harga Satuan",
            )
        return lid, nama, round(harga), sat

    def tambah_layanan(
        self,
        id_layanan: str,
        nama_layanan: str,
        harga_satuan,
        satuan: str,
    ) -> None:
        """INSERT layanan baru ke tabel `layanan`."""
        lid, nama, harga, sat = self._validasi_layanan(
            id_layanan, nama_layanan, harga_satuan, satuan
        )
        conn = None
        try:
            conn = self._get_connection()
            conn.execute(
                """
                INSERT INTO layanan (id_layanan, nama_layanan, harga_satuan, satuan)
                VALUES (?, ?, ?, ?)
                """,
                (lid, nama, harga, sat),
            )
            conn.commit()
        except sqlite3.IntegrityError as exc:
            if conn:
                conn.rollback()
            msg = str(exc)
            if "UNIQUE" in msg or "PRIMARY KEY" in msg:
                raise LaundryValidationError(
                    f"ID Layanan '{lid}' atau Nama Layanan '{nama}' sudah ada di database.",
                    field="Layanan Duplikat",
                ) from exc
            if "CHECK" in msg:
                raise LaundryValidationError(
                    "Harga Satuan tidak boleh negatif (CHECK constraint).",
                    field="Harga Satuan",
                ) from exc
            raise DatabaseOperationError(f"Gagal menambah layanan: {exc}") from exc
        except sqlite3.Error as exc:
            if conn:
                conn.rollback()
            raise DatabaseOperationError(f"Gagal menambah layanan: {exc}") from exc
        finally:
            if conn:
                conn.close()

    def ubah_layanan(
        self,
        id_layanan: str,
        nama_layanan: str,
        harga_satuan,
        satuan: str,
    ) -> None:
        """UPDATE data layanan berdasarkan `id_layanan`."""
        lid, nama, harga, sat = self._validasi_layanan(
            id_layanan, nama_layanan, harga_satuan, satuan
        )
        conn = None
        try:
            conn = self._get_connection()
            cur = conn.execute(
                """
                UPDATE layanan
                SET nama_layanan = ?,
                    harga_satuan = ?,
                    satuan = ?
                WHERE id_layanan = ?
                """,
                (nama, harga, sat, lid),
            )
            if cur.rowcount == 0:
                ada = conn.execute(
                    "SELECT id_layanan FROM layanan WHERE id_layanan = ?",
                    (lid,),
                ).fetchone()
                if ada is None:
                    raise LaundryValidationError(
                        f"ID Layanan '{lid}' tidak ditemukan.",
                        field="ID Layanan",
                    )
            conn.commit()
        except LaundryValidationError:
            if conn:
                conn.rollback()
            raise
        except sqlite3.IntegrityError as exc:
            if conn:
                conn.rollback()
            msg = str(exc)
            if "UNIQUE" in msg:
                raise LaundryValidationError(
                    f"Nama Layanan '{nama}' sudah digunakan oleh layanan lain.",
                    field="Nama Layanan",
                ) from exc
            if "CHECK" in msg:
                raise LaundryValidationError(
                    "Harga Satuan tidak boleh negatif (CHECK constraint).",
                    field="Harga Satuan",
                ) from exc
            raise DatabaseOperationError(f"Gagal mengubah layanan: {exc}") from exc
        except sqlite3.Error as exc:
            if conn:
                conn.rollback()
            raise DatabaseOperationError(f"Gagal mengubah layanan: {exc}") from exc
        finally:
            if conn:
                conn.close()

    def hapus_layanan(self, id_layanan: str) -> None:
        """DELETE layanan (dilindungi FOREIGN KEY ON DELETE RESTRICT)."""
        lid = str(id_layanan).strip()
        if not lid:
            raise LaundryValidationError("Pilih layanan yang akan dihapus.", field="ID Layanan")

        conn = None
        try:
            conn = self._get_connection()
            cur = conn.execute("DELETE FROM layanan WHERE id_layanan = ?", (lid,))
            if cur.rowcount == 0:
                raise LaundryValidationError(
                    f"ID Layanan '{lid}' tidak ditemukan.",
                    field="ID Layanan",
                )
            conn.commit()
        except LaundryValidationError:
            if conn:
                conn.rollback()
            raise
        except sqlite3.IntegrityError as exc:
            if conn:
                conn.rollback()
            if "FOREIGN KEY" in str(exc):
                raise LaundryValidationError(
                    f"Layanan '{lid}' tidak bisa dihapus karena sedang dipakai di detail transaksi nota.\n"
                    "(Constraint FOREIGN KEY ON DELETE RESTRICT aktif.)",
                    field="Relasi Database",
                ) from exc
            raise DatabaseOperationError(f"Gagal menghapus layanan: {exc}") from exc
        except sqlite3.Error as exc:
            if conn:
                conn.rollback()
            raise DatabaseOperationError(f"Gagal menghapus layanan: {exc}") from exc
        finally:
            if conn:
                conn.close()

    # ------------------------------------------------------------------
    # LAPORAN SQL (VIEW & SUBQUERY)
    # ------------------------------------------------------------------
    def get_laporan_total_bayar(self) -> list[dict]:
        """Membaca SQL VIEW `v_total_bayar_pelanggan` diurutkan dari total bayar terbesar."""
        conn = None
        try:
            conn = self._get_connection()
            rows = conn.execute(
                """
                SELECT id_pelanggan, nama_pelanggan, jumlah_nota, total_bayar
                FROM v_total_bayar_pelanggan
                ORDER BY total_bayar DESC, nama_pelanggan ASC
                """
            ).fetchall()
            hasil = [dict(row) for row in rows]
            for row in hasil:
                row["jumlah_nota"] = int(row["jumlah_nota"])
                row["total_bayar"] = float(row["total_bayar"])
            return hasil
        except sqlite3.Error as exc:
            raise DatabaseOperationError(
                f"Gagal memuat laporan total bayar pelanggan: {exc}"
            ) from exc
        finally:
            if conn:
                conn.close()

    def get_nota_di_atas_rata_rata(self) -> tuple[float, list[dict]]:
        """Subquery: menampilkan nota dengan total_harga di atas rata-rata seluruh nota."""
        conn = None
        try:
            conn = self._get_connection()
            avg_row = conn.execute(
                "SELECT IFNULL(AVG(total_harga), 0) AS rata_rata FROM nota"
            ).fetchone()
            rata_rata = float(avg_row["rata_rata"]) if avg_row else 0.0

            rows = conn.execute(
                """
                SELECT
                    n.no_nota,
                    n.tgl_selesai,
                    p.nama_pelanggan,
                    n.total_harga
                FROM nota n
                INNER JOIN pelanggan p ON n.id_pelanggan = p.id_pelanggan
                WHERE n.total_harga > (SELECT AVG(total_harga) FROM nota)
                ORDER BY n.total_harga DESC
                """
            ).fetchall()
            hasil = [dict(row) for row in rows]
            for row in hasil:
                row["total_harga"] = float(row["total_harga"])
            return rata_rata, hasil
        except sqlite3.Error as exc:
            raise DatabaseOperationError(
                f"Gagal memuat laporan nota di atas rata-rata: {exc}"
            ) from exc
        finally:
            if conn:
                conn.close()