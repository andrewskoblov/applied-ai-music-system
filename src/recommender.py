import csv
import logging
import os
from typing import List, Tuple

from src.user_profile import UserProfile

logger = logging.getLogger(__name__)

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "songs.csv")


def load_songs(path: str = DATA_PATH) -> List[dict]:
    """Load song catalog from CSV."""
    songs = []
    try:
        with open(path, newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                row["energy"] = float(row["energy"])
                row["acousticness"] = float(row["acousticness"])
                row["tempo_bpm"] = float(row["tempo_bpm"])
                row["valence"] = float(row["valence"])
                row["danceability"] = float(row["danceability"])
                songs.append(row)
        logger.info(f"Loaded {len(songs)} songs from catalog")
    except FileNotFoundError:
        logger.error(f"Song catalog not found at {path}")
    return songs


def score_song(song: dict, profile: UserProfile) -> Tuple[float, str]:
    """
    Score a single song against a user profile.
    Returns (score, explanation).

    Scoring breakdown (max 5.0):
      genre match:       +2.0
      mood match:        +1.5
      energy proximity:  +1.0 * (1 - |target - song_energy|)
      acousticness:      +0.5 (direction based on likes_acoustic)
    """
    score = 0.0
    reasons = []

    # Genre match
    if song["genre"].lower() == profile.favorite_genre.lower():
        score += 2.0
        reasons.append("genre match")

    # Mood match
    if song["mood"].lower() == profile.favorite_mood.lower():
        score += 1.5
        reasons.append("mood match")

    # Energy proximity
    energy_score = 1.0 * (1.0 - abs(profile.target_energy - song["energy"]))
    score += energy_score
    reasons.append(f"energy proximity {energy_score:.2f}")

    # Acousticness bonus
    if profile.likes_acoustic:
        acou_score = 0.5 * song["acousticness"]
    else:
        acou_score = 0.5 * (1.0 - song["acousticness"])
    score += acou_score
    reasons.append(f"acousticness fit {acou_score:.2f}")

    explanation = ", ".join(reasons)
    return round(score, 3), explanation


def get_recommendations(
    profile: UserProfile,
    songs: List[dict] = None,
    top_k: int = 5,
    confidence_threshold: float = 0.0,
) -> List[dict]:
    """
    Score all songs and return top_k recommendations above confidence_threshold.
    Each result includes: title, artist, genre, mood, score, confidence, explanation.
    """
    if songs is None:
        songs = load_songs()

    if not songs:
        logger.error("No songs available to recommend from.")
        return []

    scored = []
    for song in songs:
        score, explanation = score_song(song, profile)
        confidence = round(score / 5.0, 3)  # normalize to 0-1
        if confidence >= confidence_threshold:
            scored.append({
                "title": song["title"],
                "artist": song["artist"],
                "genre": song["genre"],
                "mood": song["mood"],
                "score": score,
                "confidence": confidence,
                "explanation": explanation,
            })

    scored.sort(key=lambda x: x["score"], reverse=True)
    logger.info(f"Returning top {top_k} recommendations (confidence >= {confidence_threshold})")
    return scored[:top_k]
