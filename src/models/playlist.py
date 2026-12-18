from exceptions import LaguDuplikatError, NamaPlaylistKosongError

from .audio import Audio


class Playlist:
    """Representasi playlist yang berisi daftar audio milik pengguna."""

    def __init__(self, nama, playlist_id=None, pengguna_id=None):
        self._id = playlist_id
        self._pengguna_id = pengguna_id
        self.nama = nama
        self._daftar_lagu = []

    @property
    def id(self):
        return self._id

    @id.setter
    def id(self, nilai):
        self._id = nilai

    @property
    def pengguna_id(self):
        return self._pengguna_id

    @pengguna_id.setter
    def pengguna_id(self, nilai):
        self._pengguna_id = nilai

    @property
    def nama(self):
        return self._nama

    @nama.setter
    def nama(self, nilai):
        if not isinstance(nilai, str) or not nilai.strip():
            raise NamaPlaylistKosongError(nilai)
        self._nama = nilai.strip()

    @property
    def daftar_lagu(self):
        return list(self._daftar_lagu)

    def tambah_lagu(self, lagu):
        if lagu in self._daftar_lagu:
            raise LaguDuplikatError(self._nama, lagu.judul)
        self._daftar_lagu.append(lagu)

    def hapus_lagu(self, lagu):
        if lagu in self._daftar_lagu:
            self._daftar_lagu.remove(lagu)

    def __str__(self):
        total = sum(lagu.durasi for lagu in self._daftar_lagu)
        return f"Playlist {self._nama}: {len(self._daftar_lagu)} lagu, {Audio.format_durasi(total)}"
