import pytest
from src.user_profile import UserProfile
from src.recommender import score_song, get_recommendations, load_songs
from src.retriever import retrieve_context
from src.agent import run_agent

# ─────────────────────────────────────────────
# UserProfile validation tests
# ─────────────────────────────────────────────

def test_valid_profile_passes():
    p = UserProfile("pop", "happy", 0.7, False)
    p.validate()  # should not raise

def test_invalid_energy_too_high():
    p = UserProfile("pop", "happy", 1.5, False)
    with pytest.raises(ValueError):
        p.validate()

def test_invalid_energy_negative():
    p = UserProfile("pop", "happy", -0.1, False)
    with pytest.raises(ValueError):
        p.validate()

def test_empty_genre_raises():
    p = UserProfile("", "happy", 0.5, False)
    with pytest.raises(ValueError):
        p.validate()

# ─────────────────────────────────────────────
# Scoring tests
# ─────────────────────────────────────────────

SAMPLE_SONG = {
    "title": "Golden Hours",
    "artist": "Ella Moore",
    "genre": "pop",
    "mood": "happy",
    "energy": 0.7,
    "acousticness": 0.4,
}

def test_perfect_match_score():
    profile = UserProfile("pop", "happy", 0.7, False)
    score, explanation = score_song(SAMPLE_SONG, profile)
    # genre(2) + mood(1.5) + energy(1.0) + acousticness(0.5*0.6=0.3) = 4.8
    assert score >= 4.5, f"Expected high score for perfect match, got {score}"

def test_no_genre_no_mood_lower_score():
    profile = UserProfile("metal", "intense", 0.7, False)
    score, _ = score_song(SAMPLE_SONG, profile)
    assert score < 3.0, f"Expected lower score for mismatched genre/mood, got {score}"

def test_score_bounded():
    profile = UserProfile("pop", "happy", 0.7, False)
    score, _ = score_song(SAMPLE_SONG, profile)
    assert 0.0 <= score <= 5.0

# ─────────────────────────────────────────────
# Recommender tests
# ─────────────────────────────────────────────

def test_recommendations_return_top_k():
    profile = UserProfile("pop", "happy", 0.7, False)
    results = get_recommendations(profile, top_k=3)
    assert len(results) == 3

def test_recommendations_sorted_by_score():
    profile = UserProfile("pop", "happy", 0.7, False)
    results = get_recommendations(profile, top_k=5)
    scores = [r["score"] for r in results]
    assert scores == sorted(scores, reverse=True), "Results should be sorted descending"

def test_confidence_in_range():
    profile = UserProfile("pop", "happy", 0.7, False)
    results = get_recommendations(profile)
    for r in results:
        assert 0.0 <= r["confidence"] <= 1.0

def test_consistency_same_profile():
    """Same profile should produce same results across two calls."""
    profile = UserProfile("jazz", "chill", 0.3, True)
    r1 = get_recommendations(profile)
    r2 = get_recommendations(profile)
    assert [x["title"] for x in r1] == [x["title"] for x in r2]

# ─────────────────────────────────────────────
# RAG retriever tests
# ─────────────────────────────────────────────

def test_rag_returns_context_for_known_genre():
    context = retrieve_context("pop", "happy")
    assert "pop" in context.lower()

def test_rag_returns_context_for_known_mood():
    context = retrieve_context("jazz", "chill")
    assert "chill" in context.lower()

def test_rag_handles_unknown_genre_gracefully():
    context = retrieve_context("zydeco", "happy")
    # Should not crash, may return empty or partial
    assert isinstance(context, str)

# ─────────────────────────────────────────────
# Agent / agentic loop tests
# ─────────────────────────────────────────────

def test_agent_returns_recommendations():
    profile = UserProfile("pop", "happy", 0.7, False)
    output = run_agent(profile)
    assert len(output["recommendations"]) > 0

def test_agent_includes_reasoning_trace():
    profile = UserProfile("lofi", "chill", 0.2, True)
    output = run_agent(profile)
    assert len(output["reasoning_trace"]) >= 3

def test_agent_handles_invalid_profile():
    profile = UserProfile("pop", "happy", 9.9, False)  # bad energy
    output = run_agent(profile)
    assert output.get("error") is not None
    assert output["recommendations"] == []

def test_agent_rag_context_present():
    profile = UserProfile("metal", "intense", 0.9, False)
    output = run_agent(profile)
    assert isinstance(output["rag_context"], str)
