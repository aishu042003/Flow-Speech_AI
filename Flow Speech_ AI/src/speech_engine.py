
import gc
from pathlib import Path

import streamlit as st
from faster_whisper import WhisperModel


# ==========================================
# SPEECHFLOW AI
# AUDIO TO TEXT ENGINE
# ==========================================

DEFAULT_MODEL = "tiny"

AVAILABLE_MODELS = [
    "tiny",
    "base",
    "small"
]

SUPPORTED_LANGUAGES = {
    "en": "English",
    "ta": "Tamil",
    "ml": "Malayalam",
    "kn": "Kannada",
    "hi": "Hindi",
    "te": "Telugu",
    "fr": "French",
    "de": "German",
    "es": "Spanish",
    "ar": "Arabic",
    "ja": "Japanese",
    "zh": "Chinese",
    "pt": "Portuguese",
    "ru": "Russian"
}


# ==========================================
# LOAD WHISPER MODEL
# ==========================================

@st.cache_resource(show_spinner=False)
def load_model(model_size="tiny"):

    if model_size not in AVAILABLE_MODELS:
        model_size = DEFAULT_MODEL

    gc.collect()

    try:
        model = WhisperModel(
            model_size,
            device="cpu",
            compute_type="int8",
            cpu_threads=2,
            num_workers=1
        )

        return model

    except Exception as error:
        gc.collect()

        raise RuntimeError(
            f"Could not load the {model_size} model. "
            "Please try Tiny or check available RAM. "
            f"Details: {error}"
        ) from error


# ==========================================
# TRANSCRIBE AUDIO
# WITH WORD-LEVEL TIMESTAMPS
# ==========================================

def transcribe_audio(
    audio_path,
    model_size="tiny",
    language=None,
    selected_languages=None
):

    audio_path = Path(audio_path)

    if not audio_path.exists():
        raise FileNotFoundError(
            f"Audio file not found: {audio_path}"
        )

    if audio_path.stat().st_size == 0:
        raise ValueError(
            "The uploaded audio file is empty."
        )

    model = load_model(model_size)

    # ======================================
    # DETERMINE SOURCE LANGUAGE
    # ======================================

    source_language = None

    if language and str(language).lower() not in (
        "auto",
        "auto-detect"
    ):
        source_language = str(language).lower()

    elif selected_languages:

        if isinstance(selected_languages, str):
            source_language = selected_languages.lower()

        elif isinstance(selected_languages, list):
            if len(selected_languages) == 1:
                source_language = str(
                    selected_languages[0]
                ).lower()

    if (
        source_language
        and source_language not in SUPPORTED_LANGUAGES
    ):
        source_language = None

    # ======================================
    # WHISPER OPTIONS
    # ======================================

    options = {
        "beam_size": 5,
        "temperature": 0,
        "condition_on_previous_text": True,
        "vad_filter": False,
        "word_timestamps": True
    }

    if source_language:
        options["language"] = source_language

    # ======================================
    # RUN TRANSCRIPTION
    # ======================================

    try:

        with st.spinner(
            "Listening to your audio and identifying individual words..."
        ):

            segments, info = model.transcribe(
                str(audio_path),
                **options
            )

            full_text_parts = []
            segment_results = []

            for segment in segments:

                segment_text = str(
                    segment.text
                ).strip()

                if not segment_text:
                    continue

                full_text_parts.append(segment_text)

                # ==================================
                # PRESERVE ORIGINAL WORD SPACING
                # ==================================

                word_results = []

                if segment.words:

                    for word in segment.words:

                        # Preserve Whisper's leading spaces.
                        word_text = str(word.word)

                        if not word_text.strip():
                            continue

                        if (
                            word.start is None
                            or word.end is None
                        ):
                            continue

                        word_results.append({
                            "start": float(word.start),
                            "end": float(word.end),
                            "text": word_text,
                            "probability": (
                                float(word.probability)
                                if word.probability is not None
                                else None
                            )
                        })

                # ==================================
                # SAVE SEGMENT AND WORD DATA
                # ==================================

                segment_results.append({
                    "start": float(segment.start),
                    "end": float(segment.end),
                    "text": segment_text,
                    "words": word_results
                })

            full_text = " ".join(
                full_text_parts
            ).strip()

        if not full_text:
            raise ValueError(
                "No speech was detected in this audio."
            )

        return {
            "text": full_text,
            "segments": segment_results,
            "language": info.language,
            "language_probability": float(
                info.language_probability
            ),
            "duration": float(info.duration)
        }

    except Exception as error:

        gc.collect()

        raise RuntimeError(
            f"Audio transcription failed: {error}"
        ) from error
