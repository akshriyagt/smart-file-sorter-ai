"""Scan, apply and undo — all moves stay inside the chosen root folder."""
import json
import shutil
from pathlib import Path

LOG_NAME = ".ai_organizer_log.json"


def scan_files(root: Path, recursive: bool = False, max_files: int = 200):
    it = root.rglob("*") if recursive else root.iterdir()
    count = 0
    for p in sorted(it):
        if not p.is_file() or p.name.startswith(".") or p.name == LOG_NAME:
            continue
        yield p
        count += 1
        if count >= max_files:
            break


def _inside(root: Path, p: Path) -> bool:
    try:
        p.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


def _unique(dst: Path) -> Path:
    if not dst.exists():
        return dst
    i = 1
    while True:
        cand = dst.with_name(f"{dst.stem}_{i}{dst.suffix}")
        if not cand.exists():
            return cand
        i += 1


def apply_plan(root: Path, items: list) -> dict:
    """items: [{src, category, new_name}] (src relative to root). Never overwrites."""
    moved, skipped = [], []
    for it in items:
        src = (root / it["src"])
        if not src.is_file() or not _inside(root, src):
            skipped.append(it["src"])
            continue
        dst = _unique(root / it["category"] / (it["new_name"] + src.suffix))
        if not _inside(root, dst):
            skipped.append(it["src"])
            continue
        if dst.resolve() == src.resolve():
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(src), str(dst))
        moved.append({"src": str(src.relative_to(root)), "dst": str(dst.relative_to(root))})

    log_path = root / LOG_NAME
    history = json.loads(log_path.read_text()) if log_path.exists() else []
    if moved:
        history.append(moved)
        log_path.write_text(json.dumps(history, indent=2))
    return {"moved": len(moved), "skipped": len(skipped)}


def undo_last(root: Path) -> dict:
    log_path = root / LOG_NAME
    if not log_path.exists():
        return {"restored": 0, "message": "Undo panna edhuvum illa"}
    history = json.loads(log_path.read_text())
    if not history:
        return {"restored": 0, "message": "Undo panna edhuvum illa"}
    batch = history.pop()
    restored = 0
    for m in reversed(batch):
        dst, src = root / m["dst"], root / m["src"]
        if dst.exists() and not src.exists():
            src.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(dst), str(src))
            restored += 1
            parent = dst.parent
            if parent != root and parent.exists() and not any(parent.iterdir()):
                parent.rmdir()
    log_path.write_text(json.dumps(history, indent=2))
    return {"restored": restored, "message": f"{restored} files restore aachu"}
