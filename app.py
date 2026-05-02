import streamlit as st
import os
import subprocess
import torch
import torchaudio
from TTS.tts.configs.xtts_config import XttsConfig
from TTS.tts.models.xtts import Xtts
import time

# --- Auto-detect Paths ---
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))

# XTTS model - TTS library caches here by default (auto-downloads on first run)
XTTS_MODEL_DIR = os.path.join(
    os.path.expanduser("~"), "AppData", "Local", "tts",
    "tts_models--multilingual--multi-dataset--xtts_v2"
)

# Applio - check env var first, then fallback to C:/Applio
APPLIO_DIR = os.environ.get("APPLIO_DIR", "C:/Applio")
APPLIO_PYTHON = os.path.join(APPLIO_DIR, "env", "python.exe")
APPLIO_CORE = os.path.join(APPLIO_DIR, "core.py")

# Peter Griffin RVC model - bundled in this repo
PETER_PTH = os.path.join(PROJECT_DIR, "models", "peter_griffin", "Peter_Griffin_e150_s10950.pth")
PETER_INDEX = os.path.join(PROJECT_DIR, "models", "peter_griffin", "added_IVF1565_Flat_nprobe_1_Peter_Griffin_v2.index")

# Reference audio
PETER_REF_WAV = os.path.join(PROJECT_DIR, "reference_audio", "peter.wav")

# Output directory
OUTPUT_DIR = os.path.join(PROJECT_DIR, "output")
os.makedirs(OUTPUT_DIR, exist_ok=True)
XTTS_OUT_PATH = os.path.join(OUTPUT_DIR, "xtts_base.wav")
FINAL_OUT_PATH = os.path.join(OUTPUT_DIR, "peter_output.wav")

st.set_page_config(page_title="SK Voice Cloning", layout="centered")
st.title("🎙️ SK Voice Cloning")
st.subheader("Currently featuring: Peter Griffin")

@st.cache_resource
def load_xtts_model():
    config = XttsConfig()
    config.load_json(os.path.join(XTTS_MODEL_DIR, "config.json"))
    model = Xtts.init_from_config(config)
    model.load_checkpoint(config, checkpoint_dir=XTTS_MODEL_DIR, eval=True)
    if torch.cuda.is_available():
        model.cuda()
    else:
        model.cpu()
    return model

# --- Startup Checks ---
missing = []
if not os.path.exists(PETER_PTH):
    missing.append(f"Peter Griffin .pth not found at `{PETER_PTH}`")
if not os.path.exists(PETER_INDEX):
    missing.append(f"Peter Griffin .index not found at `{PETER_INDEX}`")
if not os.path.exists(PETER_REF_WAV):
    missing.append(f"Reference audio not found at `{PETER_REF_WAV}`")
if not os.path.exists(APPLIO_PYTHON):
    missing.append(f"Applio not found at `{APPLIO_DIR}`. Install Applio or set APPLIO_DIR env var.")

if missing:
    st.error("⚠️ Setup issues detected:")
    for m in missing:
        st.warning(m)
    st.info("Run `setup.bat` first, or see README.md for manual setup instructions.")
    st.stop()

# Try to load model, show spinner
with st.spinner("Loading XTTS v2 Model into memory..."):
    try:
        model = load_xtts_model()
    except Exception as e:
        st.error(f"Failed to load XTTS model: {e}")
        st.stop()

text_input = st.text_area("Enter text for Peter Griffin to say:", "Hehehehe. You know what really grinds my gears?")

if st.button("Generate Voice", type="primary"):
    progress_text = st.empty()

    # Step 1: XTTS Generation
    progress_text.text("Step 1/2: Generating base voice with XTTS...")
    try:
        gpt_cond_latent, speaker_embedding = model.get_conditioning_latents(
            audio_path=[PETER_REF_WAV]
        )
        out = model.inference(
            text=text_input,
            language="en",
            gpt_cond_latent=gpt_cond_latent,
            speaker_embedding=speaker_embedding,
        )
        torchaudio.save(XTTS_OUT_PATH, torch.tensor(out["wav"]).unsqueeze(0), 24000)
    except Exception as e:
        st.error(f"XTTS Generation failed: {e}")
        st.stop()

    # Step 2: RVC Conversion
    progress_text.text("Step 2/2: Converting base voice to Peter Griffin with RVC...")

    command = [
        APPLIO_PYTHON, APPLIO_CORE, "infer",
        "--input_path", XTTS_OUT_PATH,
        "--output_path", FINAL_OUT_PATH,
        "--pth_path", PETER_PTH,
        "--index_path", PETER_INDEX,
        "--pitch", "0",
        "--index_rate", "0.7",
        "--volume_envelope", "1",
        "--protect", "0.33",
        "--f0_method", "rmvpe"
    ]

    try:
        result = subprocess.run(command, capture_output=True, text=True, cwd=APPLIO_DIR)
        progress_text.empty()

        if os.path.exists(FINAL_OUT_PATH):
            st.success("Voice conversion complete! 🎉")
            with open(FINAL_OUT_PATH, "rb") as f:
                audio_bytes = f.read()
            st.audio(audio_bytes, format="audio/wav")
            st.download_button("⬇️ Download Audio", audio_bytes, file_name="peter_griffin.wav", mime="audio/wav")
        else:
            st.error(f"RVC ran but produced no output.\n\n**stdout:** {result.stdout[-800:] if result.stdout else 'none'}\n\n**stderr:** {result.stderr[-800:] if result.stderr else 'none'}")
    except Exception as e:
        st.error(f"RVC error: {e}")
