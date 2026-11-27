import re
from difflib import SequenceMatcher

MIN_QUOTE_SIMILARITY = 0.9    # check citation similarity with the original text
WORD = re.compile(r"\w+")

#verify each citation


#remove extra spaces and newlines
def normalize(text: str) -> str:
    return " ".join(text.split())


# check if this quote appears anywhere in the text
# if it does, return it exactly as written
def find_quote(quote: str, text: str, exact: bool) -> str | None:
    words = list(WORD.finditer(text))
    target = [w.lower() for w in WORD.findall(quote)]   #quote-> words
    size = len(target)
    if not target or len(words) < size:
        return None

    best_score, best_span = 0.0, None
    for i in range(len(words) - size + 1):
        window = [m.group().lower() for m in words[i:i + size]]
        score = 1.0 if window == target else SequenceMatcher(None, target, window).ratio()
        #if all words match exactly, the score is 1.0
        #otherwise, compare how many words match and if they appear in the same order
        
        if score > best_score:
            best_score, best_span = score, (words[i].start(), words[i + size - 1].end())

    threshold = 1.0 if exact else MIN_QUOTE_SIMILARITY
    if best_score < threshold:
        return None
    found = normalize(text[best_span[0]:best_span[1]])     #extract the original text from the best matching part of the document
    if re.findall(r"\d+", found) != re.findall(r"\d+", quote):     #verify numbers
        return None
    return found


# find each Gemini quote in the original text and return the document, page, and exact quote
def verify_citations(citations: list[dict], chunks: list[dict]) -> list[dict]:
    verified = []
    for citation in citations:
        index = citation["excerpt"] - 1
        cited = [chunks[index]] if 0 <= index < len(chunks) else []
        candidates = cited + [c for c in chunks if c not in cited]

        for exact in (True, False):
            match = next(
                ((chunk, quote) for chunk in candidates
                 if (quote := find_quote(citation["quote"], chunk["text"], exact))),
                None,
            )
            if match:
                chunk, quote = match
                entry = {"document": chunk["document"], "page": chunk["page"], "quote": quote}
                if entry not in verified:
                    verified.append(entry)
                break
    return verified