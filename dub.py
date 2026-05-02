import os
from pydub import AudioSegment

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))

input_wav = os.path.join(PROJECT_DIR, "reference_audio", "peter.wav")
output_wav = os.path.join(PROJECT_DIR, "reference_audio", "peter_22k.wav")

audio = AudioSegment.from_wav(input_wav)
audio = audio.set_frame_rate(22050).set_channels(1)
audio.export(output_wav, format="wav")
print(f"Resampled to {output_wav}")
