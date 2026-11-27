
import os
import gc
import html
from pathlib import Path
from datetime import datetime

from dotenv import load_dotenv

# ============================================================
# ENVIRONMENT CONFIGURATION
# ============================================================

load_dotenv()

for variable in (
    "OPENBLAS_NUM_THREADS",
    "GOTO_NUM_THREADS",
    "OMP_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ[variable] = "1"

os.environ["OMP_DYNAMIC"] = "FALSE"

HF_TOKEN = os.getenv("HF_TOKEN", "").strip()

import streamlit as st

# ============================================================
# WINDOWS FFMPEG SUPPORT
# ============================================================

FFMPEG_DLL_HANDLE = None
FFMPEG_DLL_ERROR = ""

if os.name == "nt":
    ffmpeg_paths = [
        Path.home() / "Downloads" /
        "ffmpeg-7.1.1-full_build-shared" / "bin",
        Path.home() / "AppData/Local/Microsoft/WinGet/Packages",
    ]

    for path in ffmpeg_paths:
        if path.is_dir() and (path / "avcodec-61.dll").exists():
            try:
                FFMPEG_DLL_HANDLE = os.add_dll_directory(str(path))
                break
            except Exception as exc:
                FFMPEG_DLL_ERROR = str(exc)

# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="SpeechFlow AI",
    page_icon="🎙️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============================================================
# MIDNIGHT LUXE THEME
# ============================================================

st.markdown(
    """
    <style>
    @import url(
        'https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&family=Playfair+Display:wght@500;600;700&display=swap'
    );

    :root {
        --sf-background: #101513;
        --sf-panel: #18211E;
        --sf-card: #202C27;
        --sf-pink: #E75480;
        --sf-light-pink: #FFB6D9;
        --sf-rose: #C83E70;
        --sf-text: #F1F5F2;
        --sf-muted: #A8B8B0;
        --sf-border: rgba(231,84,128,0.25);
    }

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    .stApp {
        background:
            radial-gradient(
                circle at 15% 0%,
                rgba(231,84,128,0.12),
                transparent 35%
            ),
            var(--sf-background);
        color: var(--sf-text);
    }

    h1, h2, h3 {
        font-family: 'Playfair Display', serif !important;
        color: var(--sf-light-pink) !important;
    }

    [data-testid="stSidebar"] {
        background: #141D19;
        border-right: 1px solid var(--sf-border);
    }

    [data-testid="stMetric"] {
        background: var(--sf-card);
        border: 1px solid var(--sf-border);
        border-radius: 12px;
        padding: 15px;
    }

    [data-testid="stMetricValue"] {
        color: var(--sf-light-pink);
    }

    [data-testid="stMetricLabel"] {
        color: var(--sf-muted);
    }

    div[data-testid="stExpander"] {
        background: var(--sf-panel);
        border: 1px solid var(--sf-border);
        border-radius: 12px;
    }

    div[data-testid="stFileUploader"] {
        background: var(--sf-panel);
        border: 1px dashed var(--sf-pink);
        border-radius: 14px;
        padding: 12px;
    }

    .stButton > button,
    .stDownloadButton > button {
        background: linear-gradient(135deg, #E75480, #C83E70);
        color: white;
        border-radius: 9px;
        font-weight: 700;
        border: 1px solid transparent;
    }

    .stButton > button:hover,
    .stDownloadButton > button:hover {
        background: #FFB6D9;
        color: #24131B;
        border-color: #FFB6D9;
    }

    .stTextArea textarea,
    .stSelectbox div[data-baseweb="select"] {
        background: var(--sf-panel);
        color: var(--sf-text);
        border-color: var(--sf-border);
    }

    [data-testid="stTabs"] button {
        color: var(--sf-muted);
        font-weight: 600;
    }

    [data-testid="stTabs"] button[aria-selected="true"] {
        color: var(--sf-light-pink);
        border-bottom-color: var(--sf-pink);
    }

    code, pre {
        font-family: 'JetBrains Mono', monospace !important;
    }

    hr {
        border-color: var(--sf-border);
    }

    footer {
        visibility: hidden;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ============================================================
# CONFIGURATION
# ============================================================

from config import APP_TITLE, UPLOAD_DIR

UPLOAD_DIR = Path(UPLOAD_DIR)
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# ============================================================
# OPTIONAL THEME
# ============================================================

try:
    from components.theme import apply_custom_theme
    apply_custom_theme()
except Exception:
    pass

# ============================================================
# DATABASE
# ============================================================

DATABASE_AVAILABLE = False
DATABASE_ERROR = ""

try:
    from src.database import init_db, save_session
    init_db()
    DATABASE_AVAILABLE = True
except Exception as exc:
    DATABASE_ERROR = str(exc)

# ============================================================
# TRANSLATION ENGINE
# ============================================================

TRANSLATION_AVAILABLE = False
TRANSLATION_ERROR = ""

try:
    from src.translation_engine import (
        translate_text,
        get_supported_languages,
        get_language_code as engine_language_code,
        convert_tamil_to_tanglish,
    )
    TRANSLATION_AVAILABLE = True
except Exception as exc:
    TRANSLATION_ERROR = str(exc)

# ============================================================
# LANGUAGE OPTIONS
# ============================================================

LANGUAGE_NAMES = {
    "ta": "Tamil",
    "en": "English",
    "hi": "Hindi",
    "ml": "Malayalam",
    "te": "Telugu",
    "kn": "Kannada",
    "bn": "Bengali",
    "mr": "Marathi",
    "gu": "Gujarati",
    "pa": "Punjabi",
    "ur": "Urdu",
    "or": "Odia",
    "as": "Assamese",
    "brx": "Bodo",
    "doi": "Dogri",
    "ks": "Kashmiri",
    "kok": "Konkani",
    "mai": "Maithili",
    "mni": "Manipuri",
    "ne": "Nepali",
    "sa": "Sanskrit",
    "sat": "Santali",
    "sd": "Sindhi",
}

TANGLISH_LABEL = "Tanglish (Tamil in English letters)"

# ============================================================
# GENERAL HELPERS
# ============================================================

def safe_text(value, default="Not available"):
    if value is None:
        return default

    if isinstance(value, str):
        return value

    if isinstance(value, dict):
        for key in (
            "text", "transcript", "summary",
            "result", "output", "content"
        ):
            if key in value:
                return safe_text(value[key], default)

    if isinstance(value, list):
        return "\n".join(str(item) for item in value)

    return str(value)


def get_segment_value(segment, key, default=None):
    if isinstance(segment, dict):
        return segment.get(key, default)

    return getattr(segment, key, default)


def format_timestamp(seconds):
    try:
        seconds = max(0, int(float(seconds)))
    except (TypeError, ValueError):
        seconds = 0

    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    remaining = seconds % 60

    return f"{hours:02d}:{minutes:02d}:{remaining:02d}"


def run_optional_analysis(function, transcript, label):
    try:
        return function(transcript)
    except Exception as exc:
        return {"error": f"{label} failed: {exc}"}
    finally:
        gc.collect()


# ============================================================
# NORMALIZE WHISPER SEGMENTS
# ============================================================

def normalize_segments(segments):
    normalized = []

    for segment in segments or []:
        try:
            start = float(
                get_segment_value(segment, "start", 0) or 0
            )
            end = float(
                get_segment_value(segment, "end", 0) or 0
            )
        except (TypeError, ValueError):
            continue

        text = safe_text(
            get_segment_value(segment, "text", ""),
            "",
        ).strip()

        if not text:
            continue

        raw_words = get_segment_value(
            segment, "words", []
        ) or []

        words = []

        for word in raw_words:
            try:
                word_start = get_segment_value(word, "start")
                word_end = get_segment_value(word, "end")

                if word_start is None or word_end is None:
                    continue

                word_text = safe_text(
                    get_segment_value(word, "text", ""),
                    "",
                )

                if not word_text.strip():
                    continue

                words.append({
                    "start": float(word_start),
                    "end": float(word_end),
                    "text": word_text,
                })

            except (TypeError, ValueError):
                continue

        words.sort(key=lambda item: item["start"])

        normalized.append({
            "start": start,
            "end": end,
            "text": text,
            "words": words,
        })

    return sorted(normalized, key=lambda item: item["start"])


# ============================================================
# NORMALIZE SPEAKER TURNS
# ============================================================

def normalize_speakers(rows):
    if rows is None:
        return []

    if isinstance(rows, dict):
        rows = rows.get(
            "segments",
            rows.get("speakers", rows.get("speaker_rows", [])),
        )

    if hasattr(rows, "itertracks"):
        annotation_rows = []

        for segment, track, label in rows.itertracks(
            yield_label=True
        ):
            annotation_rows.append({
                "start": float(segment.start),
                "end": float(segment.end),
                "speaker": str(label),
            })

        rows = annotation_rows

    normalized = []

    for row in rows or []:
        if not isinstance(row, dict):
            continue

        try:
            start = float(row.get("start", 0))
            end = float(row.get("end", 0))
        except (TypeError, ValueError):
            continue

        if end <= start:
            continue

        original_id = (
            row.get("original_speaker")
            or row.get("speaker")
            or row.get("speaker_label")
            or row.get("label")
            or row.get("speaker_id")
            or "Unknown"
        )

        normalized.append({
            "start": start,
            "end": end,
            "duration": end - start,
            "original_speaker": str(original_id),
        })

    normalized.sort(key=lambda item: item["start"])

    speaker_labels = {}

    for row in normalized:
        original_id = row["original_speaker"]

        if original_id not in speaker_labels:
            speaker_labels[original_id] = (
                f"Speaker {len(speaker_labels) + 1}"
            )

        row["speaker_label"] = speaker_labels[original_id]

    return normalized


# ============================================================
# WORD-LEVEL SPEAKER MATCHING
# ============================================================

def find_word_speaker(word_start, word_end, speaker_rows):
    if not speaker_rows:
        return "Unknown"

    midpoint = (word_start + word_end) / 2
    best_speaker = "Unknown"
    best_overlap = 0.0

    for speaker in speaker_rows:
        overlap = max(
            0.0,
            min(word_end, speaker["end"])
            - max(word_start, speaker["start"]),
        )

        if overlap > best_overlap:
            best_overlap = overlap
            best_speaker = speaker["speaker_label"]

    if best_overlap > 0:
        return best_speaker

    nearest_distance = float("inf")
    nearest_speaker = "Unknown"

    for speaker in speaker_rows:
        if midpoint < speaker["start"]:
            distance = speaker["start"] - midpoint
        elif midpoint > speaker["end"]:
            distance = midpoint - speaker["end"]
        else:
            distance = 0

        if distance < nearest_distance:
            nearest_distance = distance
            nearest_speaker = speaker["speaker_label"]

    if nearest_distance <= 0.35:
        return nearest_speaker

    return "Unknown"


# ============================================================
# SEGMENT-LEVEL SPEAKER MATCHING FALLBACK
# ============================================================

def find_segment_speaker(start, end, speaker_rows):
    duration = max(0.001, end - start)

    overlap_by_speaker = {}

    for speaker in speaker_rows:
        overlap = max(
            0.0,
            min(end, speaker["end"])
            - max(start, speaker["start"]),
        )

        label = speaker["speaker_label"]

        overlap_by_speaker[label] = (
            overlap_by_speaker.get(label, 0.0) + overlap
        )

    if not overlap_by_speaker:
        return "Unknown"

    best_speaker = max(
        overlap_by_speaker,
        key=overlap_by_speaker.get,
    )

    best_ratio = overlap_by_speaker[best_speaker] / duration

    if best_ratio >= 0.15:
        return best_speaker

    midpoint = (start + end) / 2

    nearest_distance = float("inf")
    nearest_speaker = "Unknown"

    for speaker in speaker_rows:
        if speaker["start"] <= midpoint <= speaker["end"]:
            return speaker["speaker_label"]

        distance = min(
            abs(midpoint - speaker["start"]),
            abs(midpoint - speaker["end"]),
        )

        if distance < nearest_distance:
            nearest_distance = distance
            nearest_speaker = speaker["speaker_label"]

    if nearest_distance <= 0.5:
        return nearest_speaker

    return "Unknown"


# ============================================================
# JOIN WHISPER WORDS
# ============================================================

def join_word_text(words):
    combined = ""

    punctuation = {
        ".", ",", "!", "?", ";", ":",
        "%", ")", "]", "}", "…"
    }

    opening = {"(", "[", "{", "“", "‘", '"'}

    for word in words:
        token = str(word.get("text", ""))

        if not token:
            continue

        if not combined:
            combined = token.strip()
        elif token[0].isspace():
            combined += token
        elif token[0] in punctuation:
            combined += token
        elif combined[-1] in opening:
            combined += token
        else:
            combined += " " + token

    return combined.strip()


# ============================================================
# BUILD SPEAKER-WISE TRANSCRIPT
# ============================================================

def build_speaker_transcript(segments, speaker_rows):
    if not segments or not speaker_rows:
        return []

    word_items = []

    for segment in segments:
        words = segment.get("words", [])
        valid_word_items = []

        for word in words:
            try:
                start = float(word["start"])
                end = float(word["end"])
            except (KeyError, TypeError, ValueError):
                continue

            if end <= start:
                continue

            word_text = str(word.get("text", ""))

            if not word_text.strip():
                continue

            speaker = find_word_speaker(
                start,
                end,
                speaker_rows,
            )

            valid_word_items.append({
                "start": start,
                "end": end,
                "speaker": speaker,
                "text": word_text,
            })

        matched_words = [
            item for item in valid_word_items
            if item["speaker"] != "Unknown"
        ]

        if matched_words:
            word_items.extend(valid_word_items)
            continue

        segment_start = float(segment["start"])
        segment_end = float(segment["end"])

        segment_speaker = find_segment_speaker(
            segment_start,
            segment_end,
            speaker_rows,
        )

        word_items.append({
            "start": segment_start,
            "end": segment_end,
            "speaker": segment_speaker,
            "text": segment["text"],
        })

    word_items.sort(key=lambda item: item["start"])

    if not word_items:
        return []

    grouped = []
    current = None

    for item in word_items:

        if current is None:
            current = {
                "start": item["start"],
                "end": item["end"],
                "speaker": item["speaker"],
                "words": [item],
            }
            continue

        gap = item["start"] - current["end"]

        if (
            item["speaker"] != current["speaker"]
            or gap > 1.25
        ):
            grouped.append({
                "start": current["start"],
                "end": current["end"],
                "speaker": current["speaker"],
                "text": join_word_text(current["words"]),
            })

            current = {
                "start": item["start"],
                "end": item["end"],
                "speaker": item["speaker"],
                "words": [item],
            }

        else:
            current["words"].append(item)
            current["end"] = max(
                current["end"],
                item["end"],
            )

    if current:
        grouped.append({
            "start": current["start"],
            "end": current["end"],
            "speaker": current["speaker"],
            "text": join_word_text(current["words"]),
        })

    return [
        row for row in grouped
        if row["text"].strip()
    ]


def make_speaker_text(rows):
    return "\n".join(
        f"[{format_timestamp(row['start'])}] "
        f"{row['speaker']}: {row['text']}"
        for row in rows
    )


# ============================================================
# LANGUAGE HELPERS
# ============================================================

def get_language_code(value):
    if isinstance(value, dict):
        value = (
            value.get("language")
            or value.get("code")
            or value.get("detected_language")
        )

    return str(value).strip() if value else "Unknown"


def contains_tamil_script(text):
    return any(
        "\u0B80" <= char <= "\u0BFF"
        for char in str(text)
    )


def build_translation_language_options(language_data):
    if not isinstance(language_data, dict):
        raise ValueError("Invalid language dictionary.")

    return {
        str(label).strip(): str(code).strip()
        for code, label in language_data.items()
        if str(code).strip() and str(label).strip()
    }


def get_source_language_for_translation(
    selected_source,
    whisper_language,
    detected_language,
    transcript,
    target_language,
):
    if target_language == "Tanglish":
        if not contains_tamil_script(transcript):
            raise ValueError(
                "Tanglish requires Tamil-script transcription."
            )
        return "ta-IN"

    if selected_source != "auto":
        return engine_language_code(selected_source)

    source = whisper_language

    if not source or source == "Unknown":
        source = detected_language

    if not source or source == "Unknown":
        raise ValueError(
            "Source language could not be detected. "
            "Please select it manually."
        )

    return engine_language_code(source)


def translate_transcript(
    transcript,
    source_language,
    target_language,
):
    if target_language == "Tanglish":
        if not contains_tamil_script(transcript):
            raise ValueError(
                "Tanglish requires Tamil-script text."
            )

        return convert_tamil_to_tanglish(transcript)

    if not source_language:
        raise ValueError("Source language is missing.")

    if source_language == target_language:
        return transcript

    result = translate_text(
        text=transcript,
        target_language=target_language,
        source_language=source_language,
    )

    return safe_text(result, "").strip()


def display_result(value, default="Not available"):
    if isinstance(value, (dict, list)):
        st.json(value)
    else:
        st.write(safe_text(value, default))


# ============================================================
# SPEAKER COLORS
# ============================================================

SPEAKER_COLORS = [
    {
        "color": "#FF69B4",
        "background": "rgba(255,105,180,0.12)",
    },
    {
        "color": "#FFB6D9",
        "background": "rgba(255,182,217,0.12)",
    },
    {
        "color": "#E75480",
        "background": "rgba(231,84,128,0.12)",
    },
    {
        "color": "#D98CA7",
        "background": "rgba(217,140,167,0.12)",
    },
    {
        "color": "#F08BAA",
        "background": "rgba(240,139,170,0.12)",
    },
    {
        "color": "#C77DAD",
        "background": "rgba(199,125,173,0.12)",
    },
]


def get_speaker_color(index):
    return SPEAKER_COLORS[index % len(SPEAKER_COLORS)]


# ============================================================
# HEADER
# ============================================================

st.title("🎙️ SpeechFlow AI")

st.caption(
    "Multilingual Voice-to-Text Agent | "
    "Transcription • Speaker Identification • "
    "Conversation Analytics"
)

# ============================================================
# DASHBOARD
# ============================================================

try:
    from components.dashboard import show_dashboard
    show_dashboard()
except Exception as exc:
    st.warning(f"Dashboard unavailable: {exc}")

if not DATABASE_AVAILABLE:
    st.warning(f"Database unavailable: {DATABASE_ERROR}")

# ============================================================
# SIDEBAR SETTINGS
# ============================================================

st.sidebar.title("⚙️ Settings")

model_size = st.sidebar.selectbox(
    "Select Whisper Model",
    ["tiny", "base", "small"],
    index=1,
    help=(
        "Base is selected by default. "
        "Choose Tiny if your computer runs low on available RAM. "
        "Small requires more memory."
    ),
    key="whisper_model_selector",
)

selected_languages = list(LANGUAGE_NAMES.keys())

# ============================================================
# TRANSLATION SETTINGS
# ============================================================

st.sidebar.divider()
st.sidebar.subheader("🌐 Translation Settings")

translation_labels = {}

if TRANSLATION_AVAILABLE:
    try:
        translation_labels = build_translation_language_options(
            get_supported_languages()
        )

        if not translation_labels:
            raise ValueError("No supported languages returned.")

    except Exception as exc:
        TRANSLATION_AVAILABLE = False
        TRANSLATION_ERROR = str(exc)

if not TRANSLATION_AVAILABLE:
    st.sidebar.warning(
        f"Translation unavailable: {TRANSLATION_ERROR}"
    )

source_options = ["Auto-detect"] + sorted(
    translation_labels.keys()
)

selected_source_label = st.sidebar.selectbox(
    "Translate from",
    source_options,
    index=0,
    disabled=not TRANSLATION_AVAILABLE,
    key="translation_source_select",
)

selected_source_language = (
    "auto"
    if selected_source_label == "Auto-detect"
    else translation_labels[selected_source_label]
)

translation_options = sorted(translation_labels.keys())

if TRANSLATION_AVAILABLE:
    translation_options.append(TANGLISH_LABEL)

default_index = (
    translation_options.index("English")
    if "English" in translation_options
    else 0
)

selected_translation_label = st.sidebar.selectbox(
    "Translate into",
    translation_options,
    index=default_index,
    disabled=not TRANSLATION_AVAILABLE,
    key="translation_target_select",
)

if selected_translation_label == TANGLISH_LABEL:
    target_language = "Tanglish"
    target_language_label = TANGLISH_LABEL

elif selected_translation_label in translation_labels:
    target_language = translation_labels[
        selected_translation_label
    ]
    target_language_label = selected_translation_label

else:
    target_language = ""
    target_language_label = ""

# ============================================================
# SPEAKER SETTINGS
# ============================================================

st.sidebar.divider()
st.sidebar.subheader("👥 Speaker Identification")

enable_diarization = st.sidebar.checkbox(
    "Enable Speaker Diarization",
    value=False,
    key="enable_speaker_diarization",
)

if FFMPEG_DLL_ERROR:
    st.sidebar.warning(
        f"FFmpeg configuration: {FFMPEG_DLL_ERROR}"
    )

# ============================================================
# AUDIO UPLOAD
# ============================================================

st.subheader("📁 Upload Audio")

uploaded = st.file_uploader(
    "Upload your conversation audio",
    type=[
        "wav", "mp3", "m4a", "flac",
        "ogg", "mp4", "mpeg",
    ],
    key="audio_upload",
)

if uploaded is not None:

    file_extension = Path(uploaded.name).suffix.lower()

    saved_path = UPLOAD_DIR / (
        f"current_upload{file_extension}"
    )

    saved_path.write_bytes(uploaded.getbuffer())

    st.audio(uploaded)

    try:
        from src.audio_processor import (
            validate_audio,
            get_audio_info,
        )

        validation = validate_audio(saved_path)

        if validation is False:
            st.error("Invalid audio file.")
            st.stop()

        if (
            isinstance(validation, dict)
            and validation.get("valid") is False
        ):
            st.error(
                validation.get("message", "Invalid audio file.")
            )
            st.stop()

        audio_info = get_audio_info(saved_path)

        st.success("Audio uploaded successfully.")

        with st.expander("🎧 Audio Information"):
            if isinstance(audio_info, dict):
                st.json(audio_info)
            else:
                st.write(audio_info)

    except Exception as exc:
        st.error(f"Audio validation failed: {exc}")
        st.stop()

    # ========================================================
    # ANALYZE AUDIO
    # ========================================================

    if st.button(
        "🚀 Analyze Audio",
        type="primary",
        use_container_width=True,
        key="analyze_audio_button",
    ):

        if enable_diarization and not HF_TOKEN:
            st.error(
                "HF_TOKEN was not found. "
                "Add your Hugging Face token to your .env file."
            )
            st.stop()

        try:
            with st.spinner("Processing audio..."):

                # --------------------------------------------
                # TRANSCRIPTION
                # --------------------------------------------

                from src.speech_engine import transcribe_audio

                result = transcribe_audio(
                    saved_path,
                    model_size=model_size,
                    language=None,
                    selected_languages=selected_languages,
                )

                if not isinstance(result, dict):
                    raise ValueError(
                        "Transcription must return a dictionary."
                    )

                transcript = safe_text(
                    result.get("text", ""), ""
                ).strip()

                segments = normalize_segments(
                    result.get("segments", [])
                )

                whisper_language = get_language_code(
                    result.get("language")
                )

                language_probability = result.get(
                    "language_probability"
                )

                duration = result.get("duration")

                if not transcript:
                    raise ValueError("No speech was detected.")

                del result
                gc.collect()

                # --------------------------------------------
                # LANGUAGE DETECTION
                # --------------------------------------------

                try:
                    from src.language_engine import detect_language

                    detected_result = detect_language(transcript)

                    detected_language = get_language_code(
                        detected_result
                    )

                except Exception:
                    detected_language = "Unknown"

                if detected_language == "Unknown":
                    detected_language = whisper_language

                gc.collect()

                # --------------------------------------------
                # SPEAKER DIARIZATION
                # --------------------------------------------

                speaker_rows = []
                speaker_transcript = []
                diarization_error = ""

                if enable_diarization:
                    try:
                        with st.spinner(
                            "Identifying speakers using PyAnnote..."
                        ):

                            os.environ["HF_TOKEN"] = HF_TOKEN

                            import torchaudio

                            if not hasattr(
                                torchaudio,
                                "list_audio_backends",
                            ):
                                torchaudio.list_audio_backends = (
                                    lambda: ["soundfile"]
                                )

                            from src.speaker_engine import diarize_audio

                            raw_speakers = diarize_audio(
                                saved_path,
                                HF_TOKEN,
                            )

                            speaker_rows = normalize_speakers(
                                raw_speakers
                            )

                            speaker_transcript = (
                                build_speaker_transcript(
                                    segments,
                                    speaker_rows,
                                )
                            )

                            del raw_speakers

                        speaker_names = list(dict.fromkeys(
                            row["speaker_label"]
                            for row in speaker_rows
                        ))

                        # CORRECTED SPEAKER SECTION:
                        # No malformed else and no matched-count message.

                        if speaker_rows:
                            st.success(
                                "Speaker identification completed! "
                                f"Detected {len(speaker_names)} speaker(s)."
                            )
                        else:
                            st.warning("No speakers were detected.")

                    except Exception as exc:
                        diarization_error = str(exc)
                        speaker_rows = []
                        speaker_transcript = []

                        st.warning(
                            f"Speaker analysis unavailable: {exc}"
                        )

                    gc.collect()

                # --------------------------------------------
                # CONVERSATION ANALYSIS
                # --------------------------------------------

                try:
                    from src.conversation_engine import (
                        analyze_conversation,
                    )

                    insights = run_optional_analysis(
                        analyze_conversation,
                        transcript,
                        "Conversation analysis",
                    )

                except Exception as exc:
                    insights = {
                        "error": f"Conversation analysis unavailable: {exc}"
                    }

                gc.collect()

                # --------------------------------------------
                # EMOTION ANALYSIS
                # --------------------------------------------

                try:
                    from src.emotion_engine import analyze_emotion

                    emotion = run_optional_analysis(
                        analyze_emotion,
                        transcript,
                        "Emotion analysis",
                    )

                except Exception as exc:
                    emotion = {
                        "error": f"Emotion analysis unavailable: {exc}"
                    }

                gc.collect()

                # --------------------------------------------
                # SUMMARY
                # --------------------------------------------

                try:
                    from src.summarizer import summarize_text

                    summary = run_optional_analysis(
                        summarize_text,
                        transcript,
                        "Summary generation",
                    )

                except Exception as exc:
                    summary = {
                        "error": f"Summary unavailable: {exc}"
                    }

                gc.collect()

                # --------------------------------------------
                # TRANSLATION
                # --------------------------------------------

                translated = ""
                translation_error = ""
                translation_note = ""
                source_language = "auto"

                if TRANSLATION_AVAILABLE and target_language:
                    try:
                        source_language = (
                            get_source_language_for_translation(
                                selected_source_language,
                                whisper_language,
                                detected_language,
                                transcript,
                                target_language,
                            )
                        )

                        translated = translate_transcript(
                            transcript,
                            source_language,
                            target_language,
                        )

                        translated = safe_text(
                            translated, ""
                        ).strip()

                        if not translated:
                            translation_error = (
                                "Translation returned an empty result."
                            )

                        elif source_language == target_language:
                            translation_note = (
                                "Source and target languages are the same."
                            )

                    except Exception as exc:
                        translation_error = (
                            f"Translation failed: {exc}"
                        )

                elif not TRANSLATION_AVAILABLE:
                    translation_error = (
                        "Translation engine unavailable: "
                        + TRANSLATION_ERROR
                    )

                elif not target_language:
                    translation_error = (
                        "Please select a target language."
                    )

                gc.collect()

                # --------------------------------------------
                # FINAL ANALYSIS DATA
                # --------------------------------------------

                analysis = {
                    "filename": uploaded.name,
                    "transcript": transcript,
                    "segments": segments,
                    "language": detected_language,
                    "whisper_language": whisper_language,
                    "language_probability": language_probability,
                    "duration": duration,
                    "selected_languages": selected_languages,
                    "selected_source_language": selected_source_language,
                    "source_language_used": source_language,
                    "speakers": speaker_rows,
                    "speaker_transcript": speaker_transcript,
                    "diarization_error": diarization_error,
                    "conversation": insights,
                    "emotion": emotion,
                    "summary": summary,
                    "translation": translated,
                    "translation_error": translation_error,
                    "target_language": target_language,
                    "target_language_label": target_language_label,
                    "translation_note": translation_note,
                    "created_at": datetime.now().isoformat(),
                }

                st.session_state["analysis"] = analysis

                # --------------------------------------------
                # DATABASE SAVE
                # --------------------------------------------

                if DATABASE_AVAILABLE:
                    try:
                        save_session(analysis)
                    except Exception as exc:
                        st.warning(
                            f"Database save failed: {exc}"
                        )

                st.success(
                    "Audio analysis completed successfully!"
                )

                gc.collect()

        except Exception as exc:
            gc.collect()
            st.error(f"Analysis error: {exc}")

            with st.expander("Technical Error Details"):
                st.exception(exc)

# ============================================================
# DISPLAY ANALYSIS RESULTS
# ============================================================

if "analysis" in st.session_state:

    data = st.session_state["analysis"]

    st.divider()
    st.header("📊 Analysis Results")

    translation_is_current = (
        data.get("target_language", "")
        == target_language
        and data.get("selected_source_language", "auto")
        == selected_source_language
    )

    if not translation_is_current:
        st.warning(
            "Translation settings changed. "
            "Click Analyze Audio again to update the translation."
        )

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📝 Transcript",
        "📌 Summary",
        "👥 Speakers",
        "📈 Analytics",
        "📥 Export",
    ])

    # ========================================================
    # TAB 1 — TRANSCRIPT
    # ========================================================

    with tab1:

        st.subheader("📝 Original Transcript")

        detected_code = str(
            data.get("language", "Unknown")
        ).lower().replace("_", "-")

        detected_base_code = detected_code.split("-")[0]

        detected_label = LANGUAGE_NAMES.get(
            detected_base_code,
            data.get("language", "Unknown"),
        )

        st.caption(
            f"Detected source language: {detected_label}"
        )

        transcript_text = safe_text(
            data.get("transcript"), ""
        )

        st.text_area(
            "Original transcript",
            value=transcript_text,
            height=220,
            disabled=True,
            key="original_transcript_view",
        )

        st.download_button(
            "⬇️ Download Original Transcript",
            data=transcript_text,
            file_name="speechflow_transcript.txt",
            mime="text/plain",
            key="download_original",
        )

        if (
            data.get("translation_error")
            and translation_is_current
        ):
            st.warning(
                "Translation could not be completed: "
                + str(data["translation_error"])
            )

        if (
            data.get("translation")
            and translation_is_current
        ):

            st.divider()
            st.subheader("🌐 Translated Transcript")

            st.caption(
                "Translated into: "
                + data.get(
                    "target_language_label", "Unknown"
                )
            )

            if data.get("translation_note"):
                st.info(data["translation_note"])

            st.text_area(
                "Complete Translation",
                value=data["translation"],
                height=250,
                disabled=True,
                key="translated_transcript_view",
            )

            st.download_button(
                "⬇️ Download Translation",
                data=data["translation"],
                file_name="speechflow_translation.txt",
                mime="text/plain",
                key="download_translation",
            )

        elif not translation_is_current:
            st.info(
                "The previous translation is hidden because "
                "the translation settings have changed."
            )

    # ========================================================
    # TAB 2 — SUMMARY
    # ========================================================

    with tab2:

        st.subheader("📌 Conversation Summary")

        display_result(
            data.get("summary"),
            "No summary available.",
        )

        st.divider()

        st.subheader("💬 Conversation Insights")

        display_result(
            data.get("conversation"),
            "No conversation insights available.",
        )

        st.divider()

        st.subheader("😊 Emotion Analysis")

        display_result(
            data.get("emotion"),
            "No emotion analysis available.",
        )

    # ========================================================
    # TAB 3 — SPEAKER INTELLIGENCE
    # ========================================================

    with tab3:

        st.subheader("👥 Speaker Intelligence")

        speaker_rows = normalize_speakers(
            data.get("speakers", [])
        )

        speaker_transcript = data.get(
            "speaker_transcript", []
        )

        if speaker_rows:

            speaker_names = list(dict.fromkeys(
                row["speaker_label"]
                for row in speaker_rows
            ))

            total_speakers = len(speaker_names)

            st.success(
                f"Successfully identified {total_speakers} speakers."
            )

            display_transcript = []

            for row in speaker_transcript:
                display_transcript.append({
                    "start": float(row.get("start", 0)),
                    "end": float(row.get("end", 0)),
                    "speaker": str(row.get("speaker", "Unknown")),
                    "text": safe_text(row.get("text", ""), ""),
                })

            st.markdown("### 📊 Conversation Overview")

            total_segments = len(speaker_rows)

            total_speaking_time = sum(
                max(0, row["end"] - row["start"])
                for row in speaker_rows
            )

            col1, col2, col3 = st.columns(3)

            col1.metric("Total Speakers", total_speakers)
            col2.metric("Diarization Segments", total_segments)
            col3.metric(
                "Speaking Time",
                f"{total_speaking_time:.1f} sec",
            )

            st.divider()

            # -----------------------------------------------
            # INDIVIDUAL SPEAKER PROFILES
            # -----------------------------------------------

            st.markdown("### 🎙️ Individual Speaker Profiles")

            for index, display_name in enumerate(speaker_names):

                color_info = get_speaker_color(index)

                individual_rows = [
                    row for row in speaker_rows
                    if row["speaker_label"] == display_name
                ]

                speaking_time = sum(
                    max(0, row["end"] - row["start"])
                    for row in individual_rows
                )

                segment_count = len(individual_rows)

                first_time = min(
                    row["start"] for row in individual_rows
                )

                last_time = max(
                    row["end"] for row in individual_rows
                )

                percentage = (
                    speaking_time / total_speaking_time * 100
                    if total_speaking_time > 0 else 0
                )

                speaker_text = " ".join(
                    row["text"]
                    for row in display_transcript
                    if row["speaker"] == display_name
                    and row["text"].strip()
                )

                with st.container(border=True):

                    st.markdown(
                        f"""
                        <div style="
                            background:{color_info['background']};
                            border-left:5px solid {color_info['color']};
                            padding:14px;
                            border-radius:8px;
                            margin-bottom:12px;
                        ">
                            <h3 style="
                                color:{color_info['color']};
                                margin:0;
                            ">
                                👤 {html.escape(display_name)}
                            </h3>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                    metric1, metric2, metric3 = st.columns(3)

                    metric1.metric(
                        "Speaking Time",
                        f"{speaking_time:.1f} sec",
                    )

                    metric2.metric(
                        "Diarization Segments",
                        segment_count,
                    )

                    metric3.metric(
                        "Participation",
                        f"{percentage:.1f}%",
                    )

                    st.progress(
                        min(max(percentage / 100, 0), 1)
                    )

                    st.caption(
                        f"First speech: {format_timestamp(first_time)}"
                        f" | Last speech: {format_timestamp(last_time)}"
                    )

                    st.markdown("**📝 Speaker Transcript**")

                    if speaker_text:
                        st.write(speaker_text)
                    else:
                        st.info(
                            "No matched dialogue text for this speaker."
                        )

                    with st.expander(
                        f"⏱️ View {display_name} timestamps"
                    ):

                        for segment_index, row in enumerate(
                            individual_rows, start=1
                        ):

                            st.write(
                                f"{segment_index}. "
                                f"{format_timestamp(row['start'])}"
                                f" – "
                                f"{format_timestamp(row['end'])}"
                            )

            st.divider()

            # -----------------------------------------------
            # SPEAKER-WISE CONVERSATION
            # -----------------------------------------------

            st.markdown("### 💬 Speaker-wise Conversation")

            st.caption(
                "Each dialogue is matched with the speaker "
                "using Whisper word timestamps and PyAnnote turns."
            )

            if display_transcript:

                for row in display_transcript:

                    speaker_name = row["speaker"]

                    if speaker_name == "Unknown":
                        color_info = {
                            "color": "#A8B8B0",
                            "background": "rgba(168,184,176,0.10)",
                        }
                    else:
                        try:
                            speaker_index = speaker_names.index(
                                speaker_name
                            )
                        except ValueError:
                            speaker_index = 0

                        color_info = get_speaker_color(
                            speaker_index
                        )

                    st.markdown(
                        f"""
                        <div style="
                            background:{color_info['background']};
                            border-left:5px solid {color_info['color']};
                            padding:15px;
                            border-radius:9px;
                            margin-bottom:10px;
                        ">
                            <div style="
                                display:flex;
                                justify-content:space-between;
                                flex-wrap:wrap;
                                gap:8px;
                                margin-bottom:8px;
                            ">
                                <strong style="
                                    color:{color_info['color']};
                                    font-size:16px;
                                ">
                                    👤 {html.escape(speaker_name)}
                                </strong>
                                <span style="
                                    font-size:12px;
                                    color:#A8B8B0;
                                ">
                                    ⏱️ {format_timestamp(row['start'])}
                                    –
                                    {format_timestamp(row['end'])}
                                </span>
                            </div>
                            <div style="
                                font-size:15px;
                                line-height:1.6;
                                color:#F1F5F2;
                            ">
                                {html.escape(row['text'])}
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                speaker_text = make_speaker_text(
                    display_transcript
                )

                st.download_button(
                    "⬇️ Download Speaker-wise Transcript",
                    data=speaker_text,
                    file_name="speechflow_speaker_transcript.txt",
                    mime="text/plain",
                    key="download_speaker_transcript",
                    use_container_width=True,
                )

            else:
                st.warning(
                    "Speaker timestamps are available, but no "
                    "dialogue could be matched. Check that Whisper "
                    "segments contain word timestamps."
                )

            st.divider()

            # -----------------------------------------------
            # SPEAKER PARTICIPATION
            # -----------------------------------------------

            st.markdown("### 📈 Speaker Participation")

            try:
                import pandas as pd

                comparison_data = []

                for display_name in speaker_names:

                    individual_rows = [
                        row for row in speaker_rows
                        if row["speaker_label"] == display_name
                    ]

                    speaking_time = sum(
                        max(0, row["end"] - row["start"])
                        for row in individual_rows
                    )

                    percentage = (
                        speaking_time / total_speaking_time * 100
                        if total_speaking_time > 0 else 0
                    )

                    comparison_data.append({
                        "Speaker": display_name,
                        "Speaking Time (seconds)": round(
                            speaking_time, 2
                        ),
                        "Segments": len(individual_rows),
                        "Participation (%)": round(
                            percentage, 2
                        ),
                    })

                comparison_df = pd.DataFrame(comparison_data)

                st.dataframe(
                    comparison_df,
                    use_container_width=True,
                    hide_index=True,
                )

                chart_df = comparison_df.set_index(
                    "Speaker"
                )["Speaking Time (seconds)"]

                st.bar_chart(chart_df)

                st.download_button(
                    "⬇️ Download Speaker Statistics",
                    data=comparison_df.to_csv(index=False),
                    file_name="speaker_statistics.csv",
                    mime="text/csv",
                    key="download_speaker_statistics",
                )

            except Exception as exc:
                st.warning(
                    f"Speaker comparison unavailable: {exc}"
                )

            st.divider()

            # -----------------------------------------------
            # DETAILED TIMESTAMPS
            # -----------------------------------------------

            with st.expander(
                "⏱️ View Detailed PyAnnote Timestamps"
            ):

                try:
                    import pandas as pd

                    raw_display_rows = []

                    for row in speaker_rows:
                        raw_display_rows.append({
                            "Speaker": row["speaker_label"],
                            "Start": format_timestamp(row["start"]),
                            "End": format_timestamp(row["end"]),
                            "Duration (seconds)": round(
                                row["end"] - row["start"], 3
                            ),
                        })

                    speaker_df = pd.DataFrame(raw_display_rows)

                    st.dataframe(
                        speaker_df,
                        use_container_width=True,
                        hide_index=True,
                    )

                    st.download_button(
                        "⬇️ Download Raw Speaker Timestamps",
                        data=speaker_df.to_csv(index=False),
                        file_name="speaker_timestamps.csv",
                        mime="text/csv",
                        key="download_raw_timestamps",
                    )

                except Exception as exc:
                    st.warning(
                        f"Could not display speaker table: {exc}"
                    )

        else:

            st.info(
                "No speaker information is available. "
                "Enable Speaker Diarization before analyzing audio."
            )

            if data.get("diarization_error"):
                st.error(
                    "Diarization error: "
                    + str(data["diarization_error"])
                )

            st.markdown(
                """
                **To enable speaker identification:**

                1. Open Settings in the sidebar.
                2. Enable Speaker Diarization.
                3. Upload conversation audio.
                4. Click Analyze Audio.
                """
            )

    # ========================================================
    # TAB 4 — ANALYTICS
    # ========================================================

    with tab4:

        try:
            from components.analytics import show_analytics
            show_analytics(data)

        except Exception as exc:
            st.error(
                f"Analytics component error: {exc}"
            )

    # ========================================================
    # TAB 5 — EXPORT
    # ========================================================

    with tab5:

        st.subheader("📥 Export Analysis Report")

        if st.button(
            "Generate Report",
            use_container_width=True,
            key="generate_report_button",
        ):

            try:
                from src.report_generator import create_report

                report = create_report(data)

                if isinstance(report, (str, Path)):

                    report_path = Path(report)

                    if report_path.exists():

                        st.session_state["generated_report"] = (
                            report_path.read_bytes()
                        )

                        st.session_state["report_filename"] = (
                            report_path.name
                        )

                    else:
                        st.error(
                            "Generated report file was not found."
                        )

                elif isinstance(report, bytes):

                    st.session_state["generated_report"] = report

                    st.session_state["report_filename"] = (
                        "speechflow_report.pdf"
                    )

                else:
                    st.error(
                        "Report generator returned an unsupported format."
                    )

            except Exception as exc:
                st.error(
                    f"Report generation failed: {exc}"
                )
                st.exception(exc)

        if "generated_report" in st.session_state:

            st.download_button(
                "⬇️ Download PDF Report",
                data=st.session_state["generated_report"],
                file_name=st.session_state.get(
                    "report_filename",
                    "speechflow_report.pdf",
                ),
                mime="application/pdf",
                use_container_width=True,
                key="download_pdf_report",
            )

# ============================================================
# FOOTER
# ============================================================

st.divider()

footer_html = """
<div style="
    text-align:center;
    color:#A8B8B0;
    padding:18px;
    font-family:'DM Sans',sans-serif;
">
    <strong style="
        color:#FFB6D9;
        font-family:'Playfair Display',serif;
        font-size:20px;
    ">
        SpeechFlow AI
    </strong>
    <br>
    Multilingual Voice-to-Text Agent
    <br>
    <span style="font-size:12px;">
        Powered by AI and Speech Processing
    </span>
</div>
"""

if hasattr(st, "html"):
    st.html(footer_html)
else:
    st.markdown(
        footer_html,
        unsafe_allow_html=True,
    )
