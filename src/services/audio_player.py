from pathlib import Path

from exceptions import FileAudioTidakDitemukanError, MusikStreamingError


class AudioPlayer:
    """Pemutar file audio lokal berbasis pygame.mixer."""

    def __init__(self):
        self._initialized = False
        self._mixer = None

    def _ensure_mixer(self):
        if self._initialized:
            return
        try:
            import pygame

            if not pygame.mixer.get_init():
                pygame.mixer.init()
            self._mixer = pygame.mixer
            self._initialized = True
        except ImportError as e:
            raise MusikStreamingError(
                "Library 'pygame' belum terpasang. Jalankan: pip install -r requirements.txt"
            ) from e
        except Exception as e:
            raise MusikStreamingError(f"Gagal menginisialisasi perangkat audio: {e}") from e

    @staticmethod
    def _resolve_path(file_path):
        path = Path(file_path)
        if path.is_file():
            return path
        project_root = Path(__file__).resolve().parents[2]
        relative_path = project_root / file_path
        if relative_path.is_file():
            return relative_path
        raise FileAudioTidakDitemukanError(file_path)

    def play(self, file_path):
        resolved = self._resolve_path(file_path)
        self._ensure_mixer()
        try:
            self._mixer.music.stop()
            self._mixer.music.load(str(resolved))
            self._mixer.music.play()
        except Exception as e:
            raise MusikStreamingError(f"Gagal memutar file '{resolved.name}': {e}") from e

    def stop(self):
        if self._initialized and self._mixer is not None:
            try:
                self._mixer.music.stop()
            except Exception:
                pass
