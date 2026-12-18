from repositories import (
    AudioRepository,
    DatabaseManager,
    PenggunaRepository,
    PlaylistRepository,
)
from services import MusikService
from ui import MusikStreamingApp


def main():
    db_manager = DatabaseManager()
    db_manager.init_schema()
    db_manager.seed_initial_data()

    audio_repo = AudioRepository(db_manager)
    pengguna_repo = PenggunaRepository(db_manager)
    playlist_repo = PlaylistRepository(db_manager)

    service = MusikService(audio_repo, pengguna_repo, playlist_repo)
    app = MusikStreamingApp(service)
    app.run()


if __name__ == "__main__":
    main()
