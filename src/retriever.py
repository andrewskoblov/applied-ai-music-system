import os
import logging

logger = logging.getLogger(__name__)

KB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "knowledge_base.txt")


def load_knowledge_base(path: str = KB_PATH) -> dict:
    """
    Load the knowledge base from a text file into a dict keyed by
    'GENRE: x' and 'MOOD: x' labels.
    """
    kb = {}
    try:
        with open(path, "r") as f:
            content = f.read()
        sections = content.strip().split("\n\n")
        for section in sections:
            lines = section.strip().split("\n")
            if lines:
                key = lines[0].strip()
                body = " ".join(lines[1:]).strip()
                kb[key] = body
        logger.info(f"Knowledge base loaded: {len(kb)} entries")
    except FileNotFoundError:
        logger.warning(f"Knowledge base not found at {path}. RAG will return empty context.")
    return kb


_KB_CACHE = None


def retrieve_context(genre: str, mood: str) -> str:
    """
    Retrieve relevant knowledge base passages for the given genre and mood.
    Returns a single combined context string to augment recommendations.
    """
    global _KB_CACHE
    if _KB_CACHE is None:
        _KB_CACHE = load_knowledge_base()

    genre_key = f"GENRE: {genre.lower()}"
    mood_key = f"MOOD: {mood.lower()}"

    genre_info = _KB_CACHE.get(genre_key, "")
    mood_info = _KB_CACHE.get(mood_key, "")

    # Also try to find similar genre mentions if exact match is missing
    if not genre_info:
        for key, val in _KB_CACHE.items():
            if genre.lower() in val.lower() and key.startswith("GENRE:"):
                genre_info = f"[Related] {val}"
                break

    context_parts = []
    if genre_info:
        context_parts.append(f"Genre context ({genre}): {genre_info}")
    if mood_info:
        context_parts.append(f"Mood context ({mood}): {mood_info}")

    if not context_parts:
        logger.warning(f"No RAG context found for genre='{genre}', mood='{mood}'")
        return ""

    combined = "\n\n".join(context_parts)
    logger.info(f"RAG retrieved context for genre='{genre}', mood='{mood}' ({len(combined)} chars)")
    return combined
