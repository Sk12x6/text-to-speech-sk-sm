# 🎙️ SK-SM v2 — Voice Cloning Pipeline

Clone any voice using **XTTS v2** (text-to-speech) + **Applio RVC** (voice conversion).  
Currently featuring: **Peter Griffin**, **Stewie Griffin**, and **Brian Griffin**.

---

## 🚀 Quick Start (Windows)

### Prerequisites
- **Python 3.10 or 3.11** — [Download](https://www.python.org/downloads/)
- **Git** — [Download](https://git-scm.com/downloads)
- **Git LFS** — [Download](https://git-lfs.com/) (crucial for downloading the large model files)
- **NVIDIA GPU** highly recommended for fast generation.

### Step 1: Install Applio (Voice Conversion Backend)
The Applio engine powers the final voice conversion step.
1. Download from [Applio GitHub](https://github.com/IAHispano/Applio)
2. Extract the folder and place it directly at `C:\Applio-main` (the app will auto-detect it here).
3. Run `C:\Applio-main\run-install.bat` and let it finish.
4. **Important**: The app requires predictor models (`rmvpe.pt`, `fcpe.pt`). Ensure they are downloaded into `C:\Applio-main\rvc\models\predictors\`.

> **Note:** If you install Applio elsewhere, set the `APPLIO_DIR` environment variable to point to your custom path.

### Step 2: Clone this Repository
```bash
git lfs install
git clone https://github.com/Sk12x6/text-to-speech-sk-sm.git
cd text-to-speech-sk-sm
```

### Step 3: Run Setup
```bash
setup.bat
```
This automatically:
- Creates an isolated Python virtual environment (`venv`).
- Installs the required dependencies (PyTorch, TTS, Streamlit).
- Fixes PyTorch and Transformers compatibility issues.

### Step 4: Launch the App
```bash
run.bat
```
The app will open in your browser at `http://localhost:8501`. On the first run, the XTTS base model (~1.8GB) will automatically download in the background.

---

## ➕ Adding New Characters (Easy Method)

We've made adding new characters as simple as downloading files and updating a single list.

1. **Get Reference Audio**: Find 10-30 seconds of clean speech (no background noise or music) for your character. Save it as a `.wav` file in the `reference_audio/` folder.
2. **Get the RVC Model**: Go to [weights.gg](https://www.weights.gg) and search for your character. Download the `.pth` and `.index` files.
3. **Save Models**: Create a folder for the character in `models/` (e.g., `models/my_character/`) and place the `.pth` and `.index` files there.
4. **Update `app.py`**: Open `app.py` and add a new entry to the `CHARACTERS` dictionary. It looks like this:

```python
    "My Character": {
        "emoji": "🧑",
        "ref_wav": os.path.join(PROJECT_DIR, "reference_audio", "my_character.wav"),
        "pth":     os.path.join(PROJECT_DIR, "models", "my_character", "model.pth"),
        "index":   os.path.join(PROJECT_DIR, "models", "my_character", "model.index"),
        "pitch":   0, # Shift pitch up/down (e.g., 2 for higher, -2 for lower)
        "default": "This is what I will say by default.",
    },
```
Save the file, and the app will instantly update!

---

## 📁 Project Structure

```
sk-sm_v2/
├── .vscode/                  # IDE configurations (auto-fixes import warnings)
├── models/                   # RVC model folders (Peter, Stewie, Brian)
├── reference_audio/          # Reference voice samples (.wav)
├── output/                   # Generated audio outputs
├── app.py                    # Main Streamlit web app & Character Registry
├── script.py                 # Quick XTTS text script
├── test_rvc.py               # Quick RVC conversion test
├── setup.bat                 # One-click environment setup
├── run.bat                   # One-click launcher
└── share.bat                 # Share app via ngrok tunnel
```

---

## ⚠️ Troubleshooting

| Issue | Fix |
|-------|-----|
| `git lfs pull` shows errors | Ensure you ran `git lfs install` before cloning. |
| WeightsUnpickler error (PyTorch 2.6+) | We've included a patch in `app.py` that fixes the `weights_only=True` default change. |
| Applio not found | Ensure Applio is exactly at `C:\Applio-main` or set the `APPLIO_DIR` environment variable. |
| RVC output is missing/empty | Check `C:\Applio-main\rvc\models\predictors\`. You must have `rmvpe.pt` downloaded. |
| Red lines in VS Code | Open `app.py` in VS Code and select the `venv` interpreter. We added settings to fix this automatically. |

---

## 📝 License

For personal/educational use only. Voice cloning should be used responsibly.
