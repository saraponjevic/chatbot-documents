import shutil
from pathlib import Path

from fastapi import FastAPI, HTTPException, UploadFile

from chunking import chunk_pages
from parsing import extract_pages
from dotenv import load_dotenv

load_dotenv()

UPLOAD_DIR = Path(__file__).parent / "data" / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
SUPPORTED_TYPES = {".pdf", ".docx"}


app = FastAPI()
chunks: list[dict] = []



@app.get("/health")
def health():
    return {"status": "ok"}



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
        chunks[:] = [c for c in chunks if c["document"] != file.filename] + document_chunks

        results.append({
            "document": file.filename,
            "pages": len(pages),
            "chunks": document_chunks,
        })
    return results


