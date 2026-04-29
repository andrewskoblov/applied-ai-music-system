# 🎧 Applied AI Music Recommendation System

> **CodePath AI110 — Final Project (Module 5)**
> Extended from: [ai110-module3show-musicrecommendersimulation-starter](https://github.com/andrewskoblov/ai110-module3show-musicrecommendersimulation-starter)

---

## 📌 Base Project Summary

This project extends **Module 3: Music Recommender Simulation** — a content-based filtering system that scored songs from a 20-song catalog against a user's preferred genre, mood, energy level, and acousticness preference. The original system used a weighted scoring algorithm to return top-k recommendations with plain-language explanations.

The original system had no retrieval augmentation, no agentic planning, no guardrails, and no automated evaluation harness. This final project extends it on all four fronts.

---

## 🧠 What This System Does

This is a fully modular, end-to-end AI music recommendation system that:

1. **Validates** user input with guardrails before processing
2. **Retrieves** genre and mood context from a local knowledge base (RAG)
3. **Scores** all songs using weighted content-based filtering
4. **Self-critiques** results via an agentic planning loop — if confidence is too low, it lowers the threshold and retries
5. **Logs** every step to `app.log` for auditability
6. **Evaluates** itself via an automated test harness (`evaluate.py`) with pass/fail scoring

---

## 🏗️ Architecture Overview

```
┌──────────────────────────────────────────────────────────┐
│                     User Input                           │
│         (genre, mood, energy, likes_acoustic)            │
└────────────────────────┬─────────────────────────────────┘
                         │
                         ▼
┌──────────────────────────────────────────────────────────┐
│                  Agent (agent.py)                        │
│  1. Validate profile (guardrail)                         │
│  2. Retrieve RAG context (retriever.py)                  │
│  3. Get recommendations (recommender.py)                 │
│  4. Self-critique loop — retry if confidence too low     │
└────────┬─────────────────────────┬────────────────────────┘
         │                         │
         ▼                         ▼
┌─────────────────┐    ┌──────────────────────────────────┐
│  knowledge_base │    │         songs.csv                │
│  .txt (RAG)     │    │   (20 songs, 8 attributes)       │
└─────────────────┘    └──────────────────────────────────┘
         │                         │
         └──────────┬──────────────┘
                    ▼
┌──────────────────────────────────────────────────────────┐
│              Final Output                                │
│  Top-k recommendations with score, confidence, reason   │
│  + Full reasoning trace + RAG context preview           │
└──────────────────────────────────────────────────────────┘
```

> Architecture diagram image: `assets/architecture.png`

---

## ⚙️ Setup Instructions

**1. Clone the repo**
```bash
git clone https://github.com/andrewskoblov/applied-ai-music-system.git
cd applied-ai-music-system
```

**2. (Optional) Create a virtual environment**
```bash
python -m venv .venv
source .venv/bin/activate       # Mac/Linux
.venv\Scripts\activate          # Windows
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

**4. Run the demo**
```bash
python -m src.main
```

**5. Run the automated test harness**
```bash
python evaluate.py
```

**6. Run unit tests**
```bash
pytest
```

---

## 🎯 Sample Interactions

### Input 1: Chill lofi listener
```
Profile: genre=lofi, mood=chill, energy=0.25, likes_acoustic=True
```
```
🎯 TOP RECOMMENDATIONS:
  1. Late Night Drive — LoFi Beats      Score: 4.825/5.0 | Confidence: 96%
  2. Cloud Nine — LoFi Beats            Score: 4.800/5.0 | Confidence: 96%
  3. Midnight Rain — Jazz Quartet       Score: 2.850/5.0 | Confidence: 57%
  4. Neon Drift — Synthwave Collective  Score: 2.200/5.0 | Confidence: 44%
```

### Input 2: High-energy pop fan
```
Profile: genre=pop, mood=happy, energy=0.75, likes_acoustic=False
```
```
🎯 TOP RECOMMENDATIONS:
  1. Electric Youth — Pop Machine    Score: 4.925/5.0 | Confidence: 98%
  2. Catch the Wave — Summer Pop     Score: 4.800/5.0 | Confidence: 96%
  3. Golden Hours — Ella Moore       Score: 4.750/5.0 | Confidence: 95%
```

### Input 3: Invalid profile (guardrail triggered)
```
Profile: genre=pop, mood=happy, energy=2.0, likes_acoustic=False
```
```
STEP 1: Validating user profile...
  ✗ Profile validation failed: target_energy must be between 0.0 and 1.0, got 2.0
❌ Error: target_energy must be between 0.0 and 1.0, got 2.0
```

---

## 🔧 Design Decisions

**Why RAG?**
The original system had no contextual understanding of genres or moods — it just matched strings. Adding a local knowledge base lets the system (and the user, via the displayed context) understand *why* a genre fits. In a production system, this context would be fed to an LLM to generate richer explanations.

**Why an agentic loop?**
A single-pass system fails silently when a user's genre is underrepresented in the catalog. The self-critique loop detects low-confidence outputs and retries with a relaxed threshold, surfacing the best available options rather than returning nothing.

**Why pure Python / no external LLM API?**
This system is fully reproducible without API keys. The RAG knowledge base and scoring algorithm serve as the "intelligence layer," making it easy to run, test, and audit.

**Trade-offs:**
- Exact-match genre scoring means "indie pop" and "pop" don't overlap — a known limitation from the original
- The knowledge base is static; a production system would use vector embeddings for semantic similarity search
- No listening history means the system can't adapt over time

---

## 🧪 Testing Summary

**Automated test harness (`evaluate.py`):** 8 predefined cases covering genre matching, confidence thresholds, guardrail behavior, and consistency across runs.

**Unit tests (`pytest`):** 17 tests across profile validation, scoring correctness, recommender sorting, RAG retrieval, and agentic loop behavior.

**Results:**
- 8/8 evaluation cases passed
- 17/17 unit tests passed
- Average top-1 confidence: ~0.82
- Guardrail correctly blocked all invalid energy values
- Consistency check: identical results across repeated runs with the same profile
- Edge case: unknown genre `zydeco` gracefully returned mood-matched fallbacks with confidence ~0.44

---

## 🔍 Reflection & Ethics

**Limitations and biases:**
- The 20-song catalog heavily skews toward Western, English-language genres. Users whose taste centers on K-pop, Afrobeats, or classical music are underserved.
- Exact-match genre scoring creates hard boundaries: "indie pop" and "pop" score zero genre overlap despite being closely related.
- Genre dominance in the scoring means a wrong-genre song can never outscore a correct-genre song, even if all other attributes are perfect.

**Potential misuse:**
This type of system could amplify filter bubbles — users only hear what they already like, reducing musical discovery. A responsible extension would add a diversity factor (e.g., at least one recommendation from an adjacent genre). Data collection for listening history also raises privacy concerns.

**What surprised me during testing:**
The agentic retry loop almost never triggered for well-represented genres but consistently triggered for niche inputs like `zydeco`. This confirmed that catalog coverage is the biggest reliability risk, not the scoring algorithm itself.

**AI collaboration:**
- *Helpful:* Claude suggested separating the scoring rule from the ranking rule into two distinct components (what it means to score one song vs. what it means to pick the top k from all scores). This made the code significantly more modular and easier to test.
- *Flawed:* Claude initially proposed using cosine similarity on TF-IDF vectors for the RAG retrieval. While technically correct, it required `scikit-learn` as a dependency and was massive overkill for a 17-entry knowledge base. A simple string-key lookup was faster, more transparent, and equally effective here.

---

## 🎥 Demo Walkthrough

> 📹 [Loom video link — add before submission]

The walkthrough demonstrates:
- ✅ End-to-end system run (3 different user profiles)
- ✅ RAG context retrieval behavior
- ✅ Agentic reasoning trace output
- ✅ Guardrail triggering on invalid input
- ✅ Evaluate.py test harness with pass/fail summary

---

## 📁 Repository Structure

```
applied-ai-music-system/
├── src/
│   ├── main.py           # Entry point, demo profiles
│   ├── agent.py          # Agentic planning loop
│   ├── recommender.py    # Scoring + ranking engine
│   ├── retriever.py      # RAG knowledge base retrieval
│   └── user_profile.py   # UserProfile dataclass + validation
├── data/
│   ├── songs.csv         # 20-song catalog
│   └── knowledge_base.txt # RAG knowledge base (genres + moods)
├── tests/
│   └── test_system.py    # 17 unit tests (pytest)
├── assets/
│   └── architecture.png  # System architecture diagram
├── evaluate.py           # Automated test harness
├── model_card.md         # Model card + ethics reflection
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 💼 Portfolio Reflection

This project demonstrates my ability to take a working prototype and evolve it into a production-oriented AI system. I added retrieval augmentation, agentic planning with self-critique, guardrails for input validation, structured logging, and a full automated evaluation harness. Each component is independently testable and could be swapped out without touching the others. As an AI engineer, I want to build systems that are not just functional but explainable, testable, and honest about their limitations.
