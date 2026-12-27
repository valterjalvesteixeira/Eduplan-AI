"""Optional illustration generation: image bytes never enter shared filesystem."""
import base64
import os
from pathlib import Path

from dotenv import load_dotenv

def generate_activity_image(theme: str, *, client=None) -> bytes:
    if client is None:
        from openai import OpenAI
        load_dotenv(Path(__file__).resolve().parent.parent / ".env", override=False)
        if not os.getenv("OPENAI_API_KEY"):
            raise ValueError("Missing OPENAI_API_KEY")
        client = OpenAI(timeout=90.0, max_retries=0)
    result = client.images.generate(
        model=os.getenv("EDUPLAN_IMAGE_MODEL", "gpt-image-1-mini"),
        prompt=f"Friendly generic educational illustration about {theme}; no names, identifiable people, or text.",
        size="1024x1024",
    )
    return base64.b64decode(result.data[0].b64_json, validate=True)
