import logging
from src.user_profile import UserProfile
from src.retriever import retrieve_context
from src.recommender import get_recommendations, load_songs

logger = logging.getLogger(__name__)

MAX_RETRIES = 2
CONFIDENCE_THRESHOLD = 0.4  # minimum acceptable confidence


def run_agent(profile: UserProfile) -> dict:
    """
    Agentic planning loop:
    1. Validate user profile (guardrail)
    2. Retrieve RAG context for genre + mood
    3. Get recommendations
    4. Self-critique: if top results are low confidence, lower threshold and retry
    5. Return final result with context and reasoning trace

    Returns a dict with: recommendations, rag_context, reasoning_trace, retries
    """
    reasoning_trace = []
    retries = 0

    # Step 1: Validate
    reasoning_trace.append("STEP 1: Validating user profile...")
    try:
        profile.validate()
        reasoning_trace.append(f"  ✓ Profile valid: genre={profile.favorite_genre}, mood={profile.favorite_mood}, energy={profile.target_energy}")
    except ValueError as e:
        reasoning_trace.append(f"  ✗ Profile validation failed: {e}")
        logger.error(f"Invalid profile: {e}")
        return {
            "recommendations": [],
            "rag_context": "",
            "reasoning_trace": reasoning_trace,
            "retries": retries,
            "error": str(e),
        }

    # Step 2: RAG retrieval
    reasoning_trace.append("STEP 2: Retrieving RAG context from knowledge base...")
    rag_context = retrieve_context(profile.favorite_genre, profile.favorite_mood)
    if rag_context:
        reasoning_trace.append(f"  ✓ Context retrieved ({len(rag_context)} chars)")
    else:
        reasoning_trace.append(f"  ⚠ No RAG context found for genre='{profile.favorite_genre}', mood='{profile.favorite_mood}'. Proceeding without augmentation.")

    # Step 3: Get recommendations with self-critique loop
    songs = load_songs()
    threshold = CONFIDENCE_THRESHOLD

    while retries <= MAX_RETRIES:
        reasoning_trace.append(f"STEP 3 (attempt {retries + 1}): Scoring songs with confidence_threshold={threshold:.2f}...")
        results = get_recommendations(profile, songs=songs, top_k=5, confidence_threshold=threshold)

        if results and results[0]["confidence"] >= threshold:
            reasoning_trace.append(f"  ✓ Top result confidence: {results[0]['confidence']:.2f} — acceptable")
            break
        else:
            if retries < MAX_RETRIES:
                old_threshold = threshold
                threshold = max(0.0, threshold - 0.15)
                reasoning_trace.append(f"  ⚠ Low confidence results. Lowering threshold {old_threshold:.2f} → {threshold:.2f} and retrying...")
                retries += 1
            else:
                reasoning_trace.append(f"  ⚠ Max retries reached. Returning best available results.")
                results = get_recommendations(profile, songs=songs, top_k=5, confidence_threshold=0.0)
                break

    reasoning_trace.append(f"STEP 4: Final recommendation count: {len(results)}")

    return {
        "recommendations": results,
        "rag_context": rag_context,
        "reasoning_trace": reasoning_trace,
        "retries": retries,
    }
