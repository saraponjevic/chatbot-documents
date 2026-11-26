import os
from functools import cache

import numpy as np
from google import genai
from google.genai import types

GENERATION_MODEL = "gemini-3.5-flash-lite"
EMBEDDING_MODEL = "gemini-embedding-001"
EMBEDDING_DIMENSIONS = 768
EMBEDDING_BATCH_SIZE = 100

OCR_PROMPT = (
    "Transcribe all text on this page exactly as written, keeping the original language and characters. "
    "Separate paragraphs with a blank line. Do not describe images or signatures and do not add anything else."
)


@cache
def get_client() -> genai.Client:
    return genai.Client(api_key=os.environ["GEMINI_API_KEY"])


#OCR
def transcribe_image(png: bytes) -> str:
    response = get_client().models.generate_content(
        model=GENERATION_MODEL,
        contents=[types.Part.from_bytes(data=png, mime_type="image/png"), OCR_PROMPT],
    )
    return response.text or ""


def embed(texts: list[str], task_type: str) -> np.ndarray:
    vectors = []
    for start in range(0, len(texts), EMBEDDING_BATCH_SIZE):
        result = get_client().models.embed_content(
            model=EMBEDDING_MODEL,
            contents=texts[start:start + EMBEDDING_BATCH_SIZE],
            config=types.EmbedContentConfig(task_type=task_type, output_dimensionality=EMBEDDING_DIMENSIONS),
        )
        vectors.extend(e.values for e in result.embeddings)
    vectors = np.array(vectors)
    return vectors / np.linalg.norm(vectors, axis=1, keepdims=True)