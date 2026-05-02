import os
import sys

# --- Auto-detect Paths ---
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
APPLIO_DIR = os.environ.get("APPLIO_DIR", "C:/Applio")

sys.path.insert(0, APPLIO_DIR)
os.chdir(APPLIO_DIR)

from rvc.infer.infer import VoiceConverter

# Paths
XTTS_INPUT = os.path.join(PROJECT_DIR, "output", "xtts_base.wav")
RVC_OUTPUT = os.path.join(PROJECT_DIR, "output", "peter_output.wav")
PETER_PTH = os.path.join(PROJECT_DIR, "models", "peter_griffin", "Peter_Griffin_e150_s10950.pth")
PETER_INDEX = os.path.join(PROJECT_DIR, "models", "peter_griffin", "added_IVF1565_Flat_nprobe_1_Peter_Griffin_v2.index")

os.makedirs(os.path.join(PROJECT_DIR, "output"), exist_ok=True)

vc = VoiceConverter()
vc.convert_audio(
    audio_input_path  = XTTS_INPUT,
    audio_output_path = RVC_OUTPUT,
    model_path        = PETER_PTH,
    index_path        = PETER_INDEX,
    pitch             = 0,
    index_rate        = 0.7,
    volume_envelope   = 1.0,
    protect           = 0.33,
    f0_method         = "rmvpe",
    split_audio       = False,
    f0_autotune       = False,
    f0_autotune_strength = 1.0,
    proposed_pitch    = False,
    proposed_pitch_threshold = 155.0,
    clean_audio       = False,
    clean_strength    = 0.7,
    export_format     = "WAV",
    embedder_model    = "contentvec",
    embedder_model_custom = None,
    post_process      = False,
    formant_shifting  = False,
    formant_qfrency   = 1.0,
    formant_timbre    = 1.0,
    reverb=False, pitch_shift=False, limiter=False,
    gain=False, distortion=False, chorus=False,
    bitcrush=False, clipping=False, compressor=False,
    delay=False,
    sid=0,
)
print("DONE! Output:", os.path.exists(RVC_OUTPUT))
