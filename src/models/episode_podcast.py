from .audio import Audio


class EpisodePodcast(Audio):
    """Representasi konten audio bertipe episode podcast."""

    def __init__(self, judul, durasi, host, nomor, audio_id=None, file_path=None):
        super().__init__(judul, durasi, audio_id=audio_id, file_path=file_path)
        self._host = host.strip() if isinstance(host, str) else host
        self._nomor = int(nomor)

    @property
    def host(self):
        return self._host

    @host.setter
    def host(self, nilai):
        self._host = nilai.strip() if isinstance(nilai, str) else nilai

    @property
    def nomor(self):
        return self._nomor

    @nomor.setter
    def nomor(self, nilai):
        self._nomor = int(nilai)

    def putar(self):
        return f"Memutar podcast {self.judul} eps. {self._nomor} bersama {self._host}"

    def __str__(self):
        return f"{self.judul} bersama {self._host} (eps. {self._nomor}, {Audio.format_durasi(self.durasi)})"

    def __eq__(self, other):
        return (
            isinstance(other, EpisodePodcast)
            and self.judul == other.judul
            and self._host == other._host
            and self._nomor == other._nomor
        )
