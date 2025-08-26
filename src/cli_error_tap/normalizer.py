from .redaction import strip_ansi

def normalize_stream_text(text: str) -> str:
    return strip_ansi(text or "")
