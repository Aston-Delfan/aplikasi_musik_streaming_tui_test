import sqlite3

from exceptions import DataTidakDitemukanError, DatabaseError, LaguDuplikatError
from models import Playlist

from .audio_repository import AudioRepository
from .base_repository import BaseRepository


class PlaylistRepository(BaseRepository):
    """Repository untuk operasi CRUD tabel playlist dan relasi playlist_item."""

    def _load_audio_items(self, conn, playlist):
        rows = conn.execute(
            """
            SELECT a.*
            FROM audio a
            INNER JOIN playlist_item pi ON a.id = pi.audio_id
            WHERE pi.playlist_id = ?
            ORDER BY a.id ASC
            """,
            (playlist.id,),
        ).fetchall()
        for row in rows:
            playlist.tambah_lagu(AudioRepository._row_to_model(row))
        return playlist

    def create(self, playlist):
        try:
            with self._db.get_connection() as conn:
                cursor = conn.execute(
                    "INSERT INTO playlist (nama, pengguna_id) VALUES (?, ?)",
                    (playlist.nama, playlist.pengguna_id),
                )
                playlist.id = cursor.lastrowid
                return playlist
        except sqlite3.Error as e:
            raise DatabaseError(str(e)) from e

    def get_by_id(self, playlist_id):
        try:
            with self._db.get_connection() as conn:
                row = conn.execute(
                    "SELECT * FROM playlist WHERE id = ?",
                    (playlist_id,),
                ).fetchone()
                if row is None:
                    raise DataTidakDitemukanError("Playlist", playlist_id)
                playlist = Playlist(
                    nama=row["nama"],
                    playlist_id=row["id"],
                    pengguna_id=row["pengguna_id"],
                )
                return self._load_audio_items(conn, playlist)
        except sqlite3.Error as e:
            raise DatabaseError(str(e)) from e

    def get_all(self):
        try:
            with self._db.get_connection() as conn:
                rows = conn.execute("SELECT * FROM playlist ORDER BY id ASC").fetchall()
                result = []
                for row in rows:
                    playlist = Playlist(
                        nama=row["nama"],
                        playlist_id=row["id"],
                        pengguna_id=row["pengguna_id"],
                    )
                    result.append(self._load_audio_items(conn, playlist))
                return result
        except sqlite3.Error as e:
            raise DatabaseError(str(e)) from e

    def get_by_pengguna(self, pengguna_id):
        try:
            with self._db.get_connection() as conn:
                rows = conn.execute(
                    "SELECT * FROM playlist WHERE pengguna_id = ? ORDER BY id ASC",
                    (pengguna_id,),
                ).fetchall()
                result = []
                for row in rows:
                    playlist = Playlist(
                        nama=row["nama"],
                        playlist_id=row["id"],
                        pengguna_id=row["pengguna_id"],
                    )
                    result.append(self._load_audio_items(conn, playlist))
                return result
        except sqlite3.Error as e:
            raise DatabaseError(str(e)) from e

    def update(self, playlist):
        try:
            with self._db.get_connection() as conn:
                cursor = conn.execute(
                    "UPDATE playlist SET nama = ? WHERE id = ?",
                    (playlist.nama, playlist.id),
                )
                if cursor.rowcount == 0:
                    raise DataTidakDitemukanError("Playlist", playlist.id)
                return playlist
        except sqlite3.Error as e:
            raise DatabaseError(str(e)) from e

    def delete(self, playlist_id):
        try:
            with self._db.get_connection() as conn:
                cursor = conn.execute(
                    "DELETE FROM playlist WHERE id = ?",
                    (playlist_id,),
                )
                if cursor.rowcount == 0:
                    raise DataTidakDitemukanError("Playlist", playlist_id)
        except sqlite3.Error as e:
            raise DatabaseError(str(e)) from e

    def tambah_audio(self, playlist, audio):
        try:
            with self._db.get_connection() as conn:
                existing = conn.execute(
                    "SELECT 1 FROM playlist_item WHERE playlist_id = ? AND audio_id = ?",
                    (playlist.id, audio.id),
                ).fetchone()
                if existing is not None:
                    raise LaguDuplikatError(playlist.nama, audio.judul)
                conn.execute(
                    "INSERT INTO playlist_item (playlist_id, audio_id) VALUES (?, ?)",
                    (playlist.id, audio.id),
                )
        except sqlite3.Error as e:
            raise DatabaseError(str(e)) from e

    def hapus_audio(self, playlist_id, audio_id):
        try:
            with self._db.get_connection() as conn:
                cursor = conn.execute(
                    "DELETE FROM playlist_item WHERE playlist_id = ? AND audio_id = ?",
                    (playlist_id, audio_id),
                )
                if cursor.rowcount == 0:
                    raise DataTidakDitemukanError(
                        "Item Playlist", f"{playlist_id}-{audio_id}"
                    )
        except sqlite3.Error as e:
            raise DatabaseError(str(e)) from e
