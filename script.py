import os
import torch
import torchaudio
from TTS.tts.configs.xtts_config import XttsConfig
from TTS.tts.models.xtts import Xtts

# --- Auto-detect Paths ---
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))

XTTS_MODEL_DIR = os.path.join(
    os.path.expanduser("~"), "AppData", "Local", "tts",
    "tts_models--multilingual--multi-dataset--xtts_v2"
)
PETER_REF_WAV = os.path.join(PROJECT_DIR, "reference_audio", "peter.wav")
OUTPUT_DIR = os.path.join(PROJECT_DIR, "output")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Load config and model directly
config = XttsConfig()
config.load_json(os.path.join(XTTS_MODEL_DIR, "config.json"))

model = Xtts.init_from_config(config)
model.load_checkpoint(config, checkpoint_dir=XTTS_MODEL_DIR, eval=True)
model.cuda() if torch.cuda.is_available() else model.cpu()

# Get voice conditioning from your reference WAV
gpt_cond_latent, speaker_embedding = model.get_conditioning_latents(
    audio_path=[PETER_REF_WAV]
)

# Generate audio
out = model.inference(
    text="Hello, this is a test of the XTTS v2 model. It can generate speech from text using the voice conditioning from the provided WAV file.",
    language="en",
    gpt_cond_latent=gpt_cond_latent,
    speaker_embedding=speaker_embedding,
)

# Save output
output_path = os.path.join(OUTPUT_DIR, "test_output.wav")
torchaudio.save(output_path, torch.tensor(out["wav"]).unsqueeze(0), 24000)
print(f"Done! Saved to {output_path}")
