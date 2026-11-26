
import streamlit as st

# ==========================================
# SPEECHFLOW AI - MULTILINGUAL ROMANIZATION
# ==========================================

SUPPORTED_LANGUAGES = {
    "ta": "Tamil",
    "hi": "Hindi",
    "te": "Telugu",
    "ml": "Malayalam",
    "kn": "Kannada"
}


def to_romanized(text, language="ta"):
    """
    Convert supported Indian-language text
    into Roman script.
    """

    if not text:
        return ""

    text = str(text).strip()

    if not text:
        return ""

    language = str(language).lower()

    if language not in SUPPORTED_LANGUAGES:
        return text

    try:
        from indic_transliteration import sanscript
        from indic_transliteration.sanscript import transliterate

        script_map = {
            "ta": sanscript.TAMIL,
            "hi": sanscript.DEVANAGARI,
            "te": sanscript.TELUGU,
            "ml": sanscript.MALAYALAM,
            "kn": sanscript.KANNADA
        }

        source_script = script_map.get(language)

        return transliterate(
            text,
            source_script,
            sanscript.ITRANS
        )

    except ImportError:
        raise ImportError(
            "Install indic-transliteration to enable romanization."
        )

    except Exception as error:
        raise RuntimeError(
            f"Romanization failed: {error}"
        )


def to_tanglish(text, language="ta"):
    """
    Compatibility alias for Tamil romanization.
    """

    return to_romanized(text, language)
