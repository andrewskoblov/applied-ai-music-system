"""
evaluate.py — Test harness for the Applied AI Music Recommendation System.
Runs a suite of predefined inputs and prints a structured pass/fail report
with confidence scores.

Usage:
    python evaluate.py
"""

from src.user_profile import UserProfile
from src.agent import run_agent

EVAL_CASES = [
    {
        "id": 1,
        "label": "Pop + happy listener",
        "profile": UserProfile("pop", "happy", 0.7, False),
        "expect_genre": "pop",
        "min_confidence": 0.6,
    },
    {
        "id": 2,
        "label": "Lofi + chill listener",
        "profile": UserProfile("lofi", "chill", 0.2, True),
        "expect_genre": "lofi",
        "min_confidence": 0.5,
    },
    {
        "id": 3,
        "label": "Metal + intense listener",
        "profile": UserProfile("metal", "intense", 0.95, False),
        "expect_genre": "metal",
        "min_confidence": 0.6,
    },
    {
        "id": 4,
        "label": "Jazz + chill listener",
        "profile": UserProfile("jazz", "chill", 0.3, True),
        "expect_genre": "jazz",
        "min_confidence": 0.5,
    },
    {
        "id": 5,
        "label": "Latin + happy listener",
        "profile": UserProfile("latin", "happy", 0.8, False),
        "expect_genre": "latin",
        "min_confidence": 0.6,
    },
    {
        "id": 6,
        "label": "Invalid energy (guardrail test)",
        "profile": UserProfile("pop", "happy", 2.0, False),
        "expect_genre": None,
        "min_confidence": None,
        "expect_error": True,
    },
    {
        "id": 7,
        "label": "Unknown genre (graceful fallback)",
        "profile": UserProfile("zydeco", "happy", 0.5, False),
        "expect_genre": None,
        "min_confidence": 0.3,
    },
    {
        "id": 8,
        "label": "Consistency check (pop run 1)",
        "profile": UserProfile("pop", "happy", 0.7, False),
        "expect_genre": "pop",
        "min_confidence": 0.6,
        "_consistency_check": True,
    },
]


def run_evaluation():
    print("\n" + "=" * 65)
    print("  EVALUATION HARNESS — Applied AI Music Recommendation System")
    print("=" * 65)

    results = []
    consistency_first_run = None

    for case in EVAL_CASES:
        output = run_agent(case["profile"])
        passed = True
        notes = []

        if case.get("expect_error"):
            if output.get("error"):
                notes.append("Guardrail triggered correctly ✓")
            else:
                passed = False
                notes.append("Expected error but none raised ✗")
        else:
            recs = output.get("recommendations", [])
            if not recs:
                passed = False
                notes.append("No recommendations returned ✗")
            else:
                top = recs[0]
                # Check genre in top 3
                top3_genres = [r["genre"] for r in recs[:3]]
                if case["expect_genre"] and case["expect_genre"] not in top3_genres:
                    passed = False
                    notes.append(f"Expected genre '{case['expect_genre']}' not in top 3 ✗")
                else:
                    if case["expect_genre"]:
                        notes.append(f"Expected genre in top 3 ✓")

                # Check confidence
                if case["min_confidence"] is not None:
                    if top["confidence"] < case["min_confidence"]:
                        passed = False
                        notes.append(f"Confidence {top['confidence']:.2f} < threshold {case['min_confidence']:.2f} ✗")
                    else:
                        notes.append(f"Confidence {top['confidence']:.2f} ✓")

                # Consistency check
                if case.get("_consistency_check"):
                    if consistency_first_run is None:
                        consistency_first_run = [r["title"] for r in recs]
                        notes.append("Stored for consistency reference")
                    else:
                        current = [r["title"] for r in recs]
                        if current == consistency_first_run:
                            notes.append("Consistent with previous run ✓")
                        else:
                            passed = False
                            notes.append("Inconsistent results ✗")

        status = "PASS ✅" if passed else "FAIL ❌"
        results.append(passed)

        print(f"\nCase {case['id']}: {case['label']}")
        print(f"  Status: {status}")
        for note in notes:
            print(f"  → {note}")

    total = len(results)
    passed_count = sum(results)
    avg_confidence = 0.0

    # Compute average confidence across non-error cases
    conf_values = []
    for case in EVAL_CASES:
        if not case.get("expect_error"):
            output = run_agent(case["profile"])
            recs = output.get("recommendations", [])
            if recs:
                conf_values.append(recs[0]["confidence"])
    if conf_values:
        avg_confidence = sum(conf_values) / len(conf_values)

    print("\n" + "=" * 65)
    print(f"  SUMMARY: {passed_count}/{total} tests passed")
    print(f"  Average top-1 confidence: {avg_confidence:.2f}")
    if passed_count == total:
        print("  🎉 All tests passed!")
    else:
        print(f"  ⚠ {total - passed_count} test(s) failed — review output above.")
    print("=" * 65 + "\n")


if __name__ == "__main__":
    run_evaluation()
