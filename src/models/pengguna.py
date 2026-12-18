from abc import ABC, abstractmethod

from exceptions import BatasSkipHabisError, UnduhanDuplikatError, UsernameKosongError

from .playlist import Playlist


class Pengguna(ABC):
    """Abstract base class untuk pengguna aplikasi musik streaming."""

    def __init__(self, username, pengguna_id=None):
        self._id = pengguna_id
        self.username = username
        self._playlists = [Playlist("Lagu Disukai")]

    @property
    def id(self):
        return self._id

    @id.setter
    def id(self, nilai):
        self._id = nilai

    @property
    def username(self):
        return self._username

    @username.setter
    def username(self, nilai):
        if not isinstance(nilai, str) or not nilai.strip():
            raise UsernameKosongError(nilai)
        self._username = nilai.strip()

    @property
    def playlists(self):
        return list(self._playlists)

    def buat_playlist(self, nama):
        playlist = Playlist(nama)
        self._playlists.append(playlist)
        return playlist

    @abstractmethod
    def putar(self, audio):
        return audio.putar()

    def skip(self):
        return f"{self._username} melewati lagu"


class PenggunaFree(Pengguna):
    """Pengguna gratis dengan iklan dan batas skip harian."""

    BATAS_SKIP = 6

    def __init__(self, username, sisa_skip=None, pengguna_id=None):
        super().__init__(username, pengguna_id=pengguna_id)
        self._sisa_skip = (
            PenggunaFree.BATAS_SKIP if sisa_skip is None else int(sisa_skip)
        )

    @property
    def sisa_skip(self):
        return self._sisa_skip

    @sisa_skip.setter
    def sisa_skip(self, nilai):
        self._sisa_skip = max(0, int(nilai))

    def putar(self, audio):
        return f"[Iklan] {super().putar(audio)}"

    def skip(self):
        if self._sisa_skip <= 0:
            raise BatasSkipHabisError(self._username, PenggunaFree.BATAS_SKIP)
        self._sisa_skip -= 1
        return f"{super().skip()} (sisa skip: {self._sisa_skip})"


class DownloadMixin:
    """Mixin untuk kemampuan mengunduh konten audio secara offline."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._unduhan = []

    @property
    def unduhan(self):
        return list(self._unduhan)

    def unduh(self, audio):
        if audio in self._unduhan:
            raise UnduhanDuplikatError(self._username, audio.judul)
        self._unduhan.append(audio)
        return f"{audio.judul} berhasil diunduh"


class PenggunaPremium(DownloadMixin, Pengguna):
    """Pengguna berbayar tanpa iklan, skip tak terbatas, dan fitur unduh."""

    def __init__(self, username, kualitas="320 kbps", pengguna_id=None):
        super().__init__(username, pengguna_id=pengguna_id)
        self._kualitas = kualitas

    @property
    def kualitas(self):
        return self._kualitas

    def putar(self, audio):
        return f"{super().putar(audio)} [{self._kualitas}]"
