# 🎙️ SK-SM v2 — Voice Cloning Pipeline

Clone any voice using **XTTS v2** (text-to-speech) + **Applio RVC** (voice conversion).  
Currently featuring: **Peter Griffin** 🐔

---

## 🚀 Quick Start (Windows)

### Prerequisites
- **Python 3.10+** — [Download](https://www.python.org/downloads/)
- **Git** — [Download](https://git-scm.com/downloads)
- **Git LFS** — [Download](https://git-lfs.com/) (needed for model files)
- **NVIDIA GPU** recommended (works on CPU but slow)

### Step 1: Clone the repo
```bash
git lfs install
git clone https://github.com/YOUR_USERNAME/sk-sm_v2.git
cd sk-sm_v2
```

### Step 2: Run setup (one time)
```bash
setup.bat
```
This will:
- Create a Python virtual environment
- Install all dependencies (PyTorch, TTS, Streamlit, etc.)
- Check that Applio and model files are in place

### Step 3: Install Applio (one time)
If you don't have Applio installed:
1. Download from [Applio GitHub](https://github.com/IAHispano/Applio)
2. Extract to `C:\Applio`
3. Run `C:\Applio\run-install.bat`

### Step 4: Launch the app
```bash
run.bat
```

The app opens in your browser at `http://localhost:8501` 🎉

---

## 📁 Project Structure

```
sk-sm_v2/
├── models/peter_griffin/     # RVC model files (Git LFS)
│   ├── *.pth                 # Voice model weights
│   └── *.index               # Voice index file
├── reference_audio/          # Reference voice samples
│   └── peter.wav             # Peter Griffin reference
├── output/                   # Generated audio (gitignored)
├── app.py                    # Main Streamlit web app
├── video.py                  # Multi-character conversation generator
├── script.py                 # Quick XTTS test script
├── test_rvc.py               # RVC conversion test
├── dub.py                    # Audio resampler utility
├── setup.bat                 # One-click setup
├── run.bat                   # One-click launcher
└── share.bat                 # Share via ngrok tunnel
```

---

## 🔗 Share with Friends

Want friends to try your voice cloning? Run:
```bash
share.bat
```
This uses [ngrok](https://ngrok.com/) to create a public URL. Requires a free ngrok account.

---

## ➕ Adding New Characters

1. Get a clean audio sample of the character (10-30 seconds, `.wav`)
2. Place it in `reference_audio/` (e.g., `stewie.wav`)
3. Train an RVC model using Applio
4. Place the `.pth` and `.index` files in `models/character_name/`
5. Update `app.py` to point to the new model

---

## ⚠️ Troubleshooting

| Issue | Fix |
|-------|-----|
| `git lfs pull` shows errors | Install Git LFS: `git lfs install` then `git lfs pull` |
| XTTS model not found | The model auto-downloads on first run (~1.8 GB) |
| Applio not found | Install Applio to `C:\Applio` or set `APPLIO_DIR` env var |
| CUDA out of memory | Close other GPU apps, or it will fall back to CPU |
| Slow generation on CPU | Normal — GPU recommended for real-time use |

---

## 📝 License

For personal/educational use only. Voice cloning should be used responsibly.
