import json
from pathlib import Path
from datetime import datetime

LOG_PATH = Path("state/ingest_log.json")


def ensure_log_exists():
    LOG_PATH.parent.mkdir(exist_ok=True)
    if not LOG_PATH.exists():
        LOG_PATH.write_text("[]", encoding="utf-8")


def read_log_safe():
    ensure_log_exists()

    try:
        text = LOG_PATH.read_text(encoding="utf-8").strip()
        if not text:
            return []
        return json.loads(text)
    except json.JSONDecodeError:
        LOG_PATH.write_text("[]", encoding="utf-8")
        return []


def add_entry(file_path: Path):
    data = read_log_safe()

    data.append({
        "path": str(file_path),
        "added_at": datetime.utcnow().isoformat()
    })

    LOG_PATH.write_text(
        json.dumps(data, indent=2),
        encoding="utf-8"
    )