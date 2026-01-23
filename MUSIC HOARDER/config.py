from pathlib import Path

# === SAFE TEST BASE (NO REAL FILES) ===
BASE_DIR = Path(r"C:\Users\kevinadam\Downloads\MH_TEST")

DOWNLOADS_DIR = BASE_DIR / "Downloads"
DJ_LIBRARY_DIR = BASE_DIR / "DJ"

SERATO_SUBCRATES_DIR = BASE_DIR / "SERATO_TEST"
CRATE_NAME = "TEST.crate"

# === AUDIO TYPES ===
AUDIO_EXTENSIONS = {
    ".mp3",
    ".wav",
    ".flac",
    ".aiff",
    ".aac",
}

# === PLAYLISTS ===
PLAYLISTS_DIR = Path("playlists")
FUNNEL_PLAYLIST = PLAYLISTS_DIR / "funnel.m3u"