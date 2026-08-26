"""Local RAG Q&A Assistant — ana uygulama (CLI).

Akış: soru al -> embed et -> SQLite'tan ilgili chunk'ları getir ->
system prompt + bağlam + soru ile lokal LLM'den cevap üret.

Kullanım: python main.py   (önce 'python ingest.py' çalıştırılmış olmalı)
"""

import sys
import time
from pathlib import Path

from config import CHAT_MODEL, DB_PATH, EMBEDDING_MODEL, load_model
from retrieval import get_top_chunks

SYSTEM_PROMPT = (
    "You are a helpful assistant that answers questions using ONLY the "
    "provided context. Rules:\n"
    "1. Base your answer strictly on the context below. Do not use outside "
    "knowledge.\n"
    "2. If the context does not contain the answer, reply exactly: "
    "\"I don't have that information in my documents.\"\n"
    "3. Mention the source document name in your answer, e.g. "
    "(source: filename.txt).\n"
    "4. Keep answers concise and polite."
)


def build_prompt(question: str, chunks: list[dict]) -> str:
    context = "\n\n---\n\n".join(
        f"[source: {c['source']}]\n{c['content']}" for c in chunks
    )
    return f"CONTEXT:\n{context}\n\nQUESTION: {question}"


def main() -> None:
    if not Path(DB_PATH).exists():
        print(f"'{DB_PATH}' bulunamadı. Önce 'python ingest.py' çalıştır.")
        sys.exit(1)

    print("Modeller yükleniyor, ilk çalıştırmada indirme sürebilir...\n")
    embedding_model = load_model(EMBEDDING_MODEL)
    embedding_client = embedding_model.get_embedding_client()

    chat_model = load_model(CHAT_MODEL)
    chat_client = chat_model.get_chat_client()

    print("\nLocal RAG Assistant hazır. Çıkmak için 'exit' yaz.\n")
    try:
        while True:
            question = input("Soru> ").strip()
            if not question:
                continue
            if question.lower() in {"exit", "quit", "q"}:
                break

            start = time.perf_counter()

            # 1. Sorguyu embed et
            resp = embedding_client.generate_embedding(question)
            query_emb = resp.data[0].embedding

            # 2. İlgili chunk'ları getir
            chunks = get_top_chunks(query_emb)
            print(
                "  [retrieval] "
                + ", ".join(f"{c['source']} ({c['score']:.2f})" for c in chunks)
            )

            # 3. LLM'den cevap üret
            response = chat_client.complete_chat(
                [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": build_prompt(question, chunks)},
                ]
            )
            elapsed = time.perf_counter() - start
            print(f"\n{response.choices[0].message.content}\n")
            print(f"  [süre: {elapsed:.1f} sn]\n")
    finally:
        embedding_model.unload()
        chat_model.unload()
        print("Modeller kapatıldı. Görüşürüz!")


if __name__ == "__main__":
    main()
