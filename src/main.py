import logging
import sys
from src.user_profile import UserProfile
from src.agent import run_agent

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler("app.log"),
        logging.StreamHandler(sys.stdout),
    ],
)

logger = logging.getLogger(__name__)

DEMO_PROFILES = [
    {
        "label": "Chill lofi listener",
        "profile": UserProfile(
            favorite_genre="lofi",
            favorite_mood="chill",
            target_energy=0.25,
            likes_acoustic=True,
        ),
    },
    {
        "label": "High-energy pop fan",
        "profile": UserProfile(
            favorite_genre="pop",
            favorite_mood="happy",
            target_energy=0.75,
            likes_acoustic=False,
        ),
    },
    {
        "label": "Intense metal listener",
        "profile": UserProfile(
            favorite_genre="metal",
            favorite_mood="intense",
            target_energy=0.95,
            likes_acoustic=False,
        ),
    },
]


def print_results(output: dict, label: str):
    print("\n" + "=" * 60)
    print(f"🎵 USER PROFILE: {label}")
    print("=" * 60)

    print("\n📋 REASONING TRACE (Agentic Steps):")
    for step in output["reasoning_trace"]:
        print(f"  {step}")

    if output.get("error"):
        print(f"\n❌ Error: {output['error']}")
        return

    if output["rag_context"]:
        print(f"\n📚 RAG CONTEXT RETRIEVED:")
        # Show first 300 chars of context
        preview = output["rag_context"][:300].replace("\n", " ")
        print(f"  {preview}...")

    print(f"\n🎯 TOP RECOMMENDATIONS:")
    for i, rec in enumerate(output["recommendations"], 1):
        print(f"\n  {i}. {rec['title']} — {rec['artist']}")
        print(f"     Genre: {rec['genre']} | Mood: {rec['mood']}")
        print(f"     Score: {rec['score']}/5.0 | Confidence: {rec['confidence'] * 100:.0f}%")
        print(f"     Why: {rec['explanation']}")


def main():
    logger.info("Starting Applied AI Music Recommendation System")
    print("\n🎧 Applied AI Music Recommendation System")
    print("   Powered by RAG + Agentic Planning\n")

    for demo in DEMO_PROFILES:
        output = run_agent(demo["profile"])
        print_results(output, demo["label"])

    print("\n" + "=" * 60)
    print("✅ Demo complete. Check app.log for full logs.")


if __name__ == "__main__":
    main()
