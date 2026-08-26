"""Retrieval katmanı.

Kullanıcı sorgusunu embed eder, SQLite'taki tüm chunk embedding'leriyle
cosine similarity hesaplar ve en alakalı top-K chunk'ı döndürür.
Küçük veri setleri için brute-force yaklaşımı yeterlidir.
"""

import json
import math
import sqlite3

from config import DB_PATH, TOP_K


def cosine_similarity(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(x * x for x in b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


def get_top_chunks(
    query_embedding: list[float], top_k: int = TOP_K, db_path: str = DB_PATH
) -> list[dict]:
    """Sorgu embedding'ine en benzer top_k chunk'ı döndürür.

    Dönen her eleman: {"source": ..., "content": ..., "score": ...}
    """
    conn = sqlite3.connect(db_path)
    rows = conn.execute("SELECT source, content, embedding FROM chunks").fetchall()
    conn.close()

    scored = []
    for source, content, emb_json in rows:
        emb = json.loads(emb_json)
        score = cosine_similarity(query_embedding, emb)
        scored.append({"source": source, "content": content, "score": score})

    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored[:top_k]
