# Finance Concepts Assistant — Local RAG with Microsoft Foundry Local

A fully offline, document-grounded Q&A assistant for banking and finance
concepts. Built with the Retrieval-Augmented Generation (RAG) pattern and
Microsoft Foundry Local for on-device LLM inference. No cloud, no network
calls — suitable for privacy-sensitive environments such as banking.

## Why local?

Banks and financial institutions often cannot send internal documents or
customer-related text to cloud APIs. Running both the embedding model and
the chat model on-device keeps all data on the machine.

## Architecture

User question -> embedding (qwen3-embedding-0.6b) ->
cosine-similarity search over SQLite (top-3 chunks) ->
system prompt + context + question -> local LLM (Phi-3.5-mini) -> answer

## Knowledge base

9 English documents covering core finance concepts: deposit accounts,
loans and credit, interest rates, payment systems, credit cards,
inflation, banking regulation (KYC/AML, deposit insurance), and basic
financial statements. The assistant answers ONLY from these documents,
cites its source file, and refuses questions outside the knowledge base
("I don't have that information in my documents."). It does not provide
investment advice.

## Setup

Python 3.11+ required.

    pip install -r requirements.txt      # macOS / Linux
    # (installs foundry-local-sdk + fastapi + uvicorn for the web UI)

    # Windows: install the hardware-accelerated SDK variant instead:
    #   pip install foundry-local-sdk-winml fastapi uvicorn
    # Never install foundry-local-sdk and foundry-local-sdk-winml
    # in the same environment (onnxruntime conflict).

## Usage

    python ingest.py   # chunk + embed docs/ into knowledge.db (rerunnable)
    python server.py   # web UI at http://127.0.0.1:8000
    python main.py     # or: the CLI assistant, type 'exit' to quit

Models are downloaded automatically on first run; afterwards the app is
fully offline.

## Files

- config.py — model aliases, DB path, SDK bootstrap
- ingest.py — paragraph-based chunking, batch embeddings, SQLite write
- retrieval.py — brute-force cosine-similarity top-K search
- main.py — end-to-end RAG pipeline + CLI (with response timing)
- server.py — FastAPI backend for the web UI
- web/index.html — chat web interface (no build step, single file)
- docs/ — knowledge base documents
- test_questions.md — evaluation question set and results table

## Design decisions and limits

- Embeddings stored as JSON lists in SQLite; brute-force search is fast
  enough for small collections. Larger corpora would need a vector DB.
- The system prompt restricts the model to the provided context to
  prevent hallucinations and enable source citations, as required for
  responsible outputs.
- Known finding: on unanswerable questions the small model may fabricate
  a source name while refusing; documented in test results.

## Team 
- Melisa Zeynep Sarıgüzel
- Güray Tahan

## References

- Microsoft Learn: Tutorial — Build a RAG application (Foundry Local)
- Microsoft Learn: What is Foundry Local? / Get started
- Microsoft Learn: Prompt engineering techniques
- MS Tech Community: Building Your First Local RAG Application with Foundry Local
