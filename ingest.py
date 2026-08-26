"""Data ingestion pipeline.

docs/ klasöründeki .txt ve .md dosyalarını okur, paragraf bazlı
chunk'lara böler, her chunk için embedding üretir ve hepsini
SQLite veritabanına kaydeder.

Kullanım: python ingest.py
"""

import json
import sqlite3
from pathlib import Path

from config import DB_PATH, DOCS_DIR, EMBEDDING_MODEL, load_model


def chunk_text(text: str, min_len: int = 200, max_len: int = 1200) -> list[str]:
    """Metni paragraf sınırlarından chunk'lara böler.

    Çok kısa paragrafları birleştirir (min_len), çok uzayınca keser (max_len).
    """
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks, current = [], ""
    for para in paragraphs:
        if current and len(current) + len(para) > max_len:
            chunks.append(current.strip())
            current = para
        else:
            current = f"{current}\n\n{para}" if current else para
            if len(current) >= min_len:
                chunks.append(current.strip())
                current = ""
    if current.strip():
        chunks.append(current.strip())
    return chunks


def create_db(db_path: str = DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS chunks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source TEXT NOT NULL,
            content TEXT NOT NULL,
            embedding TEXT NOT NULL  -- JSON-serialize edilmiş float listesi
        )
        """
    )
    conn.commit()
    return conn


def ingest() -> None:
    docs_dir = Path(DOCS_DIR)
    files = sorted(
        list(docs_dir.glob("*.txt")) + list(docs_dir.glob("*.md"))
    )
    if not files:
        print(f"'{DOCS_DIR}/' klasöründe .txt veya .md dosyası bulunamadı.")
        return

    # 1. Dokümanları oku ve chunk'la
    all_chunks: list[tuple[str, str]] = []  # (source, content)
    for f in files:
        text = f.read_text(encoding="utf-8")
        for chunk in chunk_text(text):
            all_chunks.append((f.name, chunk))
    print(f"{len(files)} doküman -> {len(all_chunks)} chunk üretildi.")

    # 2. Embedding modelini yükle ve toplu embedding üret
    model = load_model(EMBEDDING_MODEL)
    client = model.get_embedding_client()
    texts = [content for _, content in all_chunks]
    response = client.generate_embeddings(texts)
    embeddings = [item.embedding for item in response.data]
    model.unload()

    # 3. SQLite'a yaz (önce eski kayıtları temizle — yeniden çalıştırılabilir)
    conn = create_db()
    conn.execute("DELETE FROM chunks")
    conn.executemany(
        "INSERT INTO chunks (source, content, embedding) VALUES (?, ?, ?)",
        [
            (source, content, json.dumps(emb))
            for (source, content), emb in zip(all_chunks, embeddings)
        ],
    )
    conn.commit()

    count = conn.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]
    conn.close()
    print(f"Tamamlandı: {count} chunk '{DB_PATH}' veritabanına kaydedildi.")


if __name__ == "__main__":
    ingest()
