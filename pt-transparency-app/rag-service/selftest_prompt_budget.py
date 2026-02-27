import os

from server import _build_prompt_context


def main() -> int:
    big = "x" * 20000
    retrieved = []
    for i in range(12):
        retrieved.append({"doc_url": f"https://example.test/doc{i}", "doc_title": f"Doc {i}", "content": big})

    ctx, used = _build_prompt_context(retrieved, max_total_chars=5000, max_chunk_chars=1000, max_chunks=8)
    assert isinstance(ctx, str)
    assert len(ctx) <= 5000, len(ctx)
    assert len(used) <= 8, len(used)

    os.environ["RAG_GROQ_MAX_CONTEXT_CHARS"] = "20000"
    os.environ["RAG_GROQ_MAX_CHUNK_CHARS"] = "2500"
    os.environ["RAG_GROQ_MAX_CHUNKS"] = "8"
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

