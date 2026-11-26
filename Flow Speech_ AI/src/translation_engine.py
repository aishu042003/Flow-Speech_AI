
import os
import re
from pathlib import Path

from dotenv import load_dotenv
from sarvamai import SarvamAI


# ==========================================================
# SPEECHFLOW AI - SARVAM ONLY TRANSLATION ENGINE
# Provider:
# 1. Sarvam AI - 23 supported Indian languages
# 2. Local Tamil transliteration - Formal Tanglish
# ==========================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

SARVAM_MODEL = "sarvam-translate:v1"
MAX_CHUNK_LENGTH = 1800

SARVAM_API_KEY = os.getenv("SARVAM_API_KEY")

_sarvam_client = None

TANGLISH = "Tanglish"


# ==========================================================
# SARVAM SUPPORTED LANGUAGES
# ==========================================================

SARVAM_LANGUAGES = {
    "en-IN": "English",
    "as-IN": "Assamese",
    "bn-IN": "Bengali",
    "brx-IN": "Bodo",
    "doi-IN": "Dogri",
    "gu-IN": "Gujarati",
    "hi-IN": "Hindi",
    "kn-IN": "Kannada",
    "ks-IN": "Kashmiri",
    "kok-IN": "Konkani",
    "mai-IN": "Maithili",
    "ml-IN": "Malayalam",
    "mni-IN": "Manipuri",
    "mr-IN": "Marathi",
    "ne-IN": "Nepali",
    "od-IN": "Odia",
    "pa-IN": "Punjabi",
    "sa-IN": "Sanskrit",
    "sat-IN": "Santali",
    "sd-IN": "Sindhi",
    "ta-IN": "Tamil",
    "te-IN": "Telugu",
    "ur-IN": "Urdu",
}

SUPPORTED_LANGUAGES = SARVAM_LANGUAGES.copy()


# ==========================================================
# LANGUAGE ALIASES
# ==========================================================

LANGUAGE_ALIASES = {}

for code, name in SARVAM_LANGUAGES.items():
    LANGUAGE_ALIASES[name.lower()] = code
    LANGUAGE_ALIASES[code.lower()] = code

LANGUAGE_ALIASES.update({
    "english": "en-IN",
    "en": "en-IN",

    "tamil": "ta-IN",
    "ta": "ta-IN",

    "hindi": "hi-IN",
    "hi": "hi-IN",

    "bengali": "bn-IN",
    "bangla": "bn-IN",
    "bn": "bn-IN",

    "malayalam": "ml-IN",
    "ml": "ml-IN",

    "telugu": "te-IN",
    "te": "te-IN",

    "kannada": "kn-IN",
    "kn": "kn-IN",

    "marathi": "mr-IN",
    "mr": "mr-IN",

    "gujarati": "gu-IN",
    "gu": "gu-IN",

    "punjabi": "pa-IN",
    "pa": "pa-IN",

    "odia": "od-IN",
    "oriya": "od-IN",
    "or": "od-IN",

    "urdu": "ur-IN",
    "ur": "ur-IN",

    "assamese": "as-IN",
    "as": "as-IN",

    "nepali": "ne-IN",
    "sanskrit": "sa-IN",
    "sindhi": "sd-IN",
    "kashmiri": "ks-IN",
    "konkani": "kok-IN",
    "bodo": "brx-IN",
    "dogri": "doi-IN",
    "maithili": "mai-IN",
    "manipuri": "mni-IN",
    "santali": "sat-IN",

    "tanglish": TANGLISH.lower(),
})


# ==========================================================
# PUBLIC LANGUAGE FUNCTIONS
# ==========================================================

def get_supported_languages():
    """Return Sarvam-supported languages as {code: name}."""
    return SUPPORTED_LANGUAGES.copy()


def get_supported_language_names():
    """Return supported language names including Tanglish."""
    return list(SUPPORTED_LANGUAGES.values()) + [TANGLISH]


def get_language_code(language):
    """Resolve a language name or code."""

    if not language:
        raise ValueError("Please select a language.")

    value = str(language).strip()
    normalized = value.lower()

    if normalized in (
        "auto",
        "automatic",
        "detect",
        "auto detect",
    ):
        return None

    if normalized in LANGUAGE_ALIASES:
        return LANGUAGE_ALIASES[normalized]

    if value in SUPPORTED_LANGUAGES:
        return value

    raise ValueError(
        f"Unsupported language: {language}. "
        "Please select one of the 23 Sarvam-supported languages."
    )


def normalize_source_language(language):
    """Normalize the selected source language."""

    if not language:
        return None

    return get_language_code(language)


# ==========================================================
# SARVAM CLIENT
# ==========================================================

