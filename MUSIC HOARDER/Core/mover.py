import shutil
from pathlib import Path
from config import DJ_LIBRARY_DIR


def move_to_library(src: Path) -> Path:
    DJ_LIBRARY_DIR.mkdir(parents=True, exist_ok=True)

    dest = DJ_LIBRARY_DIR / src.name

    counter = 1
    while dest.exists():
        dest = DJ_LIBRARY_DIR / f"{src.stem}_{counter}{src.suffix}"
        counter += 1

    shutil.move(str(src), str(dest))
    return dest