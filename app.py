import os
import json
from pathlib import Path
import requests
from flask import Flask, render_template, request, Response, jsonify
from dotenv import load_dotenv

from organizer.classifier import classify, CATEGORIES
from organizer.mover import scan_files, apply_plan, undo_last

load_dotenv()
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", "llama3.2")
PORT = int(os.getenv("PORT", 5001))

app = Flask(__name__)


def _root(folder: str) -> Path:
    p = Path(folder).expanduser().resolve()
    if not p.is_dir():
        raise ValueError("Folder illa: " + folder)
    return p


@app.route("/")
def index():
    return render_template("index.html", default_model=DEFAULT_MODEL, categories=CATEGORIES)


@app.route("/api/models")
def models():
    try:
        r = requests.get(f"{OLLAMA_URL}/api/tags", timeout=5)
        return jsonify([m["name"] for m in r.json().get("models", [])])
    except requests.RequestException:
        return jsonify([])


@app.route("/api/scan", methods=["POST"])
def scan():
    """Streams one JSON line per file so the UI fills in live."""
    d = request.get_json(force=True)
    try:
        root = _root(d["folder"])
    except Exception as e:
        return jsonify({"error": str(e)}), 400
    model = d.get("model", DEFAULT_MODEL)
    recursive = bool(d.get("recursive"))

    def gen():
        for p in scan_files(root, recursive):
            res = classify(p, model, OLLAMA_URL)
            res["src"] = str(p.relative_to(root))
            res["ext"] = p.suffix
            yield json.dumps(res) + "\n"

    return Response(gen(), mimetype="application/x-ndjson")


@app.route("/api/apply", methods=["POST"])
def apply():
    d = request.get_json(force=True)
    try:
        root = _root(d["folder"])
        return jsonify(apply_plan(root, d["items"]))
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/undo", methods=["POST"])
def undo():
    d = request.get_json(force=True)
    try:
        return jsonify(undo_last(_root(d["folder"])))
    except Exception as e:
        return jsonify({"error": str(e)}), 400


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=PORT, debug=True)