def get_sarvam_client():
    global _sarvam_client

    if not SARVAM_API_KEY:
        raise RuntimeError(
            "SARVAM_API_KEY is missing from your .env file. "
            "Please add your Sarvam API key."
        )

    if _sarvam_client is None:
        _sarvam_client = SarvamAI(
            api_subscription_key=SARVAM_API_KEY
        )

    return _sarvam_client


# ==========================================================
# SOURCE LANGUAGE DETECTION
# ==========================================================

def detect_source_language(text):
    """
    Detect supported Indian languages from their scripts.
    For Roman-script text, use langdetect if installed.
    """

    if not text or not str(text).strip():
        return None

    script_checks = [
        (r"[\u0B80-\u0BFF]", "ta-IN"),   # Tamil
        (r"[\u0980-\u09FF]", "bn-IN"),   # Bengali
        (r"[\u0C00-\u0C7F]", "te-IN"),   # Telugu
        (r"[\u0C80-\u0CFF]", "kn-IN"),   # Kannada
        (r"[\u0D00-\u0D7F]", "ml-IN"),   # Malayalam
        (r"[\u0A00-\u0A7F]", "pa-IN"),   # Punjabi
        (r"[\u0A80-\u0AFF]", "gu-IN"),   # Gujarati
        (r"[\u0B00-\u0B7F]", "od-IN"),   # Odia
        (r"[\u0600-\u06FF]", "ur-IN"),   # Urdu
        (r"[\u0900-\u097F]", "hi-IN"),   # Devanagari
    ]

    for pattern, code in script_checks:
        if re.search(pattern, text):
            return code

    try:
        from langdetect import detect

        detected = detect(text)

        detected_aliases = {
            "en": "en-IN",
            "ta": "ta-IN",
            "hi": "hi-IN",
            "bn": "bn-IN",
            "gu": "gu-IN",
            "kn": "kn-IN",
            "ml": "ml-IN",
            "mr": "mr-IN",
            "ne": "ne-IN",
            "or": "od-IN",
            "pa": "pa-IN",
            "te": "te-IN",
            "ur": "ur-IN",
            "as": "as-IN",
        }

        return detected_aliases.get(detected)

    except Exception:
        return None


# ==========================================================
# TEXT CHUNKING
# ==========================================================

def split_text(text, max_length=MAX_CHUNK_LENGTH):
    """Split long text into manageable chunks."""

    text = str(text).strip()

    if not text:
        return []

    if len(text) <= max_length:
        return [text]

    chunks = []
    remaining = text

    while len(remaining) > max_length:
        split_at = remaining.rfind(" ", 0, max_length)

        if split_at <= 0:
            split_at = max_length

        chunks.append(
            remaining[:split_at].strip()
        )

        remaining = remaining[split_at:].strip()

    if remaining:
        chunks.append(remaining)

    return chunks


# ==========================================================
# SARVAM TRANSLATION
# ==========================================================

def sarvam_translate_chunk(
    text,
    source_language,
    target_language,
):
    """Translate one text chunk using Sarvam AI."""

    client = get_sarvam_client()

    try:
        response = client.text.translate(
            input=text,
            source_language_code=source_language,
            target_language_code=target_language,
            model=SARVAM_MODEL,
        )

        if isinstance(response, dict):
            translated = response.get("translated_text")
        else:
            translated = getattr(
                response,
                "translated_text",
                None
            )

        if not translated:
            raise RuntimeError(
                "Sarvam returned an empty translation."
            )

        return str(translated).strip()

    except Exception as error:
        raise RuntimeError(
            f"Sarvam translation failed: {error}"
        ) from error


def translate_with_sarvam(
    text,
    source_language,
    target_language,
):
    """Translate complete text using Sarvam AI."""

    chunks = split_text(text)
    results = []

    for chunk in chunks:
        translated = sarvam_translate_chunk(
            chunk,
            source_language,
            target_language,
        )
        results.append(translated)

    return "\n".join(results)


# ==========================================================
# FORMAL TAMIL TO TANGLISH
# ==========================================================

INDEPENDENT_VOWELS = {
    "அ": "a",
    "ஆ": "aa",
    "இ": "i",
    "ஈ": "ee",
    "உ": "u",
    "ஊ": "oo",
    "எ": "e",
    "ஏ": "ae",
    "ஐ": "ai",
    "ஒ": "o",
    "ஓ": "oa",
    "ஔ": "au",
}

VOWEL_SIGNS = {
    "ா": "aa",
    "ி": "i",
    "ீ": "ee",
    "ு": "u",
    "ூ": "oo",
    "ெ": "e",
    "ே": "ae",
    "ை": "ai",
    "ொ": "o",
    "ோ": "oa",
    "ௌ": "au",
}

CONSONANTS = {
    "க": "k",
    "ங": "ng",
    "ச": "ch",
    "ஞ": "nj",
    "ட": "d",
    "ண": "n",
    "த": "th",
    "ந": "n",
    "ப": "p",
    "ம": "m",
    "ய": "y",
    "ர": "r",
    "ல": "l",
    "வ": "v",
    "ழ": "zh",
    "ள": "l",
    "ற": "r",
    "ன": "n",
    "ஜ": "j",
    "ஷ": "sh",
    "ஸ": "s",
    "ஹ": "h",
}

