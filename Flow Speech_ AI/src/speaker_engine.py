
import torch
import torchaudio
import huggingface_hub


# ==========================================
# SPEECHFLOW AI
# SPEAKER DIARIZATION ENGINE
# ==========================================

def diarize_audio(
    audio_path,
    hf_token,
    model_name="pyannote/speaker-diarization-3.1"
):
    if not hf_token:
        raise ValueError(
            "Hugging Face access token is required."
        )

    original_download = None

    try:
        # ======================================
        # HUGGING FACE TOKEN COMPATIBILITY
        # ======================================

        original_download = huggingface_hub.hf_hub_download

        def compatible_download(*args, **kwargs):
            old_token = kwargs.pop("use_auth_token", None)

            if "token" not in kwargs and old_token is not None:
                kwargs["token"] = old_token

            return original_download(*args, **kwargs)

        huggingface_hub.hf_hub_download = compatible_download

        # ======================================
        # IMPORT PYANNOTE
        # ======================================

        from pyannote.audio import Pipeline
        from pyannote.audio.core.task import (
            Specifications,
            Problem,
            Resolution
        )

        # ======================================
        # PYTORCH CHECKPOINT COMPATIBILITY
        # ======================================

        torch.serialization.add_safe_globals([
            torch.torch_version.TorchVersion,
            Specifications,
            Problem,
            Resolution
        ])

        # ======================================
        # LOAD AUDIO
        # ======================================

        waveform, sample_rate = torchaudio.load(
            str(audio_path)
        )

        waveform = waveform.to(dtype=torch.float32)

        if waveform.ndim == 1:
            waveform = waveform.unsqueeze(0)

        if waveform.ndim != 2:
            raise ValueError(
                "Audio must have a valid channel and sample dimension."
            )

        if waveform.shape[0] == 0 or waveform.shape[1] == 0:
            raise ValueError(
                "The audio file contains no audio samples."
            )

        if sample_rate <= 0:
            raise ValueError(
                "The audio file has an invalid sample rate."
            )

        # ======================================
        # LOAD PYANNOTE MODEL
        # ======================================

        pipeline = Pipeline.from_pretrained(
            model_name,
            use_auth_token=hf_token
        )

        if pipeline is None:
            raise RuntimeError(
                "Could not load the PyAnnote model. "
                "Check your Hugging Face token and model access."
            )

        # CPU processing
        pipeline.to(torch.device("cpu"))

        # ======================================
        # RUN SPEAKER DIARIZATION
        # ======================================

        audio_data = {
            "waveform": waveform,
            "sample_rate": sample_rate
        }

        output = pipeline(audio_data)

        # Support both newer and older PyAnnote outputs
        if hasattr(output, "speaker_diarization"):
            diarization = output.speaker_diarization
        else:
            diarization = output

        if not hasattr(diarization, "itertracks"):
            raise RuntimeError(
                "PyAnnote returned an unexpected diarization result."
            )

        # ======================================
        # EXTRACT SPEAKER TIMESTAMPS
        # ======================================

        results = []

        for turn, _, speaker in diarization.itertracks(
            yield_label=True
        ):
            start = float(turn.start)
            end = float(turn.end)

            if end <= start:
                continue

            results.append({
                "speaker": str(speaker),
                "start": start,
                "end": end,
                "duration": end - start
            })

        # Keep speaker turns in chronological order
        results.sort(
            key=lambda item: (item["start"], item["end"])
        )

        if not results:
            raise RuntimeError(
                "No speakers were detected in the audio."
            )

        return results

    except Exception as error:
        raise RuntimeError(
            f"Speaker diarization failed: {error}"
        ) from error

    finally:
        # Restore the original Hugging Face function
        if original_download is not None:
            huggingface_hub.hf_hub_download = original_download
