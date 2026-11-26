import re
from collections import Counter


def analyze_conversation(transcript):

    if not transcript or not transcript.strip():
        return {
            "word_count": 0,
            "sentence_count": 0,
            "character_count": 0,
            "average_sentence_length": 0,
            "most_common_words": []
        }

    words = re.findall(
        r"\b[\w']+\b",
        transcript.lower()
    )

    sentences = re.split(
        r"[.!?]+",
        transcript
    )

    sentences = [
        s.strip() for s in sentences if s.strip()
    ]

    stop_words = {
        "the", "a", "an", "is", "are",
        "was", "were", "and", "or",
        "to", "of", "in", "on", "for"
    }

    keywords = [
        word for word in words
        if word not in stop_words
    ]

    common_words = Counter(
        keywords
    ).most_common(10)

    average_length = (
        round(len(words) / len(sentences), 2)
        if sentences else 0
    )

    return {

        "word_count": len(words),

        "sentence_count": len(sentences),

        "character_count": len(transcript),

        "average_sentence_length": average_length,

        "most_common_words": common_words

    }