"""Reads a file's name + content snippet and asks Ollama for category + clean name."""
import json
import re
from pathlib import Path
import requests

CATEGORIES = [
    "Documents", "Invoices & Bills", "Study Notes", "Work & Projects", "Code",
    "Images", "Screenshots", "Videos", "Audio", "Archives", "Spreadsheets",
    "Presentations", "Personal", "Installers", "Others",
]

TEXT_EXT = {".txt", ".md", ".py", ".js", ".ts", ".java", ".c", ".cpp", ".html", ".css",
            ".json", ".csv", ".log", ".xml", ".yml", ".yaml", ".ini", ".sql", ".sh"}

EXT_FALLBACK = {
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".svg", ".heic"},
    "Videos": {".mp4", ".mkv", ".mov", ".avi", ".webm"},
    "Audio": {".mp3", ".wav", ".flac", ".m4a", ".aac"},
    "Archives": {".zip", ".rar", ".7z", ".tar", ".gz"},
    "Spreadsheets": {".xls", ".xlsx", ".csv", ".ods"},
    "Presentations": {".ppt", ".pptx", ".key"},
    "Code": {".py", ".js", ".ts", ".java", ".c", ".cpp", ".html", ".css", ".sql", ".sh"},
    "Installers": {".exe", ".msi", ".dmg", ".apk", ".deb"},
    "Documents": {".doc", ".docx", ".pdf", ".txt", ".md", ".rtf"},
}


def fallback_category(path: Path) -> str:
    ext = path.suffix.lower()
    for cat, exts in EXT_FALLBACK.items():
        if ext in exts:
            return cat
    return "Others"


def read_snippet(path: Path, limit: int = 800) -> str:
    ext = path.suffix.lower()
    try:
        if ext in TEXT_EXT:
            return path.read_text(errors="ignore")[:limit]
        if ext == ".pdf":
            from pypdf import PdfReader
            reader = PdfReader(str(path))
            text = reader.pages[0].extract_text() if reader.pages else ""
            return (text or "")[:limit]
    except Exception:
        pass
    return ""


def safe_name(name: str) -> str:
    name = re.sub(r'[\\/:*?"<>|]', "", name).strip().strip(".")
    return re.sub(r"\s+", "_", name)[:80]


def safe_category(cat: str) -> str:
    cat = re.sub(r'[\\/:*?"<>|]', "", cat).strip()
    return cat[:40] or "Others"


def classify(path: Path, model: str, ollama_url: str, timeout: int = 60) -> dict:
    """Returns {category, new_name, reason, source}. Falls back to extension rules if Ollama fails."""
    snippet = read_snippet(path)
    prompt = f"""You organise messy files. Decide the best folder and a clean descriptive file name.

Allowed categories: {", ".join(CATEGORIES)}

File name: {path.name}
Extension: {path.suffix}
Content preview: {snippet if snippet else "(not readable)"}

Reply ONLY with JSON:
{{"category": "<one allowed category>", "new_name": "<clean name WITHOUT extension, max 6 words>", "reason": "<max 12 words>"}}"""
    try:
        r = requests.post(
            f"{ollama_url}/api/generate",
            json={"model": model, "prompt": prompt, "stream": False, "format": "json",
                  "options": {"temperature": 0.1}},
            timeout=timeout,
        )
        r.raise_for_status()
        data = json.loads(r.json()["response"])
        cat = safe_category(str(data.get("category", "Others")))
        new = safe_name(str(data.get("new_name", ""))) or path.stem
        return {"category": cat, "new_name": new, "reason": str(data.get("reason", ""))[:120], "source": "ai"}
    except Exception as e:
        return {"category": fallback_category(path), "new_name": safe_name(path.stem) or path.stem,
                "reason": f"Ollama use aagala, extension rule use panna ({type(e).__name__})", "source": "fallback"}
