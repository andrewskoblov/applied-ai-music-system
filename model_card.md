# Model Card — Applied AI Music Recommendation System

## Model Overview

**System Name:** Applied AI Music Recommendation System
**Base Project:** Module 3 Music Recommender Simulation
**Author:** Andrew Skoblov
**Course:** CodePath AI110 — Foundations of AI Engineering, Spring 2026
**Date:** April 2026

**What it does:** A content-based music recommender that combines RAG (knowledge base retrieval), an agentic planning loop with self-critique, input guardrails, and an automated evaluation harness to suggest songs based on user genre, mood, energy, and acousticness preferences.

---

## Intended Use

- **Primary use:** Recommending songs from a 20-song catalog to users with defined taste preferences
- **Intended users:** Students learning applied AI concepts; developers exploring modular AI system design
- **Out-of-scope use:** Production music streaming, large-scale personalization, or any use requiring real-time user data

---

## AI Components Used

| Component | Role |
|---|---|
| Content-based scoring algorithm | Weighted matching of user profile to song attributes |
| RAG (knowledge_base.txt) | Retrieves genre and mood context to augment outputs |
| Agentic planning loop | Validates input, retrieves context, scores songs, self-critiques results |
| Input validation guardrail | Rejects malformed profiles before processing |
| Logging system | Records all steps to app.log for auditability |
| Evaluation harness | Runs 8 predefined cases and prints pass/fail with confidence scores |

---

## Limitations and Biases

**Catalog coverage:** The 20-song catalog skews heavily toward Western and English-language genres (pop, rock, metal, lofi, jazz). Users whose musical taste centers on K-pop, Afrobeats, classical, bossa nova, or other traditions are severely underserved. Genre dominance in the scoring means a wrong-genre song can never outscore a genre-matching song regardless of how well everything else fits.

**Exact-match genre scoring:** "Indie pop" and "pop" are treated as completely different, scoring zero genre overlap. This is a design flaw inherited from the original Module 3 system. A vector embedding approach would handle subgenre relationships better.

**No listening history:** The system cannot adapt to what a user actually plays, skips, or saves. Every recommendation is stateless and cold-start.

**Static knowledge base:** The RAG knowledge base is a fixed text file. It does not update with new genres, subcultures, or musical trends.

---

## Testing Results

| Test Type | Result |
|---|---|
| Unit tests (pytest) | 17/17 passed |
| Evaluation harness cases | 8/8 passed |
| Average top-1 confidence | ~0.82 |
| Guardrail tests | Correctly blocked all invalid energy values |
| Consistency check | Identical results across repeated runs |
| Unknown genre edge case | Gracefully returned mood-matched fallbacks |

**What worked well:** The agentic self-critique loop reliably detected low-confidence results for niche genres and retried with a relaxed threshold. The RAG retriever correctly matched all 12 well-known genres and moods in the knowledge base.

**What didn't work well:** The self-critique loop occasionally returned fewer than 5 results when the catalog had limited coverage of a genre. For example, `lofi` only has 2 songs, so the top-4 included jazz and synthwave as fallbacks. This is a catalog coverage problem, not a scoring algorithm problem.

---

## Potential for Misuse

**Filter bubble amplification:** A purely content-based system that always returns genre-matched results will reinforce existing preferences and reduce musical discovery over time. A responsible production system would include a diversity factor ensuring at least one recommendation from an adjacent genre.

**Privacy:** In a real implementation, collecting listening history for profile personalization raises significant data privacy concerns. This prototype avoids that entirely by using only explicit user input.

**How I'd prevent misuse:** Add a diversity parameter that injects one cross-genre recommendation per session. Require user consent for any data collection. Regularly audit the catalog for genre representation gaps.

---

## AI Collaboration Notes

**Helpful instance:** When designing the agentic loop, Claude suggested separating the scoring rule (how good is one song?) from the ranking rule (which songs should I actually show?) into two distinct functions. This made each component independently testable and much cleaner to reason about. That separation is now the core design principle of `recommender.py`.

**Flawed instance:** Claude initially proposed using TF-IDF vectorization and cosine similarity for the RAG retrieval step. While technically valid, this required `scikit-learn` as a dependency, added significant complexity, and was wildly over-engineered for a 17-entry knowledge base that only needed simple key lookups. I replaced it with a plain Python dictionary lookup that is faster, more transparent, and produces identical results for this use case. The lesson: AI suggestions should always be evaluated for fit, not just correctness.

---

## What This Project Taught Me

Building this system taught me that reliability in AI is about architecture, not just algorithm quality. Having a good scoring function means nothing if the input isn't validated, the retrieval fails silently, or there's no way to measure whether outputs are consistent. Adding the agentic loop, logging, guardrails, and evaluation harness each individually improved the system's trustworthiness more than tuning the scoring weights did. That's the real lesson: a mediocre algorithm with strong reliability infrastructure beats a brilliant algorithm with no guardrails.
