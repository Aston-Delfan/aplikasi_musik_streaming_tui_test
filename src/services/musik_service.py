from exceptions import AksesDitolakError
from models import (
    EpisodePodcast,
    Lagu,
    PenggunaFree,
    PenggunaPremium,
    Playlist,
)


from .audio_player import AudioPlayer


class MusikService:
    """Service layer yang menghubungkan UI dengan domain model dan repository."""

    def __init__(self, audio_repo, pengguna_repo, playlist_repo, audio_player=None):
        self._audio_repo = audio_repo
        self._pengguna_repo = pengguna_repo
        self._playlist_repo = playlist_repo
        self._audio_player = audio_player or AudioPlayer()

    # === AUDIO ===
    def semua_audio(self):
        return self._audio_repo.get_all()

    def ambil_audio(self, audio_id):
        return self._audio_repo.get_by_id(audio_id)

    def cari_audio(self, kata_kunci):
        kata = kata_kunci.strip()
        if not kata:
            return self.semua_audio()
        return self._audio_repo.search_by_judul(kata)

    def tambah_lagu(self, judul, durasi, artis, file_path=None):
        lagu = Lagu(judul=judul, durasi=int(durasi), artis=artis, file_path=file_path)
        return self._audio_repo.create(lagu)

    def tambah_lagu_dari_teks(self, teks):
        lagu = Lagu.dari_teks(teks)
        return self._audio_repo.create(lagu)

    def tambah_podcast(self, judul, durasi, host, nomor, file_path=None):
        podcast = EpisodePodcast(
            judul=judul,
            durasi=int(durasi),
            host=host,
            nomor=int(nomor),
            file_path=file_path,
        )
        return self._audio_repo.create(podcast)

    def ubah_audio(self, audio_id, judul, durasi, artis_atau_host, nomor=None, file_path=None):
        audio = self._audio_repo.get_by_id(audio_id)
        audio.judul = judul
        audio.durasi = int(durasi)
        audio.file_path = file_path
        if isinstance(audio, Lagu):
            audio.artis = artis_atau_host
        else:
            audio.host = artis_atau_host
            if nomor is not None:
                audio.nomor = int(nomor)
        return self._audio_repo.update(audio)

    def hapus_audio(self, audio_id):
        self._audio_repo.delete(audio_id)

    # === PENGGUNA ===
    def semua_pengguna(self):
        return self._pengguna_repo.get_all()

    def ambil_pengguna(self, pengguna_id):
        return self._pengguna_repo.get_by_id(pengguna_id)

    def tambah_pengguna(self, username, tipe="free"):
        if tipe == "premium":
            pengguna = PenggunaPremium(username=username)
        else:
            pengguna = PenggunaFree(username=username)
        return self._pengguna_repo.create(pengguna)

    def ubah_pengguna(self, pengguna_id, username, tipe, reset_skip=False):
        pengguna_lama = self._pengguna_repo.get_by_id(pengguna_id)
        if tipe == "premium":
            pengguna_baru = PenggunaPremium(username=username, pengguna_id=pengguna_id)
        else:
            sisa = (
                PenggunaFree.BATAS_SKIP
                if reset_skip or not isinstance(pengguna_lama, PenggunaFree)
                else pengguna_lama.sisa_skip
            )
            pengguna_baru = PenggunaFree(
                username=username, sisa_skip=sisa, pengguna_id=pengguna_id
            )
        return self._pengguna_repo.update(pengguna_baru)

    def hapus_pengguna(self, pengguna_id):
        self._pengguna_repo.delete(pengguna_id)

    def putar_audio(self, pengguna_id, audio_id):
        pengguna = self._pengguna_repo.get_by_id(pengguna_id)
        audio = self._audio_repo.get_by_id(audio_id)
        pesan = pengguna.putar(audio)
        if audio.file_path:
            self._audio_player.play(audio.file_path)
            return f"{pesan} ♫"
        return pesan

    def skip_audio(self, pengguna_id):
        pengguna = self._pengguna_repo.get_by_id(pengguna_id)
        pesan = pengguna.skip()
        self._audio_player.stop()
        if isinstance(pengguna, PenggunaFree):
            self._pengguna_repo.update(pengguna)
        return pesan

    def hentikan_audio(self):
        self._audio_player.stop()

    def sedang_memutar_file(self):
        return self._audio_player.is_playing()

    def unduh_audio(self, pengguna_id, audio_id):
        pengguna = self._pengguna_repo.get_by_id(pengguna_id)
        if not isinstance(pengguna, PenggunaPremium):
            raise AksesDitolakError(
                f"Pengguna '{pengguna.username}' bertipe Free. Upgrade ke Premium untuk mengunduh."
            )
        audio = self._audio_repo.get_by_id(audio_id)
        self._pengguna_repo.tambah_unduhan(pengguna, audio)
        return pengguna.unduh(audio)

    def daftar_unduhan(self, pengguna_id):
        return self._pengguna_repo.get_unduhan(pengguna_id)

    # === PLAYLIST ===
    def playlist_pengguna(self, pengguna_id):
        return self._playlist_repo.get_by_pengguna(pengguna_id)

    def ambil_playlist(self, playlist_id):
        return self._playlist_repo.get_by_id(playlist_id)

    def buat_playlist(self, pengguna_id, nama):
        self._pengguna_repo.get_by_id(pengguna_id)
        playlist = Playlist(nama=nama, pengguna_id=pengguna_id)
        return self._playlist_repo.create(playlist)

    def ubah_nama_playlist(self, playlist_id, nama_baru):
        playlist = self._playlist_repo.get_by_id(playlist_id)
        playlist.nama = nama_baru
        return self._playlist_repo.update(playlist)

    def hapus_playlist(self, playlist_id):
        self._playlist_repo.delete(playlist_id)

    def tambah_ke_playlist(self, playlist_id, audio_id):
        playlist = self._playlist_repo.get_by_id(playlist_id)
        audio = self._audio_repo.get_by_id(audio_id)
        playlist.tambah_lagu(audio)
        self._playlist_repo.tambah_audio(playlist, audio)
        return playlist

    def hapus_dari_playlist(self, playlist_id, audio_id):
        self._playlist_repo.hapus_audio(playlist_id, audio_id)
