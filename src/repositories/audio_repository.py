import sqlite3

from exceptions import DataTidakDitemukanError, DatabaseError
from models import EpisodePodcast, Lagu

from .base_repository import BaseRepository


class AudioRepository(BaseRepository):
    """Repository untuk operasi CRUD tabel audio (Lagu & EpisodePodcast)."""

    @staticmethod
    def _row_to_model(row):
        file_path = row["file_path"] if "file_path" in row.keys() else None
        if row["jenis"] == "lagu":
            return Lagu(
                judul=row["judul"],
                durasi=row["durasi"],
                artis=row["artis_atau_host"],
                audio_id=row["id"],
                file_path=file_path,
            )
        return EpisodePodcast(
            judul=row["judul"],
            durasi=row["durasi"],
            host=row["artis_atau_host"],
            nomor=row["nomor_episode"] or 1,
            audio_id=row["id"],
            file_path=file_path,
        )

    def create(self, audio):
        jenis = "lagu" if isinstance(audio, Lagu) else "podcast"
        artis_atau_host = audio.artis if isinstance(audio, Lagu) else audio.host
        nomor_episode = None if isinstance(audio, Lagu) else audio.nomor

        try:
            with self._db.get_connection() as conn:
                cursor = conn.execute(
                    """
                    INSERT INTO audio (judul, durasi, jenis, artis_atau_host, nomor_episode, file_path)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        audio.judul,
                        audio.durasi,
                        jenis,
                        artis_atau_host,
                        nomor_episode,
                        audio.file_path,
                    ),
                )
                audio.id = cursor.lastrowid
                return audio
        except sqlite3.Error as e:
            raise DatabaseError(str(e)) from e

    def get_by_id(self, audio_id):
        try:
            with self._db.get_connection() as conn:
                row = conn.execute(
                    "SELECT * FROM audio WHERE id = ?",
                    (audio_id,),
                ).fetchone()
                if row is None:
                    raise DataTidakDitemukanError("Audio", audio_id)
                return self._row_to_model(row)
        except sqlite3.Error as e:
            raise DatabaseError(str(e)) from e

    def get_all(self):
        try:
            with self._db.get_connection() as conn:
                rows = conn.execute("SELECT * FROM audio ORDER BY id ASC").fetchall()
                return [self._row_to_model(row) for row in rows]
        except sqlite3.Error as e:
            raise DatabaseError(str(e)) from e

    def search_by_judul(self, kata_kunci):
        try:
            with self._db.get_connection() as conn:
                rows = conn.execute(
                    "SELECT * FROM audio WHERE judul LIKE ? OR artis_atau_host LIKE ? ORDER BY id ASC",
                    (f"%{kata_kunci}%", f"%{kata_kunci}%"),
                ).fetchall()
                return [self._row_to_model(row) for row in rows]
        except sqlite3.Error as e:
            raise DatabaseError(str(e)) from e

    def update(self, audio):
        jenis = "lagu" if isinstance(audio, Lagu) else "podcast"
        artis_atau_host = audio.artis if isinstance(audio, Lagu) else audio.host
        nomor_episode = None if isinstance(audio, Lagu) else audio.nomor

        try:
            with self._db.get_connection() as conn:
                cursor = conn.execute(
                    """
                    UPDATE audio
                    SET judul = ?, durasi = ?, jenis = ?, artis_atau_host = ?, nomor_episode = ?, file_path = ?
                    WHERE id = ?
                    """,
                    (
                        audio.judul,
                        audio.durasi,
                        jenis,
                        artis_atau_host,
                        nomor_episode,
                        audio.file_path,
                        audio.id,
                    ),
                )
                if cursor.rowcount == 0:
                    raise DataTidakDitemukanError("Audio", audio.id)
                return audio
        except sqlite3.Error as e:
            raise DatabaseError(str(e)) from e

    def delete(self, audio_id):
        try:
            with self._db.get_connection() as conn:
                cursor = conn.execute(
                    "DELETE FROM audio WHERE id = ?",
                    (audio_id,),
                )
                if cursor.rowcount == 0:
                    raise DataTidakDitemukanError("Audio", audio_id)
        except sqlite3.Error as e:
            raise DatabaseError(str(e)) from e
