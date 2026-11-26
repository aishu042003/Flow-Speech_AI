import os
import librosa
import numpy as np
import soundfile as sf

from pathlib import Path
import tempfile


SAMPLE_RATE = 16000

SUPPORTED_FORMATS = [
    ".wav", ".mp3", ".m4a",
    ".flac", ".ogg", ".aac",
    ".mp4", ".mpeg"
]


def validate_audio(audio_file):

    if audio_file is None:
        raise ValueError("No audio file provided.")

    filename = getattr(
        audio_file,
        "name",
        str(audio_file)
    )

    extension = Path(filename).suffix.lower()

    if extension not in SUPPORTED_FORMATS:
        raise ValueError(
            f"Unsupported audio format: {extension}"
        )

    return True


def prepare_audio(
    audio_file,
    output_dir="data/processed",
    sample_rate=SAMPLE_RATE
):

    validate_audio(audio_file)

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    filename = getattr(audio_file, "name", "audio.wav")
    suffix = Path(filename).suffix.lower()

    temp_path = None

    try:

        with tempfile.NamedTemporaryFile(
            suffix=suffix,
            delete=False
        ) as temp:

            if hasattr(audio_file, "getvalue"):
                temp.write(audio_file.getvalue())
            else:
                with open(audio_file, "rb") as source:
                    temp.write(source.read())

            temp_path = temp.name

        audio, sr = librosa.load(
            temp_path,
            sr=sample_rate,
            mono=True
        )

        if len(audio) == 0:
            raise ValueError("Audio is empty.")

        peak = np.max(np.abs(audio))

        if peak > 0:
            audio = audio / peak * 0.95

        output_file = output_dir / "processed_audio.wav"

        sf.write(
            str(output_file),
            audio,
            sample_rate
        )

        return str(output_file)

    finally:

        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)


def get_audio_info(audio_path):

    audio, sr = librosa.load(
        str(audio_path),
        sr=None,
        mono=False
    )

    return {
        "sample_rate": sr,
        "duration": round(
            librosa.get_duration(y=audio, sr=sr), 2
        ),
        "channels": 1 if audio.ndim == 1 else audio.shape[0],
        "file_size_mb": round(
            os.path.getsize(audio_path) / (1024 * 1024), 2
        )
    }


def split_audio(
    audio_path,
    chunk_seconds=600,
    overlap_seconds=1,
    output_dir="data/chunks"
):

    if chunk_seconds <= overlap_seconds:
        raise ValueError("Invalid chunk and overlap duration.")

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    audio, sr = librosa.load(
        audio_path,
        sr=SAMPLE_RATE,
        mono=True
    )

    chunk_size = int(chunk_seconds * sr)
    step = int((chunk_seconds - overlap_seconds) * sr)

    chunks = []

    for index, start in enumerate(range(0, len(audio), step)):

        end = min(start + chunk_size, len(audio))

        chunk_path = output_dir / f"chunk_{index + 1}.wav"

        sf.write(
            str(chunk_path),
            audio[start:end],
            sr
        )

        chunks.append({
            "path": str(chunk_path),
            "start_seconds": start / sr,
            "end_seconds": end / sr
        })

        if end == len(audio):
            break

    return chunks


def cleanup_chunks(chunks):

    for chunk in chunks:

        path = chunk["path"] if isinstance(chunk, dict) else chunk

        Path(path).unlink(missing_ok=True)

    return True