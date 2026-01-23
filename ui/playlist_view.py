from dataclasses import dataclass
from pathlib import Path
from typing import List

from PySide6.QtCore import Qt, QAbstractTableModel, QModelIndex, Signal
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QTableView,
    QLabel,
    QAbstractItemView,
)


# =========================
# Data structure
# =========================

@dataclass
class PlaylistTrack:
    path: Path
    title: str
    artist: str = ""
    album: str = ""
    duration: float = 0.0


# =========================
# Table Model
# =========================

class PlaylistTableModel(QAbstractTableModel):
    HEADERS = ["#", "Title", "Artist", "Album", "Duration"]

    def __init__(self, tracks: List[PlaylistTrack] | None = None):
        super().__init__()
        self.tracks = tracks or []

    def rowCount(self, parent=QModelIndex()):
        return len(self.tracks)

    def columnCount(self, parent=QModelIndex()):
        return len(self.HEADERS)

    def headerData(self, section, orientation, role):
        if role != Qt.DisplayRole:
            return None
        return self.HEADERS[section] if orientation == Qt.Horizontal else section + 1

    def data(self, index, role):
        if not index.isValid():
            return None

        t = self.tracks[index.row()]
        c = index.column()

        if role in (Qt.DisplayRole, Qt.EditRole):
            return [
                index.row() + 1,
                t.title,
                t.artist,
                t.album,
                self._fmt(t.duration),
            ][c]

        return None

    def flags(self, index):
        if not index.isValid():
            return Qt.NoItemFlags
        flags = Qt.ItemIsSelectable | Qt.ItemIsEnabled
        if index.column() == 1:
            flags |= Qt.ItemIsEditable
        return flags

    def setData(self, index, value, role):
        if role == Qt.EditRole and index.column() == 1:
            self.tracks[index.row()].title = str(value)
            self.dataChanged.emit(index, index)
            return True
        return False

    def set_tracks(self, tracks: List[PlaylistTrack]):
        self.beginResetModel()
        self.tracks = tracks
        self.endResetModel()

    @staticmethod
    def _fmt(seconds: float):
        if not seconds:
            return "--:--"
        m, s = divmod(int(seconds), 60)
        return f"{m}:{s:02d}"


# =========================
# Playlist View
# =========================

class PlaylistView(QWidget):
    track_preview_requested = Signal(Path)

    def __init__(self, parent=None):
        super().__init__(parent)

        self.info_label = QLabel()
        self.info_label.setStyleSheet(
            "color:#aaa; font-size:12px; padding:4px 8px;"
        )
        self.info_label.setVisible(False)

        self.model = PlaylistTableModel()

        self.table = QTableView()
        self.table.setModel(self.model)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.setSortingEnabled(False)
        self.table.verticalHeader().hide()
        self.table.horizontalHeader().setStretchLastSection(True)

        self.empty_label = QLabel("Drop tracks here")
        self.empty_label.setAlignment(Qt.AlignCenter)
        self.empty_label.setStyleSheet("color:#888; font-size:14px;")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.info_label)
        layout.addWidget(self.table)
        layout.addWidget(self.empty_label)

        self._update_empty_state()

    # ---------- API expected by MainWindow ----------

    def load_playlist(self, playlist_path: Path):
        tracks = []
        if not playlist_path.exists():
            self.clear()
            return

        with playlist_path.open("r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#"):
                    p = Path(line)
                    tracks.append(PlaylistTrack(path=p, title=p.stem))

        self.load_tracks(tracks)

    def load_tracks(self, tracks: List[PlaylistTrack]):
        self.model.set_tracks(tracks)
        self._update_empty_state()

    def set_library_stats(self, count: int, size_bytes: int):
        mb = size_bytes / (1024 * 1024)
        self.info_label.setText(f"{count} tracks • {mb:.1f} MB")
        self.info_label.setVisible(True)

    def clear(self):
        self.model.set_tracks([])
        self.info_label.clear()
        self.info_label.setVisible(False)
        self._update_empty_state()

    # ---------- internal ----------

    def _update_empty_state(self):
        empty = self.model.rowCount() == 0
        self.table.setVisible(not empty)
        self.empty_label.setVisible(empty)
