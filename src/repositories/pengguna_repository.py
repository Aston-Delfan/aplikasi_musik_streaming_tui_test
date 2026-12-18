import sqlite3

from exceptions import DataTidakDitemukanError, DatabaseError, UnduhanDuplikatError
from models import PenggunaFree, PenggunaPremium

from .audio_repository import AudioRepository
from .base_repository import BaseRepository


class PenggunaRepository(BaseRepository):
    """Repository untuk operasi CRUD tabel pengguna dan unduhan."""

    @staticmethod
    def _row_to_model(row):
        if row["tipe"] == "premium":
            return PenggunaPremium(
                username=row["username"],
                kualitas=row["kualitas"],
                pengguna_id=row["id"],
            )
        return PenggunaFree(
            username=row["username"],
            sisa_skip=row["sisa_skip"],
            pengguna_id=row["id"],
        )

    def create(self, pengguna):
        tipe = "premium" if isinstance(pengguna, PenggunaPremium) else "free"
        sisa_skip = 0 if tipe == "premium" else pengguna.sisa_skip
        kualitas = pengguna.kualitas if tipe == "premium" else "128 kbps"

        try:
            with self._db.get_connection() as conn:
                cursor = conn.execute(
                    """
                    INSERT INTO pengguna (username, tipe, sisa_skip, kualitas)
                    VALUES (?, ?, ?, ?)
                    """,
                    (pengguna.username, tipe, sisa_skip, kualitas),
                )
                pengguna.id = cursor.lastrowid
                return pengguna
        except sqlite3.IntegrityError as e:
            raise DatabaseError(f"Username '{pengguna.username}' sudah terdaftar") from e
        except sqlite3.Error as e:
            raise DatabaseError(str(e)) from e

    def get_by_id(self, pengguna_id):
        try:
            with self._db.get_connection() as conn:
                row = conn.execute(
                    "SELECT * FROM pengguna WHERE id = ?",
                    (pengguna_id,),
                ).fetchone()
                if row is None:
                    raise DataTidakDitemukanError("Pengguna", pengguna_id)
                return self._row_to_model(row)
        except sqlite3.Error as e:
            raise DatabaseError(str(e)) from e

    def get_all(self):
        try:
            with self._db.get_connection() as conn:
                rows = conn.execute("SELECT * FROM pengguna ORDER BY id ASC").fetchall()
                return [self._row_to_model(row) for row in rows]
        except sqlite3.Error as e:
            raise DatabaseError(str(e)) from e

    def update(self, pengguna):
        tipe = "premium" if isinstance(pengguna, PenggunaPremium) else "free"
        sisa_skip = 0 if tipe == "premium" else pengguna.sisa_skip
        kualitas = pengguna.kualitas if tipe == "premium" else "128 kbps"

        try:
            with self._db.get_connection() as conn:
                cursor = conn.execute(
                    """
                    UPDATE pengguna
                    SET username = ?, tipe = ?, sisa_skip = ?, kualitas = ?
                    WHERE id = ?
                    """,
                    (pengguna.username, tipe, sisa_skip, kualitas, pengguna.id),
                )
                if cursor.rowcount == 0:
                    raise DataTidakDitemukanError("Pengguna", pengguna.id)
                return pengguna
        except sqlite3.IntegrityError as e:
            raise DatabaseError(f"Username '{pengguna.username}' sudah digunakan") from e
        except sqlite3.Error as e:
            raise DatabaseError(str(e)) from e

    def delete(self, pengguna_id):
        try:
            with self._db.get_connection() as conn:
                cursor = conn.execute(
                    "DELETE FROM pengguna WHERE id = ?",
                    (pengguna_id,),
                )
                if cursor.rowcount == 0:
                    raise DataTidakDitemukanError("Pengguna", pengguna_id)
        except sqlite3.Error as e:
            raise DatabaseError(str(e)) from e

    def tambah_unduhan(self, pengguna, audio):
        try:
            with self._db.get_connection() as conn:
                existing = conn.execute(
                    "SELECT 1 FROM unduhan WHERE pengguna_id = ? AND audio_id = ?",
                    (pengguna.id, audio.id),
                ).fetchone()
                if existing is not None:
                    raise UnduhanDuplikatError(pengguna.username, audio.judul)
                conn.execute(
                    "INSERT INTO unduhan (pengguna_id, audio_id) VALUES (?, ?)",
                    (pengguna.id, audio.id),
                )
        except sqlite3.Error as e:
            raise DatabaseError(str(e)) from e

    def get_unduhan(self, pengguna_id):
        try:
            with self._db.get_connection() as conn:
                rows = conn.execute(
                    """
                    SELECT a.*
                    FROM audio a
                    INNER JOIN unduhan u ON a.id = u.audio_id
                    WHERE u.pengguna_id = ?
                    ORDER BY a.id ASC
                    """,
                    (pengguna_id,),
                ).fetchall()
                return [AudioRepository._row_to_model(row) for row in rows]
        except sqlite3.Error as e:
            raise DatabaseError(str(e)) from e
