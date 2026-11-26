def format_timestamp(seconds):

    seconds = max(0, int(float(seconds)))

    hours = seconds // 3600

    minutes = (seconds % 3600) // 60

    remaining = seconds % 60

    return (
        f"{hours:02d}:"
        f"{minutes:02d}:"
        f"{remaining:02d}"
    )


def format_speaker_transcript(segments):

    lines = []

    for segment in segments:

        timestamp = format_timestamp(
            segment.get("start", 0)
        )

        speaker = segment.get(
            "speaker",
            segment.get("speaker_label", "Unknown")
        )

        text = segment.get(
            "text",
            ""
        )

        lines.append(
            f"[{timestamp}] {speaker}: {text}"
        )

    return "\n".join(lines)


def format_transcript(
    segments,
    include_timestamps=True,
    include_speakers=True
):

    lines = []

    for segment in segments:

        parts = []

        if include_timestamps:
            parts.append(
                f"[{format_timestamp(segment.get('start', 0))}]"
            )

        if include_speakers:
            parts.append(
                segment.get("speaker", "Unknown")
            )

        parts.append(
            segment.get("text", "")
        )

        lines.append(" ".join(parts))

    return "\n".join(lines)