from PySide6.QtWidgets import QListWidget, QListWidgetItem
from PySide6.QtCore import Qt
from pathlib import Path
from mutagen import File


def read_metadata(path: Path) -> str:
    """
    Returns a clean display name: Artist – Title
    Falls back safely if metadata is missing.
    """
    try:
        audio = File(path, easy=True)
        if not audio:
            return path.stem

        artist = audio.get("artist", ["Unknown Artist"])[0]
        title = audio.get("title", [path.stem])[0]

        return f"{artist} – {title}"
    except Exception:
        return path.stem


class PlaylistView(QListWidget):
    def __init__(self):
        super().__init__()

        # ✅ THIS is where the styling goes
        self.setStyleSheet("""
            QListWidget {
                background-color: #2b2b2b;
                border: 1px solid #3a3a3a;
                border-radius: 6px;
                padding: 6px;
            }
            QListWidget::item:selected {
                background-color: #3d3d3d;
            }
        """)

        self.setSelectionMode(QListWidget.SingleSelection)

    def load_playlist(self, playlist_path: Path):
        self.clear()

        if not playlist_path.exists():
            return

        with playlist_path.open("r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue

                path = Path(line)
                display = read_metadata(path)

                item = QListWidgetItem(display)
                item.setData(Qt.UserRole, str(path))  # keep real path hidden
                self.addItem(item)