import json
from pathlib import Path
from datetime import datetime

from PySide6.QtWidgets import (
    QMainWindow, QWidget,
    QHBoxLayout, QVBoxLayout,
    QListWidget, QPushButton,
    QInputDialog, QStackedLayout, QLabel,
    QFileDialog, QMessageBox
)
from PySide6.QtCore import Qt

from ui.playlist_view import PlaylistView
from ui.drop_area import DropArea


CONFIG_PATH = Path("config.json")

from ui.playlist_view import PlaylistTrack

AUDIO_EXTS = {".mp3", ".wav", ".flac", ".aiff", ".aac"}

def load_all_view(self):
    if not self.dj_folder or not self.dj_folder.exists():
        self.playlist_view.clear()
        return

    tracks = []
    total_size = 0

    for p in sorted(self.dj_folder.iterdir()):
        if p.is_file() and p.suffix.lower() in AUDIO_EXTS:
            size = p.stat().st_size
            total_size += size

            tracks.append(
                PlaylistTrack(
                    path=p,
                    title=p.stem,
                )
            )

    self.playlist_view.load_tracks(tracks)

    # Update info bar (next step)
    self.playlist_view.set_library_stats(
        count=len(tracks),
        size_bytes=total_size
    )

from PySide6.QtWidgets import QListWidget
from PySide6.QtCore import Signal

from PySide6.QtGui import QIcon

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("MUSIC HOARDER")
        self.setWindowIcon(QIcon("assets/icon.png"))

class PlaylistListWidget(QListWidget):
    emptyClicked = Signal()

    def mousePressEvent(self, event):
        # If there are no items at all, allow deselect
        if self.count() == 0:
            self.clearSelection()
            self.emptyClicked.emit()
            return

        last_item = self.item(self.count() - 1)
        last_rect = self.visualItemRect(last_item)

        # Click is UNDER the last item
        if event.pos().y() > last_rect.bottom():
            self.clearSelection()
            self.emptyClicked.emit()
            return

        super().mousePressEvent(event)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("MUSIC HOARDER")
        self.resize(1000, 600)

        # ---------- paths ----------
        self.playlists_dir = Path("playlists")
        self.playlists_dir.mkdir(exist_ok=True)

        self.current_playlist = None

        config = self.load_config()
        folder = config.get("dj_folder")
        self.dj_folder = Path(folder) if folder else None

        # ---------- central ----------
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)

        # ==========================
        # LEFT PANEL
        # ==========================
        left_panel = QWidget()
        left_panel.setStyleSheet("background-color: #181818;")
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(12, 12, 12, 12)
        left_layout.setSpacing(8)

        self.playlist_list = PlaylistListWidget()
        self.playlist_list.itemClicked.connect(self.on_playlist_clicked)
        self.playlist_list.emptyClicked.connect(self.clear_selection)
        self.playlist_list.setStyleSheet("""
            QListWidget {
                background-color: #181818;
                border: none;
                color: #eaeaea;
            }
            QListWidget::item {
                padding: 8px;
                border-radius: 6px;
            }
            QListWidget::item:hover {
                background-color: #2a2a2a;
            }
            QListWidget::item:selected {
                background-color: #333333;
            }
        """)

        self.create_btn = QPushButton("+ Create Playlist")
        self.create_btn.clicked.connect(self.create_playlist)

        self.delete_btn = QPushButton("🗑 Delete Playlist")
        self.delete_btn.clicked.connect(self.delete_playlist)
        self.delete_btn.setEnabled(False)

        self.select_folder_btn = QPushButton("📁 Set DJ Library Folder")
        self.select_folder_btn.clicked.connect(self.select_dj_folder)

        self.dj_path_label = QLabel()
        self.dj_path_label.setStyleSheet("color: #888; font-size: 10px;")
        self.dj_path_label.setWordWrap(True)
        self.update_dj_path_label()

        left_layout.addWidget(self.playlist_list, 1)
        left_layout.addWidget(self.delete_btn)
        left_layout.addWidget(self.create_btn)
        left_layout.addWidget(self.select_folder_btn)
        left_layout.addWidget(self.dj_path_label)

        # ==========================
        # RIGHT PANEL
        # ==========================
        right_container = QWidget()
        self.stack = QStackedLayout(right_container)

        self.drop_area = DropArea(self)
        self.playlist_view = PlaylistView(self)

        self.stack.addWidget(self.drop_area)
        self.stack.addWidget(self.playlist_view)
        self.stack.setCurrentIndex(0)

        # ---------- assemble ----------
        main_layout.addWidget(left_panel, 2)
        main_layout.addWidget(right_container, 5)

        self.load_playlists()
        self.clear_selection()

    # ===============================
    # Playlist logic
    # ===============================

    def load_playlists(self):
        self.playlist_list.clear()

        # Virtual ALL crate
        self.playlist_list.addItem("ALL")

        for p in sorted(self.playlists_dir.glob("*.m3u8")):
            self.playlist_list.addItem(p.stem)


    def create_playlist(self):
        name, ok = QInputDialog.getText(self, "Create Playlist", "Playlist name:")
        if not ok or not name.strip():
            return

        self.create_playlist_named(name.strip())

    def create_playlist_named(self, name: str):
        path = self.playlists_dir / f"{name}.m3u8"
        if path.exists():
            return

        path.write_text("#EXTM3U\n", encoding="utf-8")
        self.load_playlists()
        self.select_playlist(name)

    def create_auto_playlist(self):
        name = datetime.now().strftime("%d-%m-%y")
        self.create_playlist_named(name)
        return name

    def on_playlist_clicked(self, item):
        self.select_playlist(item.text())

    def select_playlist(self, name: str):
        self.current_playlist = name
        self.delete_btn.setEnabled(True)

        for i in range(self.playlist_list.count()):
            if self.playlist_list.item(i).text() == name:
                self.playlist_list.setCurrentRow(i)
                break

        playlist_path = self.playlists_dir / f"{name}.m3u8"
        self.playlist_view.load_playlist(playlist_path)
        self.stack.setCurrentIndex(1)

    def clear_selection(self):
        self.playlist_list.clearSelection()
        self.current_playlist = None
        self.delete_btn.setEnabled(False)
        self.stack.setCurrentIndex(0)

    def delete_playlist(self):
        item = self.playlist_list.currentItem()
        if not item:
            return

        name = item.text()
        playlist_path = self.playlists_dir / f"{name}.m3u8"

        reply = QMessageBox.question(
            self,
            "Delete Playlist",
            f'Delete playlist "{name}"?\n\nThis will NOT delete audio files.',
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            playlist_path.unlink(missing_ok=True)
            self.load_playlists()
            self.clear_selection()

    # ===============================
    # DJ Folder & Config
    # ===============================

    def select_dj_folder(self):
        folder = QFileDialog.getExistingDirectory(
            self, "Select DJ Library Folder"
        )

        if not folder:
            return

        self.dj_folder = Path(folder)

        config = self.load_config()
        config["dj_folder"] = str(self.dj_folder)
        self.save_config(config)

        self.update_dj_path_label()

    def update_dj_path_label(self):
        if self.dj_folder:
            self.dj_path_label.setText(f"Library: {self.dj_folder}")
        else:
            self.dj_path_label.setText("Library: not set")

    def load_config(self) -> dict:
        if CONFIG_PATH.exists():
            with CONFIG_PATH.open("r", encoding="utf-8") as f:
                return json.load(f)
        return {}

    def save_config(self, data: dict):
        with CONFIG_PATH.open("w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)