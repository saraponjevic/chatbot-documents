from pydantic import BaseModel

from citations import verify_citations
from gemini import generate_json

NOT_FOUND_ANSWER = "I could not find the answer to this question in the uploaded documents."

SYSTEM_PROMPT = """You answer questions using only the provided document excerpts.

Rules:
- Use only information from the excerpts. Never use outside knowledge or guess.
- If the excerpts do not contain the answer, set "found" to false.
- Support every fact in the answer with a citation: the excerpt number and a quote copied word for word from that excerpt.
- Keep each quote short: the exact sentence or part of a sentence that proves the fact.
- If documents contradict each other, a later policy update, amendment or annex overrides the earlier document. Give the current rule, mention what it replaced and from when it applies, and cite both documents.
- If the answer combines information from several excerpts, cite each of them.
- Answer in the same language as the question.
- Do not include excerpt numbers or reference markers like [1] in the answer text."""


class ModelCitation(BaseModel):
    excerpt: int    #number -> 1-8
    quote: str


class ModelAnswer(BaseModel):
    found: bool
    answer: str
    citations: list[ModelCitation]



def build_prompt(question: str, chunks: list[dict]) -> str:
    excerpts = "\n\n".join(
        f"[{i}] Document: {c['document']}, page {c['page']}\n{c['text']}"
        for i, c in enumerate(chunks, start=1)
    )
    return f"Excerpts:\n\n{excerpts}\n\nQuestion: {question}"


def answer_question(question: str, chunks: list[dict]) -> dict:
    result = generate_json(SYSTEM_PROMPT, build_prompt(question, chunks), ModelAnswer)
    citations = verify_citations([c.model_dump() for c in result.citations], chunks)

    if not result.found or not citations:
        return {"answer": NOT_FOUND_ANSWER, "citations": []}
    return {"answer": result.answer, "citations": citations}