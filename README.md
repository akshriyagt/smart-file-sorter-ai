# 🗂️ AI File Organizer (Ollama)

Downloads folder romba messy-a irukka? Idhu ovvoru file-oda **name + content** padichu,
local AI (Ollama) moolama **category folder + clean file name** suggest pannum.

## Features
- 🤖 Content-aware (txt/code/pdf padikkum) – extension mattum illa
- 👀 Preview first – edit pannalam (folder / name), apram apply
- ↩️ Undo last batch
- 🔒 Files overwrite aagathu; selected folder-ku veliya move aagathu
- 🔌 Ollama illana extension-based fallback
- 🌐 Web UI + 💻 CLI

## Setup
```bash
ollama pull llama3.2
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                              # Windows: copy .env.example .env
python app.py                                     # http://127.0.0.1:5001
```

## CLI
```bash
python cli.py ~/Downloads            # dry run
python cli.py ~/Downloads --apply    # move
python cli.py ~/Downloads --undo     # undo last
```

## Test
```bash
python -m unittest discover tests
```

## Extend pannum ideas
- Image content classification (llava vision model)
- Duplicate file finder
- Watch mode (auto-organize new downloads)
