import re
from collections import Counter
from pathlib import Path

import docx
import pymupdf
from gemini import transcribe_image

MIN_TEXT_CHARS = 20

MARGIN_RATIO = 0.1
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def clean(text: str) -> str:
    return " ".join(text.split())


#read the document, split it into sections
#determine for each section whether it is on the edge or not
def read_page_blocks(page) -> list[dict]:
    height = page.rect.height
    blocks = []
    for x0, y0, x1, y1, text, _, block_type in page.get_text("blocks", sort=True):
        if block_type == 0 and text.strip():
            in_margin = y1 < height * MARGIN_RATIO or y0 > height * (1 - MARGIN_RATIO)
            blocks.append({"text": clean(text), "in_margin": in_margin})

    if sum(len(b["text"]) for b in blocks) < MIN_TEXT_CHARS:
        return [{"text": t, "in_margin": False} for t in ocr_page(page)]
    return blocks


#remove header/footer content while keeping all remaining text
def remove_headers_and_footers(pages: list[list[dict]]) -> list[list[str]]:
    def pattern(text: str) -> str:
        return re.sub(r"\d+", "#", text)  # Page1 -> Page#

    counts = {}
    for page in pages:
        for block in page:
            if block["in_margin"]:    #need a block that is on the edge
                key = pattern(block["text"])
                if key in counts:
                    counts[key] = counts[key] + 1
                else:
                    counts[key] = 1

    result = []    #put the pages that have been cleaned here
    for page in pages:
        clean_page = []
        for block in page:
            is_on_edge = block["in_margin"]     #is the card on the edge?
            is_repeated = counts.get(pattern(block["text"]), 0) > 1  #is it repeated?
            if is_on_edge and is_repeated:      #if the card is on the edge and repeats, it is a header/footer
                continue
            clean_page.append(block["text"])
        result.append(clean_page)

    return result



#extract text from each PDF page, excluding headers and footers
def read_pdf(path: Path) -> list[list[str]]:
    with pymupdf.open(path) as doc:
        pages = [read_page_blocks(page) for page in doc]
    return remove_headers_and_footers(pages)



#tells you if this DOCX tag starts a new page
def is_page_break(node, use_rendered: bool) -> bool:
    if use_rendered:
        return node.tag == W + "lastRenderedPageBreak"
    return node.tag == W + "br" and node.get(W + "type") == "page"



#iterate through paragraphs and tables, collecting their text
#start a new page whenever a page break is encountered
#return the text grouped by pages
def read_docx(path: Path) -> list[list[str]]:
    body = docx.Document(path).element.body
    use_rendered = any(True for _ in body.iter(W + "lastRenderedPageBreak"))
        # true - Word
        # false - Google Docs
    pages = [[]]

    for element in body.iterchildren():   #paragraph or a table?
        if element.tag == W + "p":    #paragraph?
            text = ""
            for node in element.iter(): #iterate through all elements within the paragraph
                if node.tag == W + "t":
                    text += node.text or ""
                elif is_page_break(node, use_rendered):     #if this is not text, check whether it is a page break
                    if clean(text):
                        pages[-1].append(clean(text))
                    text = ""
                    pages.append([])
            if clean(text):      #if anything remains, add it to the current page
                pages[-1].append(clean(text))
        elif element.tag == W + "tbl":    #table?
            rows = []
            for row in element.iter(W + "tr"):
                cells = []
                for cell in row.iter(W + "tc"):
                    cell_text = ""
                    for t in cell.iter(W + "t"):
                        cell_text += t.text or ""
                    cells.append(clean(cell_text))
                rows.append(" | ".join(cells))    #join cells with " | " and add them as a single row
            pages[-1].append("\n".join(rows))

    return pages


def extract_pages(path: Path) -> list[list[str]]:
    if path.suffix.lower() == ".docx":
        return read_docx(path)
    return read_pdf(path)



#process a scanned PDF page
def ocr_page(page) -> list[str]:
    png = page.get_pixmap(dpi=200).tobytes("png")  #render the page as an image
    text = transcribe_image(png)  #send to Gemini
    return [clean(p) for p in text.split("\n\n") if p.strip()]    #split the text into paragraphs