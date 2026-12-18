from exceptions import FormatTeksLaguError

from .audio import Audio


class Lagu(Audio):
    """Representasi konten audio bertipe lagu."""

    def __init__(self, judul, durasi, artis, audio_id=None, file_path=None):
        super().__init__(judul, durasi, audio_id=audio_id, file_path=file_path)
        self._artis = artis.strip() if isinstance(artis, str) else artis

    @property
    def artis(self):
        return self._artis

    @artis.setter
    def artis(self, nilai):
        self._artis = nilai.strip() if isinstance(nilai, str) else nilai

    @classmethod
    def dari_teks(cls, teks):
        try:
            judul, artis, waktu = teks.split("-")
            menit, detik = waktu.split(":")
            return cls(judul.strip(), int(menit) * 60 + int(detik), artis.strip())
        except ValueError as e:
            raise FormatTeksLaguError(teks) from e

    def putar(self):
        return f"Memutar lagu {self.judul} oleh {self._artis}"

    def __str__(self):
        return f"{self.judul} oleh {self._artis} ({Audio.format_durasi(self.durasi)})"

    def __eq__(self, other):
        return (
            isinstance(other, Lagu)
            and self.judul == other.judul
            and self._artis == other._artis
        )
