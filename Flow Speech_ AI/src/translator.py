from .translation_engine import translate_text


class Translator:

    def translate(
        self,
        text,
        target_language="en",
        source_language="auto"
    ):

        return translate_text(
            text,
            target_language,
            source_language
        )


def translate(
    text,
    target_language="en",
    source_language="auto"
):

    return translate_text(
        text,
        target_language,
        source_language
    )