import tiktoken


def chunk_text(
    text: str,
    chunk_size: int = 500,
    overlap: int = 50,
) -> list[tuple[str, int, int]]:
    """Split text into overlapping chunks based on token count.

    Returns list of (chunk_text, start_char, end_char).
    """
    enc = tiktoken.get_encoding("cl100k_base")
    tokens = enc.encode(text)

    chunks = []
    token_start = 0

    while token_start < len(tokens):
        token_end = min(token_start + chunk_size, len(tokens))
        chunk_tokens = tokens[token_start:token_end]
        chunk_text = enc.decode(chunk_tokens)

        # Approximate character positions
        start_char = len(enc.decode(tokens[:token_start]))
        end_char = start_char + len(chunk_text)

        chunks.append((chunk_text, start_char, end_char))

        if token_end >= len(tokens):
            break

        token_start = token_end - overlap

    return chunks
