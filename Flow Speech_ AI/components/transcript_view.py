
import streamlit as st


def extract_text(value):
    """Convert transcript data into readable text."""

    if value is None:
        return ""

    if isinstance(value, str):
        return value.strip()

    if isinstance(value, dict):

        for key in (
            "text",
            "transcript",
            "content",
            "recognized_text"
        ):
            if key in value:
                result = extract_text(value[key])

                if result:
                    return result

        if "segments" in value:
            return extract_text(value["segments"])

        return ""

    if isinstance(value, list):

        results = []

        for item in value:
            result = extract_text(item)

            if result:
                results.append(result)

        return "\n".join(results)

    return str(value)


def show_transcript(data):

    st.subheader("📝 Recognized Speech")

    # --------------------------------
    # EXTRACT TRANSCRIPT DATA
    # --------------------------------

    if isinstance(data, dict):

        text = extract_text(
            data.get("transcript", data)
        )

        segments = data.get("segments", [])

    else:

        text = extract_text(data)
        segments = []

    # --------------------------------
    # DISPLAY TRANSCRIPT
    # --------------------------------

    if text:

        st.text_area(
            "Recognized Transcript",
            value=text,
            height=250,
            key="recognized_transcript_view"
        )

        # Word count
        st.metric(
            "Word Count",
            len(text.split())
        )

        # Download transcript
        st.download_button(
            label="⬇️ Download Transcript",
            data=text,
            file_name="speechflow_transcript.txt",
            mime="text/plain",
            key="speechflow_transcript_download"
        )

    else:

        st.warning(
            "No recognized speech is available."
        )

    # --------------------------------
    # TIMESTAMPED TRANSCRIPT
    # --------------------------------

    if isinstance(segments, list) and segments:

        st.divider()

        st.subheader("⏱️ Timestamped Speech")

        for index, segment in enumerate(segments):

            if not isinstance(segment, dict):
                continue

            segment_text = extract_text(segment)

            if segment_text:

                start = float(segment.get("start", 0))
                end = float(segment.get("end", 0))

                with st.container(border=True):

                    st.caption(
                        f"{start:.2f}s – {end:.2f}s"
                    )

                    st.write(segment_text)

    # --------------------------------
    # EMPTY STATE
    # --------------------------------

    elif not text:

        st.info(
            "Upload an audio file and analyze it "
            "to display your transcript here."
        )
