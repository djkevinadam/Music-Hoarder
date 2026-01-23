from pathlib import Path


def append_to_playlist(playlist_path: Path, track_path: Path):
    playlist_path.parent.mkdir(exist_ok=True)

    # ensure file exists
    if not playlist_path.exists():
        playlist_path.write_text("", encoding="utf-8")

    with playlist_path.open("a", encoding="utf-8") as f:
        f.write(str(track_path) + "\n")