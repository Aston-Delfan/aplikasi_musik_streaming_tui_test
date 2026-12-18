import os
import sqlite3
from pathlib import Path

from exceptions import DatabaseError


class DatabaseManager:
    """Mengelola koneksi SQLite, inisialisasi skema, dan data awal."""

    def __init__(self, db_path=None):
        if db_path is None:
            project_root = Path(__file__).resolve().parents[2]
            data_dir = project_root / "data"
            os.makedirs(data_dir, exist_ok=True)
            db_path = data_dir / "musik_streaming.db"
        self._db_path = str(db_path)

    @property
    def db_path(self):
        return self._db_path

    def get_connection(self):
        try:
            conn = sqlite3.connect(self._db_path)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON")
            return conn
        except sqlite3.Error as e:
            raise DatabaseError(str(e)) from e

    def init_schema(self):
        try:
            with self.get_connection() as conn:
                conn.executescript(
                    """
                    CREATE TABLE IF NOT EXISTS pengguna (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        username TEXT NOT NULL UNIQUE,
                        tipe TEXT NOT NULL CHECK (tipe IN ('free', 'premium')),
                        sisa_skip INTEGER NOT NULL DEFAULT 6,
                        kualitas TEXT NOT NULL DEFAULT '320 kbps'
                    );

                    CREATE TABLE IF NOT EXISTS audio (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        judul TEXT NOT NULL,
                        durasi INTEGER NOT NULL CHECK (durasi > 0),
                        jenis TEXT NOT NULL CHECK (jenis IN ('lagu', 'podcast')),
                        artis_atau_host TEXT NOT NULL,
                        nomor_episode INTEGER,
                        file_path TEXT
                    );

                    CREATE TABLE IF NOT EXISTS playlist (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        nama TEXT NOT NULL,
                        pengguna_id INTEGER NOT NULL,
                        FOREIGN KEY (pengguna_id) REFERENCES pengguna(id) ON DELETE CASCADE
                    );

                    CREATE TABLE IF NOT EXISTS playlist_item (
                        playlist_id INTEGER NOT NULL,
                        audio_id INTEGER NOT NULL,
                        PRIMARY KEY (playlist_id, audio_id),
                        FOREIGN KEY (playlist_id) REFERENCES playlist(id) ON DELETE CASCADE,
                        FOREIGN KEY (audio_id) REFERENCES audio(id) ON DELETE CASCADE
                    );

                    CREATE TABLE IF NOT EXISTS unduhan (
                        pengguna_id INTEGER NOT NULL,
                        audio_id INTEGER NOT NULL,
                        PRIMARY KEY (pengguna_id, audio_id),
                        FOREIGN KEY (pengguna_id) REFERENCES pengguna(id) ON DELETE CASCADE,
                        FOREIGN KEY (audio_id) REFERENCES audio(id) ON DELETE CASCADE
                    );
                    """
                )
                kolom_audio = {
                    row["name"]
                    for row in conn.execute("PRAGMA table_info(audio)").fetchall()
                }
                if "file_path" not in kolom_audio:
                    conn.execute("ALTER TABLE audio ADD COLUMN file_path TEXT")
        except sqlite3.Error as e:
            raise DatabaseError(str(e)) from e

    def seed_initial_data(self):
        """Mengisi data contoh bila database masih kosong."""
        try:
            with self.get_connection() as conn:
                jml_pengguna = conn.execute("SELECT COUNT(*) FROM pengguna").fetchone()[0]
                jml_audio = conn.execute("SELECT COUNT(*) FROM audio").fetchone()[0]

                if jml_pengguna == 0:
                    conn.execute(
                        "INSERT INTO pengguna (username, tipe, sisa_skip, kualitas) VALUES (?, ?, ?, ?)",
                        ("ibal", "free", 6, "128 kbps"),
                    )
                    conn.execute(
                        "INSERT INTO pengguna (username, tipe, sisa_skip, kualitas) VALUES (?, ?, ?, ?)",
                        ("sari", "premium", 0, "320 kbps"),
                    )

                if jml_audio == 0:
                    sample_audio = [
                        ("Senja di Kuta", 215, "lagu", "Arya", None),
                        ("Langit Biru", 228, "lagu", "Dewi", None),
                        ("Iqro", 215, "lagu", "Raim Laode", None),
                        ("Ngobrol Teknologi", 1800, "podcast", "Budi", 12),
                        ("Cerita Malam", 1500, "podcast", "Rina", 5),
                    ]
                    conn.executemany(
                        "INSERT INTO audio (judul, durasi, jenis, artis_atau_host, nomor_episode) VALUES (?, ?, ?, ?, ?)",
                        sample_audio,
                    )

                jml_playlist = conn.execute("SELECT COUNT(*) FROM playlist").fetchone()[0]
                if jml_playlist == 0:
                    user_row = conn.execute(
                        "SELECT id FROM pengguna WHERE username = ?", ("sari",)
                    ).fetchone()
                    if user_row:
                        cursor = conn.execute(
                            "INSERT INTO playlist (nama, pengguna_id) VALUES (?, ?)",
                            ("Lagu Santai", user_row["id"]),
                        )
                        playlist_id = cursor.lastrowid
                        lagu_rows = conn.execute(
                            "SELECT id FROM audio WHERE jenis = ? LIMIT 2", ("lagu",)
                        ).fetchall()
                        for row in lagu_rows:
                            conn.execute(
                                "INSERT OR IGNORE INTO playlist_item (playlist_id, audio_id) VALUES (?, ?)",
                                (playlist_id, row["id"]),
                            )
        except sqlite3.Error as e:
            raise DatabaseError(str(e)) from e
