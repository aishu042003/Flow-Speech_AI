def assign_speaker_labels(speaker_rows):

    speaker_map = {}

    formatted_rows = []

    for row in speaker_rows:

        speaker_id = row.get(
            "speaker",
            "Unknown"
        )

        if speaker_id not in speaker_map:

            speaker_map[speaker_id] = (
                f"Speaker {len(speaker_map) + 1}"
            )

        formatted_rows.append({

            "start": float(row["start"]),

            "end": float(row["end"]),

            "speaker": speaker_id,

            "speaker_label": speaker_map[speaker_id]

        })

    return formatted_rows