from abc import ABC, abstractmethod

from exceptions import DurasiTidakValidError


class Audio(ABC):
    """Abstract base class untuk seluruh konten audio."""

    jumlah_audio = 0

    def __init__(self, judul, durasi, audio_id=None, file_path=None):
        self._id = audio_id
        self._judul = judul.strip() if isinstance(judul, str) else judul
        self.durasi = durasi
        self.file_path = file_path
        Audio.jumlah_audio += 1

    @property
    def id(self):
        return self._id

    @id.setter
    def id(self, nilai):
        self._id = nilai

    @property
    def judul(self):
        return self._judul

    @judul.setter
    def judul(self, nilai):
        self._judul = nilai.strip() if isinstance(nilai, str) else nilai

    @property
    def durasi(self):
        return self._durasi

    @durasi.setter
    def durasi(self, nilai):
        if nilai <= 0:
            raise DurasiTidakValidError(nilai)
        self._durasi = nilai

    @property
    def file_path(self):
        return self._file_path

    @file_path.setter
    def file_path(self, nilai):
        if isinstance(nilai, str):
            nilai = nilai.strip() or None
        self._file_path = nilai

    @staticmethod
    def format_durasi(detik):
        return f"{detik // 60}:{detik % 60:02d}"

    @abstractmethod
    def putar(self):
        return f"Memutar {self._judul}"
