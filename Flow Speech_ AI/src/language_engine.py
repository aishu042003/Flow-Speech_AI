from langdetect import detect


def detect_language(text):

    if not text or not text.strip():
        return "Unknown"

    try:

        return detect(text)

    except Exception:

        return "Unknown"


def get_language_name(code):

    languages = {
        "en": "English",
        "ta": "Tamil",
        "hi": "Hindi",
        "ml": "Malayalam",
        "te": "Telugu",
        "kn": "Kannada",
        "bn": "Bengali",
        "fr": "French",
        "de": "German",
        "es": "Spanish"
    }

    return languages.get(code, code)