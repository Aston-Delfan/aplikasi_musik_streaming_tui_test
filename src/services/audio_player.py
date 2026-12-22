import ctypes
from pathlib import Path
import sys

from exceptions import FileAudioTidakDitemukanError, MusikStreamingError


class AudioPlayer:
    """Pemutar file audio lokal berbasis pygame.mixer dengan fallback Windows MCI."""

    _MCI_ALIAS = "musik_streaming_tui_audio"

    def __init__(self):
        self._initialized = False
        self._mixer = None
        self._using_mci = False

    def _ensure_mixer(self):
        if self._initialized:
            return
        try:
            import pygame

            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=4096)
            self._mixer = pygame.mixer
            self._initialized = True
        except ImportError as e:
            raise MusikStreamingError(
                "Library 'pygame-ce' belum terpasang. Jalankan: pip install -r requirements.txt"
            ) from e
        except Exception as e:
            raise MusikStreamingError(f"Gagal menginisialisasi perangkat audio: {e}") from e

    @staticmethod
    def _resolve_path(file_path):
        path = Path(file_path)
        if path.is_file():
            return path.resolve()
        project_root = Path(__file__).resolve().parents[2]
        relative_path = project_root / file_path
        if relative_path.is_file():
            return relative_path.resolve()
        raise FileAudioTidakDitemukanError(file_path)

    @staticmethod
    def _mci_send(command):
        winmm = ctypes.windll.winmm
        err_code = winmm.mciSendStringW(command, None, 0, None)
        if err_code != 0:
            buf = ctypes.create_unicode_buffer(256)
            winmm.mciGetErrorStringW(err_code, buf, 256)
            raise RuntimeError(buf.value or f"MCI error {err_code}")

    def _play_with_mci(self, resolved):
        self._stop_mci()
        self._mci_send(f'open "{resolved}" alias {self._MCI_ALIAS}')
        self._mci_send(f"play {self._MCI_ALIAS}")
        self._using_mci = True

    def _stop_mci(self):
        if sys.platform == "win32" and self._using_mci:
            try:
                ctypes.windll.winmm.mciSendStringW(f"stop {self._MCI_ALIAS}", None, 0, None)
                ctypes.windll.winmm.mciSendStringW(f"close {self._MCI_ALIAS}", None, 0, None)
            except Exception:
                pass
            self._using_mci = False

    def play(self, file_path):
        resolved = self._resolve_path(file_path)
        self.stop()
        self._ensure_mixer()
        try:
            self._mixer.music.load(str(resolved))
            self._mixer.music.play()
        except Exception as pygame_err:
            if sys.platform == "win32":
                try:
                    self._play_with_mci(resolved)
                    return
                except Exception as mci_err:
                    raise MusikStreamingError(
                        f"Gagal memutar '{resolved.name}': {pygame_err} | MCI: {mci_err}. "
                        "Pastikan file benar-benar berformat MP3/WAV yang valid."
                    ) from mci_err
            raise MusikStreamingError(
                f"Gagal memutar file '{resolved.name}': {pygame_err}"
            ) from pygame_err

    def is_playing(self):
        if sys.platform == "win32" and self._using_mci:
            try:
                buf = ctypes.create_unicode_buffer(256)
                err_code = ctypes.windll.winmm.mciSendStringW(
                    f"status {self._MCI_ALIAS} mode", buf, 256, None
                )
                if err_code == 0:
                    return buf.value.strip().lower() == "playing"
            except Exception:
                return False
            return False
        if self._initialized and self._mixer is not None:
            try:
                return bool(self._mixer.music.get_busy())
            except Exception:
                return False
        return False

    def stop(self):
        self._stop_mci()
        if self._initialized and self._mixer is not None:
            try:
                self._mixer.music.stop()
                self._mixer.music.unload()
            except Exception:
                pass
