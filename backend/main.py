import shutil
from pathlib import Path

from fastapi import FastAPI, HTTPException, UploadFile

from chunking import chunk_pages
from parsing import extract_pages
from dotenv import load_dotenv

from pydantic import BaseModel
from search import DocumentIndex
from answering import answer_question



load_dotenv()

DATA_DIR = Path(__file__).parent / "data"
UPLOAD_DIR = DATA_DIR / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
SUPPORTED_TYPES = {".pdf", ".docx"}


app = FastAPI()
index = DocumentIndex(DATA_DIR / "index.json")


class Question(BaseModel):
    question: str

@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/documents")
def list_documents():
    return index.documents()


@app.post("/documents")
def upload_documents(files: list[UploadFile]):
    for file in files:
        if Path(file.filename).suffix.lower() not in SUPPORTED_TYPES:
            raise HTTPException(400, f"Unsupported file type: {file.filename}")

    results = []
    for file in files:
        path = UPLOAD_DIR / file.filename
        with path.open("wb") as f:
            shutil.copyfileobj(file.file, f)

        pages = extract_pages(path)
        document_chunks = chunk_pages(file.filename, pages)
        index.add(file.filename, document_chunks)
       

        results.append({
            "document": file.filename,
            "pages": len(pages),
            "chunks": len(document_chunks),
        })
    return results



@app.post("/ask")
def ask(body: Question):
    if not index.documents():
        raise HTTPException(400, "Upload documents before asking questions.")
    return answer_question(body.question, index.search(body.question))
