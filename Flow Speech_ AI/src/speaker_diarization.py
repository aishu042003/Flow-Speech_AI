
import os
import torch
import torchaudio
from pathlib import Path
from functools import lru_cache
from dotenv import load_dotenv

# =========================================================
# SPEECHFLOW AI - SPEAKER DIARIZATION
# Pyannote Speaker Diarization 3.1
# =========================================================

load_dotenv()

MODEL_NAME = "pyannote/speaker-diarization-3.1"
TARGET_SAMPLE_RATE = 16000


# =========================================================
# HUGGING FACE COMPATIBILITY
# =========================================================

def apply_huggingface_compatibility():
    import huggingface_hub
    from huggingface_hub import file_download

    original_download = huggingface_hub.hf_hub_download

    def compatible_download(*args, **kwargs):
        if "use_auth_token" in kwargs:
            old_token = kwargs.pop("use_auth_token")
            kwargs.setdefault("token", old_token)

        return original_download(*args, **kwargs)

    huggingface_hub.hf_hub_download = compatible_download
    file_download.hf_hub_download = compatible_download


apply_huggingface_compatibility()

from pyannote.audio import Pipeline


# =========================================================
# LOAD MODEL
# =========================================================

@lru_cache(maxsize=1)
def load_diarization_model():

    token = os.getenv("HF_TOKEN")

    if not token:
        raise ValueError("HF_TOKEN is missing from .env")

    print("Loading Pyannote diarization model...")

    pipeline = Pipeline.from_pretrained(
        MODEL_NAME,
        use_auth_token=token
    )

    if pipeline is None:
        raise RuntimeError("Could not load Pyannote model.")

    pipeline.to(torch.device("cpu"))

    print("Speaker diarization model loaded successfully!")

    return pipeline


# =========================================================
# AUDIO PREPROCESSING
# =========================================================

def prepare_audio(audio_path):

    audio_path = str(audio_path)

    waveform, sample_rate = torchaudio.load(audio_path)

    # Convert stereo or multichannel audio to mono
    if waveform.shape[0] > 1:
        waveform = waveform.mean(dim=0, keepdim=True)

    # Resample to 16 kHz
    if sample_rate != TARGET_SAMPLE_RATE:
        resampler = torchaudio.transforms.Resample(
            orig_freq=sample_rate,
            new_freq=TARGET_SAMPLE_RATE
        )
        waveform = resampler(waveform)

    # Ensure valid audio length
    if waveform.shape[-1] == 0:
        raise ValueError("Audio file contains no audio samples.")

    # Remove NaN and infinite values
    waveform = torch.nan_to_num(waveform)

    return {
        "waveform": waveform.float(),
        "sample_rate": TARGET_SAMPLE_RATE
    }


# =========================================================
# SPEAKER DIARIZATION
# =========================================================

def diarize_audio(
    audio_path,
    num_speakers=None,
    min_speakers=None,
    max_speakers=None
):

    audio_path = Path(audio_path)

    if not audio_path.exists():
        raise FileNotFoundError(
            f"Audio file not found: {audio_path}"
        )

    if not audio_path.is_file():
        raise ValueError("Audio path must point to a file.")

    try:
        print("Preparing audio...")

        audio_data = prepare_audio(audio_path)

        pipeline = load_diarization_model()

        options = {}

        if num_speakers is not None:
            options["num_speakers"] = num_speakers
        else:
            if min_speakers is not None:
                options["min_speakers"] = min_speakers

            if max_speakers is not None:
                options["max_speakers"] = max_speakers

        print("Identifying speakers...")

        diarization = pipeline(
            audio_data,
            **options
        )

        if hasattr(diarization, "speaker_diarization"):
            diarization = diarization.speaker_diarization

        speaker_segments = []

        for segment, track, speaker in diarization.itertracks(
            yield_label=True
        ):

            speaker_segments.append({
                "start": round(float(segment.start), 2),
                "end": round(float(segment.end), 2),
                "speaker": str(speaker)
            })

        speaker_segments.sort(
            key=lambda item: item["start"]
        )

        print(
            f"Completed! Found {len(speaker_segments)} "
            "speaker segments."
        )

        return speaker_segments

    except Exception as error:
        raise RuntimeError(
            f"Speaker diarization failed: {error}"
        ) from error


# =========================================================
# UNIQUE SPEAKERS
# =========================================================

def get_speakers(speaker_segments):

    return sorted({
        item["speaker"]
        for item in speaker_segments
    })


# =========================================================
# FORMATTED SPEAKER TIMELINE
# =========================================================

def format_speaker_transcript(speaker_segments):

    if not speaker_segments:
        return "No speakers detected."

    lines = []

    for item in speaker_segments:

        lines.append(
            f"[{item['start']:.2f}s - "
            f"{item['end']:.2f}s] "
            f"{item['speaker']}"
        )

    return "\n".join(lines)
