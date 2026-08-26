"""Finance Concepts Assistant — web arayüzü (FastAPI + özel frontend).

Kullanım: python server.py   (önce 'python ingest.py' çalıştırılmış olmalı)
Tarayıcıda: http://127.0.0.1:8000
"""

import time
from pathlib import Path

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

from config import CHAT_MODEL, DB_PATH, DOCS_DIR, EMBEDDING_MODEL, load_model
from main import SYSTEM_PROMPT, build_prompt
from retrieval import get_top_chunks

WEB_DIR = Path(__file__).parent / "web"

app = FastAPI(title="Finance Concepts Assistant")

_clients: dict = {}


@app.on_event("startup")
def startup() -> None:
    print("Modeller yükleniyor, ilk çalıştırmada indirme sürebilir...\n")
    embedding_model = load_model(EMBEDDING_MODEL)
    chat_model = load_model(CHAT_MODEL)
    _clients["embedding"] = embedding_model.get_embedding_client()
    _clients["chat"] = chat_model.get_chat_client()


class AskRequest(BaseModel):
    question: str


@app.get("/")
def index() -> FileResponse:
    return FileResponse(WEB_DIR / "index.html")


@app.get("/api/meta")
def meta() -> dict:
    docs = sorted(Path(DOCS_DIR).glob("*.txt")) + sorted(Path(DOCS_DIR).glob("*.md"))
    return {
        "chat_model": CHAT_MODEL,
        "embedding_model": EMBEDDING_MODEL,
        "db_ready": Path(DB_PATH).exists(),
        "docs": [d.stem.replace("_", " ") for d in docs],
    }


@app.post("/api/ask")
def ask(req: AskRequest) -> dict:
    if not Path(DB_PATH).exists():
        raise HTTPException(
            status_code=503,
            detail=f"'{DB_PATH}' not found. Run 'python ingest.py' first.",
        )
    question = req.question.strip()
    if not question:
        raise HTTPException(status_code=422, detail="Question is empty.")

    start = time.perf_counter()
    resp = _clients["embedding"].generate_embedding(question)
    query_emb = resp.data[0].embedding
    chunks = get_top_chunks(query_emb)
    response = _clients["chat"].complete_chat(
        [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": build_prompt(question, chunks)},
        ]
    )
    elapsed = time.perf_counter() - start

    return {
        "answer": response.choices[0].message.content,
        "sources": [
            {
                "name": c["source"].replace(".txt", "").replace(".md", "").replace("_", " "),
                "score": round(c["score"], 2),
            }
            for c in chunks
        ],
        "elapsed": round(elapsed, 1),
    }


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
