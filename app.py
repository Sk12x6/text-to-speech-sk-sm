import streamlit as st
import os
import subprocess
import torch
import torchaudio

# --- PyTorch 2.6+ Compatibility Fix ---
# PyTorch 2.6 changed torch.load default from weights_only=False to weights_only=True.
# TTS library was built before this change and doesn't pass the flag explicitly.
_original_torch_load = torch.load
def _patched_torch_load(*args, **kwargs):
    kwargs.setdefault("weights_only", False)
    return _original_torch_load(*args, **kwargs)
torch.load = _patched_torch_load

from TTS.tts.configs.xtts_config import XttsConfig
from TTS.tts.models.xtts import Xtts

# ─── Paths ──────────────────────────────────────────────────────────────────
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))

XTTS_MODEL_DIR = os.path.join(
    os.path.expanduser("~"), "AppData", "Local", "tts",
    "tts_models--multilingual--multi-dataset--xtts_v2"
)

def _find_applio():
    if "APPLIO_DIR" in os.environ:
        return os.environ["APPLIO_DIR"]
    for candidate in ["C:/Applio-main", "C:/Applio"]:
        if os.path.exists(os.path.join(candidate, "env", "python.exe")):
            return candidate
    return "C:/Applio"

APPLIO_DIR    = _find_applio()
APPLIO_PYTHON = os.path.join(APPLIO_DIR, "env", "python.exe")
APPLIO_CORE   = os.path.join(APPLIO_DIR, "core.py")

OUTPUT_DIR = os.path.join(PROJECT_DIR, "output")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ─── Character Registry ────────────────────────────────────────────────────────
# To add a new character:
#   1. Add a 10-30s clean WAV to reference_audio/<name>.wav
#   2. Add the RVC .pth and .index to models/<name>/
#   3. Add an entry here — nothing else needs to change.
#
# Fields:
#   emoji       - shown in the UI selector
#   ref_wav     - path to reference audio for XTTS voice conditioning
#   pth         - path to RVC .pth model (set to None if no RVC model yet)
#   index       - path to RVC .index file (set to None if no RVC model yet)
#   pitch       - RVC pitch shift in semitones (0 = no shift)
#   default     - pre-filled example text in the text box

CHARACTERS = {
    "Peter Griffin": {
        "emoji": "🍺",
        "ref_wav": os.path.join(PROJECT_DIR, "reference_audio", "peter.wav"),
        "pth":     os.path.join(PROJECT_DIR, "models", "peter_griffin", "Peter_Griffin_e150_s10950.pth"),
        "index":   os.path.join(PROJECT_DIR, "models", "peter_griffin", "added_IVF1565_Flat_nprobe_1_Peter_Griffin_v2.index"),
        "pitch":   0,
        "default": "Hehehehe. You know what really grinds my gears?",
    },
    "Stewie Griffin": {
        "emoji": "🍼",
        "ref_wav": os.path.join(PROJECT_DIR, "reference_audio", "stewie.wav"),
        "pth":     os.path.join(PROJECT_DIR, "models", "stewie_griffin", "stewie.pth"),
        "index":   os.path.join(PROJECT_DIR, "models", "stewie_griffin", "stewie.index"),
        "pitch":   2,   # Stewie's voice is slightly higher
        "default": "Blast! What the deuce do you think you're doing?",
    },
    "Brian Griffin": {
        "emoji": "🐶",
        "ref_wav": os.path.join(PROJECT_DIR, "reference_audio", "brian.wav"),
        "pth":     os.path.join(PROJECT_DIR, "models", "brian_griffin", "brian.pth"),
        "index":   os.path.join(PROJECT_DIR, "models", "brian_griffin", "brian.index"),
        "pitch":   -2,  # Brian's voice is slightly lower/deeper
        "default": "You know, I've been working on my novel. It's about a dog who—never mind.",
    },
}

# ─── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(page_title="SK Voice Cloning", layout="centered")
st.title("🎙️ SK Voice Cloning")
st.markdown("Powered by **XTTS v2** + **Applio RVC**")
st.divider()

# ─── Startup: check Applio ────────────────────────────────────────────────────
if not os.path.exists(APPLIO_PYTHON):
    st.error(f"⚠️ Applio not found at `{APPLIO_DIR}`. Install Applio or set the `APPLIO_DIR` environment variable.")
    st.info("Run `setup.bat` first, or see README.md for manual setup instructions.")
    st.stop()

# ─── Load XTTS Model (cached, loaded once) ────────────────────────────────────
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

with st.spinner("Loading XTTS v2 model into memory..."):
    try:
        model = load_xtts_model()
    except Exception as e:
        st.error(f"Failed to load XTTS model: {e}")
        st.stop()

# ─── Character Selector ───────────────────────────────────────────────────────
char_names = list(CHARACTERS.keys())
char_labels = [f"{CHARACTERS[c]['emoji']}  {c}" for c in char_names]

