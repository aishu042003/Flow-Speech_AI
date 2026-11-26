
from pathlib import Path
from pydub import AudioSegment


def convert_to_wav(input_path):
    input_path = Path(input_path)

    if not input_path.exists():
        raise FileNotFoundError(input_path)

    output_path = input_path.with_name(
        input_path.stem + "_converted.wav"
    )

    audio = AudioSegment.from_file(str(input_path))
    audio = audio.set_channels(1)
    audio = audio.set_frame_rate(16000)

    audio.export(str(output_path), format="wav")

    return str(output_path)
