import time

from rich.markup import escape
from rich.text import Text
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.widgets import (
    Button,
    DataTable,
    Footer,
    Header,
    Input,
    Label,
    Select,
    Static,
    TabbedContent,
    TabPane,
)

from exceptions import MusikStreamingError
from models import Audio, Lagu, PenggunaFree


class MusikStreamingApp(App):
    """Aplikasi TUI Musik Streaming berbasis Textual dan SQLite."""

    TITLE = "Aplikasi Musik Streaming — Kelompok Warung"
    SUB_TITLE = "OOP Python • Textual TUI • SQLite"

    CSS = """
    Screen {
        layout: vertical;
    }

    #status-bar {
        height: auto;
        padding: 1 2;
        background: $panel;
        border-bottom: solid $primary;
    }

    #status-bar Horizontal {
        height: auto;
        align: left middle;
    }

    #status-pengguna {
        width: 1fr;
        text-style: bold;
        border-right: solid $primary;
        padding-right: 2;
        margin-right: 2;
    }

    #status-putar {
        width: 2fr;
        color: $accent;
        padding-right: 2;
    }

    #btn-keluar {
        min-width: 14;
    }

    .section-title {
        text-style: bold;
        margin: 1 0 0 0;
        color: $secondary;
    }

    .row-actions {
        height: auto;
        margin: 1 0;
    }

    .row-actions Button {
        margin-right: 1;
    }

    .form-box {
        height: auto;
        padding: 1;
        border: round $primary-darken-2;
        margin: 1 0;
    }

    .form-row {
        height: auto;
        margin-bottom: 1;
    }

    .form-row Input, .form-row Select {
        width: 1fr;
        margin-right: 1;
    }

    DataTable {
        height: 12;
        border: solid $surface-lighten-2;
        margin-bottom: 1;
    }
    """

    BINDINGS = [
        Binding("q", "keluar", "Keluar"),
        Binding("r", "refresh_semua", "Refresh Data"),
        Binding("s", "stop_audio", "Stop Audio"),
    ]

    def __init__(self, service):
        super().__init__()
        self._service = service
        self._active_user_id = None
        self._selected_audio_id = None
        self._selected_playlist_id = None
        self._selected_playlist_audio_id = None
        self._selected_user_row_id = None
        self._is_playing = False
        self._play_queue: list[int] = []
        self._play_queue_index = 0
        self._play_source = "Katalog"
        self._play_started_at = 0.0
        self._current_duration = 0
        self._current_has_file = False

    def compose(self) -> ComposeResult:
        yield Header()
        with Vertical(id="status-bar"):
            with Horizontal():
                yield Static("Pengguna Aktif: -", id="status-pengguna")
                yield Static("Status Putar: Belum ada audio diputar", id="status-putar")
                yield Button("Keluar", id="btn-keluar", variant="error")

        with TabbedContent():
            with TabPane("Katalog & Pemutar", id="tab-audio"):
                with VerticalScroll():
                    with Horizontal(classes="form-row"):
                        yield Input(
                            placeholder="Cari judul atau artis/host...",
                            id="input-cari-audio",
                        )
                        yield Button("Cari", id="btn-cari-audio", variant="primary")
                        yield Button("Reset", id="btn-reset-audio")

                    yield DataTable(id="tabel-audio")

                    with Horizontal(classes="row-actions"):
                        yield Button("Putar", id="btn-putar", variant="success")
                        yield Button("Stop", id="btn-stop", variant="default")
                        yield Button("Skip", id="btn-skip", variant="warning")
                        yield Button("Unduh", id="btn-unduh", variant="primary")
                        yield Button("Isi Form Ubah", id="btn-isi-ubah-audio")
                        yield Button("Hapus Audio", id="btn-hapus-audio", variant="error")

                    with Vertical(classes="form-box"):
                        yield Label("Tambah / Ubah Audio", classes="section-title")
                        with Horizontal(classes="form-row"):
                            yield Select(
                                [("Lagu", "lagu"), ("Podcast", "podcast")],
                                value="lagu",
                                id="select-jenis-audio",
                            )
                            yield Input(placeholder="Judul audio", id="input-judul-audio")
                            yield Input(
                                placeholder="Durasi (detik)", id="input-durasi-audio"
                            )
                        with Horizontal(classes="form-row"):
                            yield Input(
                                placeholder="Artis / Host", id="input-artis-audio"
                            )
                            yield Input(
                                placeholder="No. Episode (khusus podcast)",
                                id="input-nomor-podcast",
                            )
                            yield Input(
                                placeholder="Path file audio (opsional, mis. assets/audio/lagu.mp3)",
                                id="input-file-audio",
                            )
                        with Horizontal(classes="row-actions"):
                            yield Button(
                                "Tambah Audio", id="btn-tambah-audio", variant="success"
                            )
                            yield Button(
                                "Simpan Perubahan",
                                id="btn-simpan-audio",
                                variant="primary",
                            )

                    with Vertical(classes="form-box"):
                        yield Label(
                            "Tambah Cepat Lagu dari Teks (judul-artis-menit:detik)",
                            classes="section-title",
                        )
                        with Horizontal(classes="form-row"):
                            yield Input(
                                placeholder="Contoh: Pelangi-Hivi-3:45",
                                id="input-teks-lagu",
                            )
                            yield Button(
                                "Tambah dari Teks",
                                id="btn-tambah-teks",
                                variant="primary",
                            )

            with TabPane("Playlist", id="tab-playlist"):
                with VerticalScroll():
                    yield Label("Daftar Playlist Pengguna Aktif", classes="section-title")
                    yield DataTable(id="tabel-playlist")

                    with Horizontal(classes="form-row"):
                        yield Input(
                            placeholder="Nama playlist baru / nama baru",
                            id="input-nama-playlist",
                        )
                        yield Button(
                            "Buat Playlist", id="btn-buat-playlist", variant="success"
                        )
                        yield Button(
                            "Ubah Nama", id="btn-ubah-playlist", variant="primary"
                        )
                        yield Button(
                            "Hapus Playlist", id="btn-hapus-playlist", variant="error"
                        )

                    yield Label("Isi Audio dalam Playlist Terpilih", classes="section-title")
                    yield DataTable(id="tabel-playlist-item")

                    with Horizontal(classes="row-actions"):
                        yield Button(
                            "Putar Playlist",
                            id="btn-putar-playlist",
                            variant="success",
                        )
                        yield Button(
                            "Stop",
                            id="btn-stop-playlist",
                            variant="default",
                        )
                        yield Button(
                            "Skip",
                            id="btn-skip-playlist",
                            variant="warning",
                        )
                        yield Button(
                            "Tambah Audio Terpilih (dari Tab Katalog)",
                            id="btn-tambah-ke-playlist",
                            variant="primary",
                        )
                        yield Button(
                            "Hapus Item dari Playlist",
                            id="btn-hapus-dari-playlist",
                            variant="error",
                        )

            with TabPane("Pengguna & Unduhan", id="tab-pengguna"):
                with VerticalScroll():
                    yield Label("Daftar Pengguna", classes="section-title")
                    yield DataTable(id="tabel-pengguna")

                    with Horizontal(classes="row-actions"):
                        yield Button(
                            "Jadikan Pengguna Aktif",
                            id="btn-pilih-pengguna",
                            variant="success",
                        )
                        yield Button(
                            "Reset Skip (Free)",
                            id="btn-reset-skip",
                            variant="warning",
                        )
                        yield Button(
                            "Hapus Pengguna", id="btn-hapus-pengguna", variant="error"
                        )

                    with Vertical(classes="form-box"):
                        yield Label("Tambah / Ubah Pengguna", classes="section-title")
                        with Horizontal(classes="form-row"):
                            yield Input(
                                placeholder="Username", id="input-username"
                            )
                            yield Select(
                                [("Free", "free"), ("Premium", "premium")],
                                value="free",
                                id="select-tipe-pengguna",
                            )
                        with Horizontal(classes="row-actions"):
                            yield Button(
                                "Tambah Pengguna",
                                id="btn-tambah-pengguna",
                                variant="success",
                            )
                            yield Button(
                                "Ubah Pengguna Terpilih",
                                id="btn-ubah-pengguna",
                                variant="primary",
                            )

                    yield Label("Daftar Unduhan Pengguna Aktif", classes="section-title")
                    yield DataTable(id="tabel-unduhan")

        yield Footer()

    def on_mount(self) -> None:
        self._setup_tables()
        self.action_refresh_semua()
        self.set_interval(0.5, self._cek_auto_next)

    def _setup_tables(self) -> None:
        konfigurasi_tabel = {
            "#tabel-audio": ("ID", "Jenis", "Judul", "Artis / Host", "Eps", "Durasi"),
            "#tabel-playlist": ("ID", "Nama Playlist", "Jumlah Audio", "Total Durasi"),
            "#tabel-playlist-item": ("ID", "Judul", "Jenis", "Durasi"),
            "#tabel-pengguna": ("ID", "Username", "Tipe", "Info"),
            "#tabel-unduhan": ("ID", "Judul", "Info"),
        }
        for selector, kolom in konfigurasi_tabel.items():
            tabel = self.query_one(selector, DataTable)
            tabel.cursor_type = "row"
            tabel.add_columns(*kolom)

    def action_keluar(self) -> None:
        self._is_playing = False
        self._service.hentikan_audio()
        self.exit()

    def action_stop_audio(self) -> None:
        self._aksi_stop()

    def action_refresh_semua(self) -> None:
        self._muat_pengguna()
        self._muat_audio()
        self._muat_playlist()
        self._muat_unduhan()
        self._update_status_pengguna()

    def _update_status_pengguna(self) -> None:
        label = self.query_one("#status-pengguna", Static)
        if self._active_user_id is None:
            label.update("Pengguna Aktif: (Belum dipilih)")
            return
        try:
            user = self._service.ambil_pengguna(self._active_user_id)
            if isinstance(user, PenggunaFree):
                info = f"Free | Sisa skip: {user.sisa_skip}"
            else:
                info = f"Premium | {user.kualitas}"
            label.update(f"Pengguna Aktif: {user.username} ({info})")
        except MusikStreamingError:
            self._active_user_id = None
            label.update("Pengguna Aktif: (Belum dipilih)")

    def _muat_audio(self, kata_kunci="") -> None:
        tabel = self.query_one("#tabel-audio", DataTable)
        tabel.clear()
        try:
            daftar = (
                self._service.cari_audio(kata_kunci)
                if kata_kunci
                else self._service.semua_audio()
            )
            for item in daftar:
                if isinstance(item, Lagu):
                    jenis = "Lagu"
                    pembuat = item.artis
                    eps = "-"
                else:
                    jenis = "Podcast"
                    pembuat = item.host
                    eps = str(item.nomor)
                tabel.add_row(
                    str(item.id),
                    jenis,
                    item.judul,
                    pembuat,
                    eps,
                    Audio.format_durasi(item.durasi),
                    key=str(item.id),
                )
        except MusikStreamingError as e:
            self.notify(str(e), severity="error")

    def _muat_pengguna(self) -> None:
        tabel = self.query_one("#tabel-pengguna", DataTable)
        tabel.clear()
        try:
            daftar = self._service.semua_pengguna()
            if daftar and self._active_user_id is None:
                self._active_user_id = daftar[0].id
            for user in daftar:
                if isinstance(user, PenggunaFree):
                    tipe = "Free"
                    info = f"Sisa skip: {user.sisa_skip}"
                else:
                    tipe = "Premium"
                    info = f"Kualitas: {user.kualitas}"
                tabel.add_row(str(user.id), user.username, tipe, info, key=str(user.id))
        except MusikStreamingError as e:
            self.notify(str(e), severity="error")

    def _muat_playlist(self) -> None:
        tabel = self.query_one("#tabel-playlist", DataTable)
        tabel.clear()
        tabel_item = self.query_one("#tabel-playlist-item", DataTable)
        tabel_item.clear()
        if self._active_user_id is None:
            return
        try:
            daftar = self._service.playlist_pengguna(self._active_user_id)
            for pl in daftar:
                total_detik = sum(lagu.durasi for lagu in pl.daftar_lagu)
                tabel.add_row(
                    str(pl.id),
                    pl.nama,
                    str(len(pl.daftar_lagu)),
                    Audio.format_durasi(total_detik),
                    key=str(pl.id),
                )
            if daftar and (
                self._selected_playlist_id is None
                or all(pl.id != self._selected_playlist_id for pl in daftar)
            ):
                self._selected_playlist_id = daftar[0].id
            if self._selected_playlist_id is not None:
                self._muat_item_playlist(self._selected_playlist_id)
        except MusikStreamingError as e:
            self.notify(str(e), severity="error")

    def _muat_item_playlist(self, playlist_id: int) -> None:
        tabel_item = self.query_one("#tabel-playlist-item", DataTable)
        tabel_item.clear()
        try:
            pl = self._service.ambil_playlist(playlist_id)
            for item in pl.daftar_lagu:
                jenis = "Lagu" if isinstance(item, Lagu) else "Podcast"
                tabel_item.add_row(
                    str(item.id),
                    item.judul,
                    jenis,
                    Audio.format_durasi(item.durasi),
                    key=str(item.id),
                )
        except MusikStreamingError:
            self._selected_playlist_id = None

    def _muat_unduhan(self) -> None:
        tabel = self.query_one("#tabel-unduhan", DataTable)
        tabel.clear()
        if self._active_user_id is None:
            return
        try:
            daftar = self._service.daftar_unduhan(self._active_user_id)
            for item in daftar:
                tabel.add_row(str(item.id), item.judul, str(item), key=str(item.id))
        except MusikStreamingError as e:
            self.notify(str(e), severity="error")

    # === EVENT HANDLERS TABEL & TOMBOL ===
    def _pilih_baris_tabel(self, table_id: str | None, row_key: str | None) -> None:
        if row_key is None:
            return
        row_id = int(row_key)
        if table_id == "tabel-audio":
            self._selected_audio_id = row_id
        elif table_id == "tabel-playlist":
            self._selected_playlist_id = row_id
            self._muat_item_playlist(row_id)
        elif table_id == "tabel-playlist-item":
            self._selected_playlist_audio_id = row_id
        elif table_id == "tabel-pengguna":
            self._selected_user_row_id = row_id

    def on_data_table_row_selected(self, event: DataTable.RowSelected) -> None:
        self._pilih_baris_tabel(event.data_table.id, event.row_key.value)

    def on_data_table_row_highlighted(self, event: DataTable.RowHighlighted) -> None:
        self._pilih_baris_tabel(event.data_table.id, event.row_key.value)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        handlers = {
            "btn-keluar": self.action_keluar,
            "btn-cari-audio": lambda: self._muat_audio(
                self.query_one("#input-cari-audio", Input).value
            ),
            "btn-reset-audio": self._aksi_reset_cari_audio,
            "btn-putar": self._aksi_putar,
            "btn-stop": self._aksi_stop,
            "btn-skip": self._aksi_skip,
            "btn-unduh": self._aksi_unduh,
            "btn-isi-ubah-audio": self._isi_form_ubah_audio,
            "btn-tambah-audio": self._aksi_tambah_audio,
            "btn-simpan-audio": self._aksi_simpan_audio,
            "btn-hapus-audio": self._aksi_hapus_audio,
            "btn-tambah-teks": self._aksi_tambah_teks,
            "btn-buat-playlist": self._aksi_buat_playlist,
            "btn-ubah-playlist": self._aksi_ubah_playlist,
            "btn-hapus-playlist": self._aksi_hapus_playlist,
            "btn-putar-playlist": self._aksi_putar_playlist,
            "btn-stop-playlist": self._aksi_stop,
            "btn-skip-playlist": self._aksi_skip,
            "btn-tambah-ke-playlist": self._aksi_tambah_ke_playlist,
            "btn-hapus-dari-playlist": self._aksi_hapus_dari_playlist,
            "btn-pilih-pengguna": self._aksi_pilih_pengguna,
            "btn-reset-skip": self._aksi_reset_skip,
            "btn-tambah-pengguna": self._aksi_tambah_pengguna,
            "btn-ubah-pengguna": self._aksi_ubah_pengguna,
            "btn-hapus-pengguna": self._aksi_hapus_pengguna,
        }
        handler = handlers.get(event.button.id)
        if handler is not None:
            handler()

    def _aksi_reset_cari_audio(self) -> None:
        self.query_one("#input-cari-audio", Input).value = ""
        self._muat_audio()

    # === AKSI AUDIO & PEMUTAR ===
    def _putar_dari_antrean(self, index: int, dari_auto_next: bool = False) -> str:
        audio_id = self._play_queue[index]
        audio = self._service.ambil_audio(audio_id)
        pesan = self._service.putar_audio(self._active_user_id, audio_id)

        self._is_playing = True
        self._play_queue_index = index
        self._play_started_at = time.monotonic()
        self._current_duration = audio.durasi
        self._current_has_file = bool(audio.file_path)

        if self._play_source == "Katalog":
            self._selected_audio_id = audio_id
            tabel = self.query_one("#tabel-audio", DataTable)
            keys = [row.key.value for row in tabel.ordered_rows]
            if str(audio_id) in keys:
                tabel.move_cursor(row=keys.index(str(audio_id)))
        else:
            tabel_item = self.query_one("#tabel-playlist-item", DataTable)
            if 0 <= index < len(tabel_item.ordered_rows):
                tabel_item.move_cursor(row=index)

        self.query_one("#status-putar", Static).update(
            Text(f"Status Putar ({self._play_source}): {pesan}")
        )
        if dari_auto_next:
            self.notify(escape(f"Lanjut memutar ({self._play_source}): {pesan}"))
        return pesan

    def _cek_auto_next(self) -> None:
        if not self._is_playing or not self._play_queue or self._active_user_id is None:
            return
        if self._current_has_file:
            selesai = not self._service.sedang_memutar_file()
        else:
            selesai = (time.monotonic() - self._play_started_at) >= self._current_duration
        if not selesai:
            return

        next_index = (self._play_queue_index + 1) % len(self._play_queue)
        try:
            self._putar_dari_antrean(next_index, dari_auto_next=True)
        except MusikStreamingError as e:
            self._is_playing = False
            self.notify(str(e), severity="error")

    def _aksi_putar(self) -> None:
        if self._active_user_id is None or self._selected_audio_id is None:
            self.notify("Pilih pengguna aktif dan audio terlebih dahulu.", severity="warning")
            return
        tabel = self.query_one("#tabel-audio", DataTable)
        keys = [int(row.key.value) for row in tabel.ordered_rows if row.key.value is not None]
        if not keys:
            self.notify("Katalog audio kosong.", severity="warning")
            return
        self._play_queue = keys
        self._play_source = "Katalog"
        index = keys.index(self._selected_audio_id) if self._selected_audio_id in keys else 0
        try:
            pesan = self._putar_dari_antrean(index)
            self.notify(escape(pesan))
        except MusikStreamingError as e:
            self._is_playing = False
            self.notify(str(e), severity="error")

    def _aksi_putar_playlist(self) -> None:
        if self._active_user_id is None or self._selected_playlist_id is None:
            self.notify("Pilih pengguna aktif dan playlist terlebih dahulu.", severity="warning")
            return
        try:
            pl = self._service.ambil_playlist(self._selected_playlist_id)
            if not pl.daftar_lagu:
                self.notify(f"Playlist '{pl.nama}' masih kosong.", severity="warning")
                return
            self._play_queue = [audio.id for audio in pl.daftar_lagu]
            self._play_source = f"Playlist '{pl.nama}'"
            pesan = self._putar_dari_antrean(0)
            self.notify(escape(f"Memutar {self._play_source}: {pesan}"))
        except MusikStreamingError as e:
            self._is_playing = False
            self.notify(str(e), severity="error")

    def _aksi_stop(self) -> None:
        self._is_playing = False
        self._service.hentikan_audio()
        self.query_one("#status-putar", Static).update("Status Putar: Pemutaran dihentikan")
        self.notify("Pemutaran audio dihentikan.")

    def _aksi_skip(self) -> None:
        if self._active_user_id is None:
            self.notify("Pilih pengguna aktif terlebih dahulu.", severity="warning")
            return
        try:
            pesan_skip = self._service.skip_audio(self._active_user_id)
            self._is_playing = False
            self._update_status_pengguna()
            self._muat_pengguna()

            if not self._play_queue:
                tabel = self.query_one("#tabel-audio", DataTable)
                self._play_queue = [
                    int(row.key.value)
                    for row in tabel.ordered_rows
                    if row.key.value is not None
                ]
                self._play_source = "Katalog"
                if self._selected_audio_id in self._play_queue:
                    self._play_queue_index = self._play_queue.index(self._selected_audio_id)
                else:
                    self._play_queue_index = -1

            if not self._play_queue:
                self.query_one("#status-putar", Static).update(
                    f"Status Putar: {pesan_skip}"
                )
                self.notify(pesan_skip)
                return

            next_index = (self._play_queue_index + 1) % len(self._play_queue)
            pesan_putar = self._putar_dari_antrean(next_index)
            self.notify(escape(f"{pesan_skip} | {pesan_putar}"))
        except MusikStreamingError as e:
            self.notify(str(e), severity="error")

    def _aksi_unduh(self) -> None:
        if self._active_user_id is None or self._selected_audio_id is None:
            self.notify("Pilih pengguna aktif dan audio terlebih dahulu.", severity="warning")
            return
        try:
            pesan = self._service.unduh_audio(self._active_user_id, self._selected_audio_id)
            self._muat_unduhan()
            self.notify(pesan)
        except MusikStreamingError as e:
            self.notify(str(e), severity="error")

    def _baca_form_audio(self):
        return {
            "jenis": self.query_one("#select-jenis-audio", Select).value,
            "judul": self.query_one("#input-judul-audio", Input).value,
            "durasi_str": self.query_one("#input-durasi-audio", Input).value,
            "artis": self.query_one("#input-artis-audio", Input).value,
            "nomor_str": self.query_one("#input-nomor-podcast", Input).value,
            "file_path": self.query_one("#input-file-audio", Input).value,
        }

    def _reset_form_audio(self) -> None:
        for selector in (
            "#input-judul-audio",
            "#input-durasi-audio",
            "#input-artis-audio",
            "#input-nomor-podcast",
            "#input-file-audio",
        ):
            self.query_one(selector, Input).value = ""

    def _isi_form_ubah_audio(self) -> None:
        if self._selected_audio_id is None:
            self.notify("Pilih baris audio pada tabel terlebih dahulu.", severity="warning")
            return
        try:
            audio = self._service.ambil_audio(self._selected_audio_id)
            self.query_one("#input-judul-audio", Input).value = audio.judul
            self.query_one("#input-durasi-audio", Input).value = str(audio.durasi)
            self.query_one("#input-file-audio", Input).value = audio.file_path or ""
            if isinstance(audio, Lagu):
                self.query_one("#select-jenis-audio", Select).value = "lagu"
                self.query_one("#input-artis-audio", Input).value = audio.artis
                self.query_one("#input-nomor-podcast", Input).value = ""
            else:
                self.query_one("#select-jenis-audio", Select).value = "podcast"
                self.query_one("#input-artis-audio", Input).value = audio.host
                self.query_one("#input-nomor-podcast", Input).value = str(audio.nomor)
            self.notify(f"Form diisi dengan data audio ID {audio.id}.")
        except MusikStreamingError as e:
            self.notify(str(e), severity="error")

    def _aksi_tambah_audio(self) -> None:
        data = self._baca_form_audio()
        try:
            durasi = int(data["durasi_str"])
            if data["jenis"] == "lagu":
                self._service.tambah_lagu(
                    data["judul"], durasi, data["artis"], file_path=data["file_path"]
                )
            else:
                nomor = int(data["nomor_str"]) if data["nomor_str"].strip() else 1
                self._service.tambah_podcast(
                    data["judul"],
                    durasi,
                    data["artis"],
                    nomor,
                    file_path=data["file_path"],
                )
            self._reset_form_audio()
            self._muat_audio()
            self.notify("Audio berhasil ditambahkan.")
        except ValueError:
            self.notify("Durasi dan nomor episode harus berupa angka.", severity="error")
        except MusikStreamingError as e:
            self.notify(str(e), severity="error")

    def _aksi_simpan_audio(self) -> None:
        if self._selected_audio_id is None:
            self.notify("Pilih audio yang ingin diubah terlebih dahulu.", severity="warning")
            return
        data = self._baca_form_audio()
        try:
            durasi = int(data["durasi_str"])
            nomor = int(data["nomor_str"]) if data["nomor_str"].strip() else None
            self._service.ubah_audio(
                self._selected_audio_id,
                data["judul"],
                durasi,
                data["artis"],
                nomor,
                file_path=data["file_path"],
            )
            self._reset_form_audio()
            self._muat_audio()
            self._muat_playlist()
            self.notify("Perubahan audio berhasil disimpan.")
        except ValueError:
            self.notify("Durasi dan nomor episode harus berupa angka.", severity="error")
        except MusikStreamingError as e:
            self.notify(str(e), severity="error")

    def _aksi_hapus_audio(self) -> None:
        if self._selected_audio_id is None:
            self.notify("Pilih audio yang ingin dihapus terlebih dahulu.", severity="warning")
            return
        try:
            self._service.hapus_audio(self._selected_audio_id)
            self._selected_audio_id = None
            self._muat_audio()
            self._muat_playlist()
            self._muat_unduhan()
            self.notify("Audio berhasil dihapus.")
        except MusikStreamingError as e:
            self.notify(str(e), severity="error")

    def _aksi_tambah_teks(self) -> None:
        teks = self.query_one("#input-teks-lagu", Input).value
        try:
            lagu = self._service.tambah_lagu_dari_teks(teks)
            self.query_one("#input-teks-lagu", Input).value = ""
            self._muat_audio()
            self.notify(f"Lagu '{lagu.judul}' berhasil ditambahkan.")
        except MusikStreamingError as e:
            pesan = f"{e} (Penyebab: {e.__cause__})" if e.__cause__ else str(e)
            self.notify(pesan, severity="error")

    # === AKSI PLAYLIST ===
    def _aksi_buat_playlist(self) -> None:
        if self._active_user_id is None:
            self.notify("Pilih pengguna aktif terlebih dahulu.", severity="warning")
            return
        nama = self.query_one("#input-nama-playlist", Input).value
        try:
            pl = self._service.buat_playlist(self._active_user_id, nama)
            self._selected_playlist_id = pl.id
            self.query_one("#input-nama-playlist", Input).value = ""
            self._muat_playlist()
            self.notify(f"Playlist '{pl.nama}' berhasil dibuat.")
        except MusikStreamingError as e:
            self.notify(str(e), severity="error")

    def _aksi_ubah_playlist(self) -> None:
        if self._selected_playlist_id is None:
            self.notify("Pilih playlist terlebih dahulu.", severity="warning")
            return
        nama_baru = self.query_one("#input-nama-playlist", Input).value
        try:
            pl = self._service.ubah_nama_playlist(self._selected_playlist_id, nama_baru)
            self.query_one("#input-nama-playlist", Input).value = ""
            self._muat_playlist()
            self.notify(f"Nama playlist diubah menjadi '{pl.nama}'.")
        except MusikStreamingError as e:
            self.notify(str(e), severity="error")

    def _aksi_hapus_playlist(self) -> None:
        if self._selected_playlist_id is None:
            self.notify("Pilih playlist terlebih dahulu.", severity="warning")
            return
        try:
            self._service.hapus_playlist(self._selected_playlist_id)
            self._selected_playlist_id = None
            self._muat_playlist()
            self.notify("Playlist berhasil dihapus.")
        except MusikStreamingError as e:
            self.notify(str(e), severity="error")

    def _aksi_tambah_ke_playlist(self) -> None:
        if self._selected_playlist_id is None or self._selected_audio_id is None:
            self.notify(
                "Pilih playlist dan pilih audio pada tab Katalog terlebih dahulu.",
                severity="warning",
            )
            return
        try:
            self._service.tambah_ke_playlist(
                self._selected_playlist_id, self._selected_audio_id
            )
            self._muat_playlist()
            self.notify("Audio berhasil ditambahkan ke playlist.")
        except MusikStreamingError as e:
            self.notify(str(e), severity="error")

    def _aksi_hapus_dari_playlist(self) -> None:
        if self._selected_playlist_id is None or self._selected_playlist_audio_id is None:
            self.notify("Pilih item pada tabel isi playlist terlebih dahulu.", severity="warning")
            return
        try:
            self._service.hapus_dari_playlist(
                self._selected_playlist_id, self._selected_playlist_audio_id
            )
            self._selected_playlist_audio_id = None
            self._muat_playlist()
            self.notify("Audio dihapus dari playlist.")
        except MusikStreamingError as e:
            self.notify(str(e), severity="error")

    # === AKSI PENGGUNA ===
    def _aksi_pilih_pengguna(self) -> None:
        if self._selected_user_row_id is None:
            self.notify("Pilih pengguna pada tabel terlebih dahulu.", severity="warning")
            return
        self._active_user_id = self._selected_user_row_id
        self._selected_playlist_id = None
        self._update_status_pengguna()
        self._muat_playlist()
        self._muat_unduhan()
        self.notify("Pengguna aktif berhasil diganti.")

    def _aksi_reset_skip(self) -> None:
        if self._selected_user_row_id is None:
            self.notify("Pilih pengguna pada tabel terlebih dahulu.", severity="warning")
            return
        try:
            user = self._service.ambil_pengguna(self._selected_user_row_id)
            if not isinstance(user, PenggunaFree):
                self.notify("Reset skip hanya berlaku untuk Pengguna Free.", severity="warning")
                return
            self._service.ubah_pengguna(
                user.id, user.username, "free", reset_skip=True
            )
            self._muat_pengguna()
            self._update_status_pengguna()
            self.notify(f"Sisa skip '{user.username}' direset ke {PenggunaFree.BATAS_SKIP}.")
        except MusikStreamingError as e:
            self.notify(str(e), severity="error")

    def _aksi_tambah_pengguna(self) -> None:
        username = self.query_one("#input-username", Input).value
        tipe = self.query_one("#select-tipe-pengguna", Select).value
        try:
            user = self._service.tambah_pengguna(username, tipe)
            self.query_one("#input-username", Input).value = ""
            self._muat_pengguna()
            self.notify(f"Pengguna '{user.username}' berhasil ditambahkan.")
        except MusikStreamingError as e:
            self.notify(str(e), severity="error")

    def _aksi_ubah_pengguna(self) -> None:
        if self._selected_user_row_id is None:
            self.notify("Pilih pengguna pada tabel terlebih dahulu.", severity="warning")
            return
        username = self.query_one("#input-username", Input).value
        tipe = self.query_one("#select-tipe-pengguna", Select).value
        try:
            user = self._service.ubah_pengguna(
                self._selected_user_row_id, username, tipe
            )
            self.query_one("#input-username", Input).value = ""
            self._muat_pengguna()
            self._update_status_pengguna()
            self.notify(f"Data pengguna '{user.username}' berhasil diubah.")
        except MusikStreamingError as e:
            self.notify(str(e), severity="error")

    def _aksi_hapus_pengguna(self) -> None:
        if self._selected_user_row_id is None:
            self.notify("Pilih pengguna pada tabel terlebih dahulu.", severity="warning")
            return
        try:
            deleted_id = self._selected_user_row_id
            self._service.hapus_pengguna(deleted_id)
            self._selected_user_row_id = None
            if self._active_user_id == deleted_id:
                self._active_user_id = None
            self.action_refresh_semua()
            self.notify("Pengguna berhasil dihapus.")
        except MusikStreamingError as e:
            self.notify(str(e), severity="error")
