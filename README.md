# Aplikasi Musik Streaming TUI

## Identitas Kelompok
- **Nama Kelompok**: Kelompok Warung
- **Anggota**:
  1. Antonius Aston Delfan (2501020078)
  2. I Wayan Farrel Ichiro (2501020067)
  3. Muhamad Iqbal Ar'rayyan (2501020082)
- **Studi Kasus**: Aplikasi Musik Streaming berbasis TUI (*Text-based User Interface*)

---

## (a) Deskripsi Aplikasi dan Studi Kasus
Aplikasi Musik Streaming TUI adalah aplikasi terminal interaktif berorientasi objek yang dibangun dengan Python, **Textual**, dan **SQLite**. Aplikasi ini memungkinkan pengguna mengelola katalog konten audio (`Lagu` dan `EpisodePodcast`), mengelola akun pengguna (`PenggunaFree` dan `PenggunaPremium`), memutar audio, mengelola `Playlist`, serta mengunduh audio secara offline untuk pengguna Premium.

Seluruh arsitektur dipisahkan secara berlapis (*layered architecture*):
- `src/models/` — Layer domain OOP (Encapsulation, Inheritance, Polymorphism, Abstraction).
- `src/repositories/` — Layer akses data SQLite dengan *parameterized query* (`?`) dan abstraksi `BaseRepository`.
- `src/services/` — Layer logika bisnis yang menghubungkan TUI dengan domain model dan repository.
- `src/ui/` — Layer antarmuka TUI menggunakan **Textual**.
- `src/exceptions.py` — Hierarki *custom exception* (`MusikStreamingError` dan turunannya).

---

## (b) Daftar Class, Tanggung Jawab, dan Hubungan Antar-Class

### 1. Layer Model (`src/models/`)
| Class | Tanggung Jawab | Hubungan |
|---|---|---|
| `Audio` (`ABC`) | Class induk abstrak konten audio (`judul`, `durasi`, `@abstractmethod putar()`) | Induk dari `Lagu` dan `EpisodePodcast` |
| `Lagu` | Representasi lagu (`artis`, `dari_teks()`, override `putar()`, `__str__()`, `__eq__()`) | Mewarisi `Audio` |
| `EpisodePodcast` | Representasi episode podcast (`host`, `nomor`, override `putar()`, `__str__()`) | Mewarisi `Audio` |
| `Pengguna` (`ABC`) | Class induk abstrak pengguna (`username`, `buat_playlist()`, `@abstractmethod putar()`, `skip()`) | Induk dari `PenggunaFree` dan `PenggunaPremium`; memiliki `Playlist` |
| `PenggunaFree` | Pengguna gratis dengan iklan dan batas 6 kali skip | Mewarisi `Pengguna` |
| `DownloadMixin` | Mixin untuk fitur mengunduh audio (`unduh()`, `unduhan`) | Diwarisi oleh `PenggunaPremium` (*multiple inheritance*) |
| `PenggunaPremium` | Pengguna berbayar (320 kbps, tanpa iklan, bebas skip, dapat mengunduh) | Mewarisi `DownloadMixin` dan `Pengguna` |
| `Playlist` | Mengelola daftar `Audio` milik pengguna (`tambah_lagu()`, `hapus_lagu()`) | Dimiliki oleh `Pengguna`, berisi objek `Audio` |

### 2. Layer Repository (`src/repositories/`)
| Class | Tanggung Jawab | Hubungan |
|---|---|---|
| `DatabaseManager` | Mengelola koneksi SQLite, skema tabel, dan *seed data* awal | Digunakan oleh seluruh repository |
| `BaseRepository` (`ABC`) | Kontrak abstrak CRUD (`create`, `get_by_id`, `get_all`, `update`, `delete`) | Induk dari seluruh repository |
| `AudioRepository` | CRUD tabel `audio` dengan *parameterized query* | Mewarisi `BaseRepository` |
| `PenggunaRepository` | CRUD tabel `pengguna` dan relasi `unduhan` | Mewarisi `BaseRepository` |
| `PlaylistRepository` | CRUD tabel `playlist` dan relasi `playlist_item` | Mewarisi `BaseRepository` |

### 3. Layer Service, UI, & Exception
| Class | Tanggung Jawab |
|---|---|
| `MusikService` | Orkestrasi aturan bisnis, validasi, dan transaksi antar-repository |
| `MusikStreamingApp` | Aplikasi TUI berbasis Textual (`TabbedContent`, `DataTable`, form CRUD, tombol `Keluar`) |
| `MusikStreamingError` & turunannya | Menangani kesalahan bisnis dan basis data tanpa menghentikan aplikasi |

![Class Diagram](docs/class_diagram.png)

---

## (c) Struktur Basis Data (SQLite)

Basis data disimpan secara lokal di `data/musik_streaming.db` dengan `PRAGMA foreign_keys = ON`.

