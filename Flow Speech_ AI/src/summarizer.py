import re
from collections import Counter


def summarize_text(text, max_sentences=5):

    if not text or not text.strip():
        return ""

    sentences = re.split(
        r"(?<=[.!?])\s+",
        text.strip()
    )

    sentences = [
        sentence.strip()
        for sentence in sentences
        if sentence.strip()
    ]

    if len(sentences) <= max_sentences:
        return " ".join(sentences)

    stop_words = {
        "the", "a", "an", "and", "or",
        "is", "are", "was", "were",
        "to", "of", "in", "on", "for",
        "with", "this", "that", "it"
    }

    words = re.findall(
        r"\b[\w']+\b",
        text.lower()
    )

    frequencies = Counter(
        word for word in words
        if word not in stop_words
    )

    scored = []

    for index, sentence in enumerate(sentences):

        tokens = re.findall(
            r"\b[\w']+\b",
            sentence.lower()
        )

        score = sum(
            frequencies[word]
            for word in tokens
        ) / max(len(tokens), 1)

        scored.append(
            (score, index, sentence)
        )

    selected = sorted(
        scored,
        key=lambda x: x[0],
        reverse=True
    )[:max_sentences]

    selected.sort(
        key=lambda x: x[1]
    )

    return " ".join(
        item[2] for item in selected
    )


def summarize_transcript(text, max_sentences=5):

    return summarize_text(
        text,
        max_sentences
    )