MAX_CHUNK_CHARS = 1500
OVERLAP_CHARS = 200


def chunk_pages(document: str, pages: list[list[str]]) -> list[dict]:
    chunks = []

    def add_chunk(page_number: int, blocks: list[str]):
        chunks.append({
            "id": f"{document}::{len(chunks)}",
            "document": document,
            "page": page_number,
            "text": "\n".join(blocks),
        })

    for page_number, blocks in enumerate(pages, start=1):
        current = []    #collect paragraphs for the current section
        for block in blocks:
            if current and len("\n".join(current + [block])) > MAX_CHUNK_CHARS:
                add_chunk(page_number, current)
                current = current[-1:] if len(current[-1]) <= OVERLAP_CHARS else []
            current.append(block)
        if current:
            add_chunk(page_number, current)

    return chunks