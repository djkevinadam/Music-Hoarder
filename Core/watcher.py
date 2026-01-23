import time
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

from Core.mover import move_to_library
from Core.log import add_entry
from Core.playlist import append_to_playlist
from config import DOWNLOADS_DIR, AUDIO_EXTENSIONS, FUNNEL_PLAYLIST


def is_audio_file(path: Path) -> bool:
    return path.is_file() and path.suffix.lower() in AUDIO_EXTENSIONS


class FunnelHandler(FileSystemEventHandler):
    def on_created(self, event):
        if event.is_directory:
            return

        path = Path(event.src_path)

        if not is_audio_file(path):
            return

        # wait until file copy finishes
        time.sleep(1)

        try:
            new_path = move_to_library(path)
            add_entry(new_path)
            append_to_playlist(FUNNEL_PLAYLIST, new_path)
            print("🎧 Ingested:", new_path.name)
        except Exception as e:
            print("⚠️ Error ingesting:", path.name, e)


def start_watcher():
    observer = Observer()
    observer.schedule(FunnelHandler(), DOWNLOADS_DIR, recursive=False)
    observer.start()

    print("🎛️ MUSIC HOARDER watching:", DOWNLOADS_DIR)

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()

    observer.join()