TAMIL_WORD_OVERRIDES = {
    "வணக்கம்": "Vanakkam",
    "எப்படி": "eppadi",
    "இருக்கிறீர்கள்": "irukkireergal",
    "நன்றி": "nandri",
    "மிக்க": "mikka",
    "நல்ல": "nalla",
    "வாழ்த்துக்கள்": "vaazhthukkal",
    "வாழ்க": "vaazhga",
    "இன்று": "indru",
    "நாளை": "naalai",
    "காலை": "kaalai",
    "மாலை": "maalai",
    "உங்கள்": "ungal",
    "பெயர்": "peyar",
    "என்ன": "enna",
    "சரி": "sari",
    "ஆம்": "aam",
    "இல்லை": "illai",
}


def transliterate_tamil_word(word):
    """Convert a Tamil word into Latin-script Tanglish."""

    if word in TAMIL_WORD_OVERRIDES:
        return TAMIL_WORD_OVERRIDES[word]

    result = []
    i = 0

    while i < len(word):
        char = word[i]

        if char in INDEPENDENT_VOWELS:
            result.append(INDEPENDENT_VOWELS[char])
            i += 1
            continue

        if char in CONSONANTS:
            consonant = CONSONANTS[char]
            i += 1

            if i < len(word) and word[i] == "்":
                result.append(consonant)
                i += 1
                continue

            if i < len(word) and word[i] in VOWEL_SIGNS:
                result.append(
                    consonant + VOWEL_SIGNS[word[i]]
                )
                i += 1
                continue

            result.append(consonant + "a")
            continue

        result.append(char)
        i += 1

    return "".join(result)


def convert_to_tanglish(text, source_language=None):
    """Convert Tamil-script text into Tanglish."""

    if not text or not str(text).strip():
        return ""

    source_code = normalize_source_language(source_language)

    if source_code is None:
        source_code = detect_source_language(text)

    if source_code != "ta-IN":
        raise ValueError(
            "Tanglish is available only for Tamil source text."
        )

    parts = re.findall(
        r"[\u0B80-\u0BFF]+|[^\u0B80-\u0BFF]+",
        str(text),
    )

    output = []

    for part in parts:
        if re.fullmatch(r"[\u0B80-\u0BFF]+", part):
            output.append(
                transliterate_tamil_word(part)
            )
        else:
            output.append(part)

    result = "".join(output)

    return re.sub(
        r"(^|[.!?]\s+)([a-z])",
        lambda match: (
            match.group(1) + match.group(2).upper()
        ),
        result,
    )


def convert_tamil_to_tanglish(text):
    """Backward-compatible Tamil-to-Tanglish function."""
    return convert_to_tanglish(text, "ta-IN")


# ==========================================================
# MAIN TRANSLATION FUNCTION
# ==========================================================

def translate_text(
    text,
    target_language,
    source_language=None,
):
    """
    Translate using Sarvam AI only.

    Supported:
        23 Sarvam languages
        Tamil script -> Tanglish

    No Google Cloud or Google API key required.
    """

    if not text or not str(text).strip():
        return ""

    target_code = get_language_code(target_language)

    # Tanglish is local Tamil transliteration.
    if target_code == TANGLISH.lower():
        return convert_to_tanglish(
            text,
            source_language,
        )

    source_code = normalize_source_language(
        source_language
    )

    if source_code is None:
        source_code = detect_source_language(text)

    if source_code is None:
        raise ValueError(
            "Could not detect the source language. "
            "Please select the source language manually."
        )

    if source_code == target_code:
        return str(text).strip()

    if (
        source_code not in SARVAM_LANGUAGES
        or target_code not in SARVAM_LANGUAGES
    ):
        raise ValueError(
            "This language combination is not supported "
            "by the Sarvam-only translation setup."
        )

    return translate_with_sarvam(
        text,
        source_code,
        target_code,
    )


# ==========================================================
# BATCH TRANSLATION
# ==========================================================

def translate_batch(
    texts,
    target_language,
    source_language=None,
):
    """Translate multiple text entries."""

    results = []

    for text in texts:
        try:
            results.append(
                translate_text(
                    text,
                    target_language,
                    source_language,
                )
            )

        except Exception as error:
            results.append(
                f"Translation failed: {error}"
            )

    return results


# ==========================================================
# PROVIDER INFORMATION
# ==========================================================

def get_translation_provider(
    target_language,
    source_language=None,
):
    """Return the provider selected for a language pair."""

    target_code = get_language_code(target_language)

    if target_code == TANGLISH.lower():
        return "Local Tamil Transliteration"

    return "Sarvam AI"