st.subheader("Choose a Character")
selected_label = st.radio(
    "Character",
    char_labels,
    horizontal=True,
    label_visibility="collapsed",
)
selected_name = char_names[char_labels.index(selected_label)]
char = CHARACTERS[selected_name]

# ─── Character Status ─────────────────────────────────────────────────────────
col1, col2, col3 = st.columns(3)
ref_ok   = os.path.exists(char["ref_wav"])
pth_ok   = char["pth"]   is not None and os.path.exists(char["pth"])
index_ok = char["index"] is not None and os.path.exists(char["index"])
rvc_ok   = pth_ok and index_ok

col1.metric("Reference Audio", "✅ Ready" if ref_ok   else "❌ Missing")
col2.metric("RVC Model (.pth)", "✅ Ready" if pth_ok  else "❌ Missing")
col3.metric("RVC Index",        "✅ Ready" if index_ok else "❌ Missing")

if not ref_ok:
    st.warning(f"Add a reference audio file: `reference_audio/{selected_name.lower().split()[0]}.wav`")
if not rvc_ok:
    st.info(
        f"No RVC model found for **{selected_name}**. "
        f"Download a model from [weights.gg](https://www.weights.gg) and place the `.pth` and `.index` files in "
        f"`models/{selected_name.lower().replace(' ', '_')}/`. "
        f"Without it, output will be raw XTTS only (no voice conversion)."
    )

st.divider()

# ─── Text Input ───────────────────────────────────────────────────────────────
text_input = st.text_area(
    f"Enter text for **{selected_name}** to say:",
    value=char["default"],
    height=120,
)

# ─── Generate Button ──────────────────────────────────────────────────────────
if not ref_ok:
    st.button("Generate Voice", disabled=True, help="Add a reference audio file first.")
elif st.button("🎤  Generate Voice", type="primary", use_container_width=True):

    progress = st.progress(0, text="Starting...")
    status   = st.empty()

    # ── Step 1: XTTS ──────────────────────────────────────────────────────────
    XTTS_OUT  = os.path.join(OUTPUT_DIR, "xtts_base.wav")
    FINAL_OUT = os.path.join(OUTPUT_DIR, f"{selected_name.lower().replace(' ', '_')}_output.wav")

    status.text("Step 1/2 — Generating base voice with XTTS v2...")
    progress.progress(10, text="Generating XTTS audio...")

    try:
        gpt_cond_latent, speaker_embedding = model.get_conditioning_latents(
            audio_path=[char["ref_wav"]]
        )
        out = model.inference(
            text=text_input,
            language="en",
            gpt_cond_latent=gpt_cond_latent,
            speaker_embedding=speaker_embedding,
        )
        torchaudio.save(XTTS_OUT, torch.tensor(out["wav"]).unsqueeze(0), 24000)
        progress.progress(50, text="XTTS done. Running RVC voice conversion...")
    except Exception as e:
        progress.empty()
        st.error(f"XTTS generation failed: {e}")
        st.stop()

    # ── Step 2: RVC ───────────────────────────────────────────────────────────
    if rvc_ok:
        status.text(f"Step 2/2 — Converting voice to {selected_name} with RVC...")

        command = [
            APPLIO_PYTHON, APPLIO_CORE, "infer",
            "--input_path",      XTTS_OUT,
            "--output_path",     FINAL_OUT,
            "--pth_path",        char["pth"],
            "--index_path",      char["index"],
            "--pitch",           str(char["pitch"]),
            "--index_rate",      "0.7",
            "--volume_envelope", "1",
            "--protect",         "0.33",
            "--f0_method",       "rmvpe",
        ]

        try:
            result = subprocess.run(command, capture_output=True, text=True, cwd=APPLIO_DIR)
            progress.progress(100, text="Done!")
            status.empty()

            if os.path.exists(FINAL_OUT):
                st.success(f"✅ Voice conversion complete!")
                with open(FINAL_OUT, "rb") as f:
                    audio_bytes = f.read()
                st.audio(audio_bytes, format="audio/wav")
                fname = f"{selected_name.lower().replace(' ', '_')}.wav"
                st.download_button("⬇️ Download Audio", audio_bytes, file_name=fname, mime="audio/wav")
            else:
                st.error(
                    f"RVC ran but produced no output.\n\n"
                    f"**stdout:** {result.stdout[-800:] if result.stdout else 'none'}\n\n"
                    f"**stderr:** {result.stderr[-800:] if result.stderr else 'none'}"
                )
        except Exception as e:
            st.error(f"RVC error: {e}")

    else:
        # No RVC model — serve raw XTTS output
        progress.progress(100, text="Done (XTTS only — no RVC model)!")
        status.empty()
        st.warning(f"⚠️ No RVC model for {selected_name} — playing raw XTTS output (voice not converted).")
        with open(XTTS_OUT, "rb") as f:
            audio_bytes = f.read()
        st.audio(audio_bytes, format="audio/wav")
        st.download_button("⬇️ Download Audio (XTTS only)", audio_bytes, file_name="xtts_output.wav", mime="audio/wav")
