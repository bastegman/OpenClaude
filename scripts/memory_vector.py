#!/usr/bin/env python3
"""OpenClaude 3.0 — Memory search index (BM25 + SQLite).

Indexes all markdown files in memory/ with BM25 ranking.
Zero external dependencies beyond numpy (already installed).
Upgrade path: swap _score_bm25 for embeddings when Python 3.14 gets ChromaDB wheels.

Usage:
    python3 scripts/memory_vector.py --index
    python3 scripts/memory_vector.py --search "open questions on project X"
    python3 scripts/memory_vector.py --search "query" --n 8
"""
import argparse
import json
import math
import re
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import REPO_ROOT, MEMORY_DIR, LOGS_DIR

INDEX_DB = LOGS_DIR / "memory_index.db"
CHUNK_SIZE = 1200   # chars per chunk
CHUNK_OVERLAP = 200  # overlap between chunks


# ── Text processing ─────────────────────────────────────────────────────────

def tokenize(text: str) -> list[str]:
    text = text.lower()
    text = re.sub(r'[^\w\sáéíóúüñ]', ' ', text)
    return [t for t in text.split() if len(t) > 2]


def chunk_text(text: str) -> list[str]:
    """Split on headings first, then by size with overlap."""
    sections = re.split(r'\n(?=#{1,3} )', text.strip())
    chunks = []
    for section in sections:
        if len(section) <= CHUNK_SIZE:
            if section.strip():
                chunks.append(section.strip())
        else:
            # Slide window over long sections
            start = 0
            while start < len(section):
                end = start + CHUNK_SIZE
                chunks.append(section[start:end].strip())
                start += CHUNK_SIZE - CHUNK_OVERLAP
    return [c for c in chunks if len(c) > 50]


# ── SQLite index ─────────────────────────────────────────────────────────────

def get_db() -> sqlite3.Connection:
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(INDEX_DB))
    conn.execute("""
        CREATE TABLE IF NOT EXISTS chunks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            file TEXT NOT NULL,
            chunk_i INTEGER NOT NULL,
            content TEXT NOT NULL,
            tokens TEXT NOT NULL,
            UNIQUE(file, chunk_i)
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS meta (
            key TEXT PRIMARY KEY,
            value TEXT
        )
    """)
    conn.commit()
    return conn


def collect_files() -> list[Path]:
    files = list(MEMORY_DIR.rglob("*.md"))
    return [f for f in files if f.is_file() and f.stat().st_size > 50]


def index_all(verbose: bool = False) -> int:
    conn = get_db()
    files = collect_files()
    total_chunks = 0

    for fpath in files:
        rel = str(fpath.relative_to(REPO_ROOT))
        try:
            text = fpath.read_text(encoding="utf-8")
        except Exception:
            continue
        chunks = chunk_text(text)
        for i, chunk in enumerate(chunks):
            tokens = json.dumps(tokenize(chunk))
            conn.execute(
                "INSERT OR REPLACE INTO chunks (file, chunk_i, content, tokens) VALUES (?,?,?,?)",
                (rel, i, chunk, tokens)
            )
            total_chunks += 1

    conn.execute(
        "INSERT OR REPLACE INTO meta (key, value) VALUES ('total_chunks', ?)",
        (str(total_chunks),)
    )
    conn.commit()
    conn.close()
    if verbose:
        print(f"Indexed {total_chunks} chunks from {len(files)} files.")
    return total_chunks


# ── BM25 search ──────────────────────────────────────────────────────────────

K1 = 1.5
B = 0.75

def search(query: str, n_results: int = 5) -> list[dict]:
    conn = get_db()

    # Auto-index if empty
    count = conn.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]
    if count == 0:
        conn.close()
        index_all()
        conn = get_db()
        count = conn.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]
    if count == 0:
        return []

    q_tokens = set(tokenize(query))
    if not q_tokens:
        return []

    rows = conn.execute("SELECT id, file, chunk_i, content, tokens FROM chunks").fetchall()
    conn.close()

    # Build corpus stats
    doc_lens = [len(json.loads(r[4])) for r in rows]
    avg_dl = sum(doc_lens) / len(doc_lens) if doc_lens else 1

    # Compute document frequency per query token
    df: dict[str, int] = {}
    for r in rows:
        doc_tokens = set(json.loads(r[4]))
        for t in q_tokens:
            if t in doc_tokens:
                df[t] = df.get(t, 0) + 1

    N = len(rows)
    scores = []
    for idx, r in enumerate(rows):
        doc_id, file_, chunk_i, content, tokens_json = r
        doc_tokens = json.loads(tokens_json)
        dl = len(doc_tokens)
        tf_map: dict[str, int] = {}
        for t in doc_tokens:
            tf_map[t] = tf_map.get(t, 0) + 1

        score = 0.0
        for t in q_tokens:
            if t not in tf_map:
                continue
            tf = tf_map[t]
            idf = math.log((N - df.get(t, 0) + 0.5) / (df.get(t, 0) + 0.5) + 1)
            numerator = tf * (K1 + 1)
            denominator = tf + K1 * (1 - B + B * dl / avg_dl)
            score += idf * (numerator / denominator)

        if score > 0:
            scores.append((score, file_, chunk_i, content))

    scores.sort(key=lambda x: x[0], reverse=True)

    results = []
    for rank, (score, file_, chunk_i, content) in enumerate(scores[:n_results], 1):
        results.append({
            "rank": rank,
            "file": file_,
            "score": round(score, 3),
            "excerpt": content[:300].replace("\n", " "),
            "full": content,
        })
    return results


# ── CLI ──────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--index", action="store_true")
    parser.add_argument("--search", type=str)
    parser.add_argument("--n", type=int, default=5)
    args = parser.parse_args()

    if args.index:
        count = index_all(verbose=True)
        print(f"Index saved to {INDEX_DB}")

    elif args.search:
        results = search(args.search, n_results=args.n)
        if not results:
            print("Sin resultados. Ejecuta --index primero.")
            return
        print(f'\nResultados para: "{args.search}"\n')
        for r in results:
            print(f"[{r['rank']}] {r['file']}  (score: {r['score']})")
            print(f"    {r['excerpt']}")
            print()
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
