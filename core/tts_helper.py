"""
Text-to-Speech (TTS) audio generator for UtilityGuard AI.
Generates spoken audio in Tamil ('ta') and English ('en') for accessibility.
"""
import io
import re
from typing import Optional


def clean_markdown_for_speech(text: str) -> str:
    """Strips markdown links, headers, and stars for natural speech pronunciation."""
    cleaned = re.sub(r"#+\s*", "", text)
    cleaned = re.sub(r"\*\*([^*]+)\*\*", r"\1", cleaned)
    cleaned = re.sub(r"\*([^*]+)\*", r"\1", cleaned)
    cleaned = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", cleaned)
    cleaned = re.sub(r"[-*]\s+", "", cleaned)
    return cleaned.strip()


def generate_audio_bytes(text: str, lang: str = "en") -> Optional[bytes]:
    """
    Generates MP3 audio bytes using gTTS.
    lang can be 'ta' for Tamil or 'en' for English.
    Returns bytes or None on failure.
    """
    try:
        from gtts import gTTS
        cleaned_text = clean_markdown_for_speech(text)
        if not cleaned_text:
            return None
        
        # Limit length to first 400 chars for responsive audio generation
        truncated = cleaned_text[:400]
        
        tts = gTTS(text=truncated, lang=lang, slow=False)
        fp = io.BytesIO()
        tts.write_to_fp(fp)
        fp.seek(0)
        return fp.read()
    except Exception as e:
        print(f"TTS generation error: {e}")
        return None