1. **`pengguna`**
   - `id` (`INTEGER PRIMARY KEY AUTOINCREMENT`)
   - `username` (`TEXT NOT NULL UNIQUE`)
   - `tipe` (`TEXT NOT NULL CHECK (tipe IN ('free', 'premium'))`)
   - `sisa_skip` (`INTEGER NOT NULL DEFAULT 6`)
   - `kualitas` (`TEXT NOT NULL DEFAULT '320 kbps'`)
2. **`audio`**
   - `id` (`INTEGER PRIMARY KEY AUTOINCREMENT`)
   - `judul` (`TEXT NOT NULL`)
   - `durasi` (`INTEGER NOT NULL CHECK (durasi > 0)`)
   - `jenis` (`TEXT NOT NULL CHECK (jenis IN ('lagu', 'podcast'))`)
   - `artis_atau_host` (`TEXT NOT NULL`)
   - `nomor_episode` (`INTEGER`)
3. **`playlist`**
   - `id` (`INTEGER PRIMARY KEY AUTOINCREMENT`)
   - `nama` (`TEXT NOT NULL`)
   - `pengguna_id` (`INTEGER NOT NULL`, FK -> `pengguna.id ON DELETE CASCADE`)
4. **`playlist_item`**
   - `playlist_id` (`INTEGER NOT NULL`, FK -> `playlist.id ON DELETE CASCADE`)
   - `audio_id` (`INTEGER NOT NULL`, FK -> `audio.id ON DELETE CASCADE`)
   - `PRIMARY KEY (playlist_id, audio_id)`
5. **`unduhan`**
   - `pengguna_id` (`INTEGER NOT NULL`, FK -> `pengguna.id ON DELETE CASCADE`)
   - `audio_id` (`INTEGER NOT NULL`, FK -> `audio.id ON DELETE CASCADE`)
   - `PRIMARY KEY (pengguna_id, audio_id)`

---

## (d) Daftar Fitur dan Tangkapan Layar

- **Katalog & Pemutar Audio**: Melihat daftar lagu & podcast, pencarian judul/artis, tambah lagu/podcast (termasuk input cepat `judul-artis-menit:detik`), ubah data audio, hapus audio, putar audio (polimorfik sesuai tipe pengguna), skip lagu (dengan pengurangan batas skip untuk Free), serta unduh audio (khusus Premium).
- **Manajemen Playlist**: Membuat playlist baru, mengubah nama playlist, menghapus playlist, menambah audio dari katalog ke playlist, dan menghapus audio dari playlist.
- **Manajemen Pengguna & Unduhan**: Melihat daftar pengguna, mengganti pengguna aktif, menambah/mengubah/menghapus pengguna, reset batas skip pengguna Free, dan melihat daftar unduhan pengguna aktif.
- **Navigasi & Keluar**: Tampilan bertab menggunakan Textual dengan shortcut keyboard (`q` untuk Keluar, `r` untuk Refresh) serta tombol **Keluar**.

> **Catatan Tangkapan Layar**: Setelah menjalankan aplikasi di terminal lokal, tambahkan tangkapan layar ke folder `docs/` dan tautkan di bawah ini:
> - `![Tampilan Katalog & Pemutar](docs/screenshot_katalog.png)`
> - `![Tampilan Playlist](docs/screenshot_playlist.png)`
> - `![Tampilan Pengguna & Unduhan](docs/screenshot_pengguna.png)`

---

## (e) Pembagian Tugas Anggota

| Anggota | NIM | Bagian yang Dikerjakan |
|---|---|---|
| Antonius Aston Delfan | 2501020078 | `models/pengguna.py`, `PenggunaRepository`, `MusikService`, TUI Textual (`src/ui/app.py`), dan `src/main.py` |
| I Wayan Farrel Ichiro | 2501020067 | `models/playlist.py`, `DatabaseManager`, `BaseRepository`, `PlaylistRepository`, dan dokumentasi `README.md` |
| Muhamad Iqbal Ar'rayyan | 2501020082 | `exceptions.py`, layer `models/` (`Audio`, `Lagu`, `EpisodePodcast`), `AudioRepository`, `AudioPlayer`, dan class diagram |

---

## (f) Cara Instalasi dan Menjalankan Aplikasi

1. **Clone repository dan masuk ke direktori proyek**:
   ```bash
   git clone <url-repository-kelompok>
   cd <nama-folder-proyek>
   ```
2. **Buat virtual environment (opsional, disarankan)**:
   ```bash
   python -m venv .venv
   # Windows PowerShell:
   .venv\Scripts\Activate.ps1
   # Linux/macOS:
   source .venv/bin/activate
   ```
3. **Install dependensi**:
   ```bash
   pip install -r requirements.txt
   ```
4. **Jalankan aplikasi**:
   ```bash
   python src/main.py
   ```
   Saat pertama kali dijalankan, aplikasi akan otomatis membuat database SQLite di `data/musik_streaming.db` beserta data contoh awal.
