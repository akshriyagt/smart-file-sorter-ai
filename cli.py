"""Terminal usage:
   python cli.py ~/Downloads              # preview only (dry run)
   python cli.py ~/Downloads --apply      # actually move files
   python cli.py ~/Downloads --undo       # undo last batch
"""
import os
import argparse
from pathlib import Path
from dotenv import load_dotenv
from organizer.classifier import classify
from organizer.mover import scan_files, apply_plan, undo_last

load_dotenv()
ap = argparse.ArgumentParser()
ap.add_argument("folder")
ap.add_argument("--apply", action="store_true")
ap.add_argument("--undo", action="store_true")
ap.add_argument("--recursive", action="store_true")
ap.add_argument("--model", default=os.getenv("DEFAULT_MODEL", "llama3.2"))
a = ap.parse_args()

root = Path(a.folder).expanduser().resolve()
url = os.getenv("OLLAMA_URL", "http://localhost:11434")

if a.undo:
    print(undo_last(root)["message"])
    raise SystemExit

plan = []
for p in scan_files(root, a.recursive):
    r = classify(p, a.model, url)
    r["src"] = str(p.relative_to(root))
    plan.append(r)
    print(f"{r['src']:40} -> {r['category']}/{r['new_name']}{p.suffix}  [{r['source']}]")

if a.apply and plan:
    print(apply_plan(root, plan))
else:
    print("\nDry run. Move panna --apply add pannunga.")
