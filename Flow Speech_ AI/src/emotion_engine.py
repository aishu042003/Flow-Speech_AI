import re
from collections import Counter


def analyze_emotion(transcript):

    if not transcript or not transcript.strip():

        return {
            "status": "unavailable",
            "label": "Not determined",
            "confidence": 0.0
        }

    words = re.findall(
        r"\b[\w']+\b",
        transcript.lower()
    )

    positive_words = {
        "happy", "good", "great", "excellent",
        "wonderful", "love", "thank", "thanks",
        "success", "beautiful", "excited"
    }

    negative_words = {
        "sad", "bad", "angry", "hate",
        "problem", "difficult", "sorry",
        "pain", "worried", "fear", "upset"
    }

    positive_count = sum(
        word in positive_words for word in words
    )

    negative_count = sum(
        word in negative_words for word in words
    )

    return {
        "status": "experimental_text_cues",
        "label": "Not determined",
        "positive_word_count": positive_count,
        "negative_word_count": negative_count,
        "word_count": len(words),
        "note": (
            "These are simple vocabulary counts, "
            "not a validated emotion assessment."
        )
    }