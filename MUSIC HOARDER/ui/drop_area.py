from PySide6.QtWidgets import QLabel, QSizePolicy, QMessageBox
from PySide6.QtCore import Qt
from pathlib import Path

AUDIO_EXTS = {".mp3", ".wav", ".flac", ".aiff", ".aac"}


class DropArea(QLabel):
    def __init__(self, parent):
        super().__init__("Drop tracks here")
        self.parent = parent

        self.setAlignment(Qt.AlignCenter)
        self.setAcceptDrops(True)
        self.setStyleSheet(
            "border: 2px dashed #666; font-size: 18px;"
        )
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

    def mousePressEvent(self, event):
        self.parent.clear_selection()
        super().mousePressEvent(event)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event):
        files = [
            Path(url.toLocalFile())
            for url in event.mimeData().urls()
            if Path(url.toLocalFile()).suffix.lower() in AUDIO_EXTS
        ]

        if not files:
            return

        # DJ folder must exist
        if not self.parent.dj_folder:
            QMessageBox.warning(
                self,
                "No DJ Library Folder",
                "Please set a DJ Library folder first."
            )
            return

        # 🔥 AUTO-CREATE PLAYLIST IF NONE SELECTED
        item = self.parent.playlist_list.currentItem()
        if not item:
            from datetime import datetime
            name = datetime.now().strftime("%Y-%m-%d %H-%M Drop")
            self.parent.create_playlist_named(name)
            item = self.parent.playlist_list.currentItem()

        playlist_name = item.text()
        playlist_path = self.parent.playlists_dir / f"{playlist_name}.m3u8"

        existing = set()
        if playlist_path.exists():
            with playlist_path.open("r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#"):
                        existing.add(line)

        with playlist_path.open("a", encoding="utf-8") as f:
            for src in files:
                dst = self._safe_move(src, self.parent.dj_folder)
                if dst:
                    s = str(dst)
                    if s not in existing:
                        f.write(s + "\n")
                        existing.add(s)

        self.parent.select_playlist(playlist_name)

    def _safe_move(self, src: Path, dest_dir: Path):
        if not src.exists():
            return None

        dst = dest_dir / src.name
        counter = 1

        while dst.exists():
            dst = dest_dir / f"{src.stem}_{counter}{src.suffix}"
            counter += 1

        try:
            src.replace(dst)
            return dst
        except Exception as e:
            QMessageBox.warning(
                self,
                "Move Failed",
                f"Could not move:\n{src}\n\n{e}"
            )
            return None