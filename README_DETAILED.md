Introduction

This project is a hybrid, multilingual threat analysis platform focused on Pakistan-specific contexts. It aggregates multiple models (lexicon rules, embeddings, NER/patterns, anomaly detection, and optionally XLM-R classification) and a core engine that combines keyword/pattern analysis, sentiment indicators, and risk factors to produce an overall threat level and confidence.

Why It’s Used / Use Cases

- Monitoring social media/text streams for violence incitement, fraud/scam signals, toxic/hate content, and benign/non-threatening content.
- Pakistan-focused policy and safety analysis with domain-specific patterns (anti-military, anti-government, separatist, terrorism support).
- Auditable, explainable threat detection using rule hits, entities, and similarity prototypes.
 
Why Pakistan Needs This / Benefits

- Domain alignment: Built around Pakistan‑specific threat categories and multilingual content.
- Explainability: Produces rule/entity hits and similarity evidence for transparent decisions.
- Low‑resource: CPU‑friendly components for broad deployment across institutions.
- Compliance support: Adaptable to local policy/regulatory requirements for analysis and reporting.
- Education and research: A practical stack for universities and labs to study safety signals.

Model Overview (What Each Model Does)

- `m1_xlmr_classifier.py` (XLM-R Classifier)
  - Purpose: Multilingual text classification into A/B/C/D.
  - Mechanism: Uses `xlm-roberta-base` embeddings with a small MLP head; optimized for CPU. Falls back to zero-shot pipeline if load fails.

- `m2_rules.py` (Rules-Based Detector)
  - Purpose: Precise lexicon and pattern hits across English/Urdu/Roman Urdu.
  - Mechanism: Aho-Corasick (if available) or regex matching; weighted scores for exact/partial/context and language bonuses; returns per-class threat scores and rule hits.

- `m3_embeddings.py` (Semantic Intent Matcher)
  - Purpose: Semantic similarity to class prototypes for robust intent matching.
  - Mechanism: Sentence-transformers embeddings and cosine similarity to prototype sets; caches embeddings.

- `m5_entities.py` (Entities/Pattern Detector)
  - Purpose: Detect risk-bearing entities (financial, weapons, personal info, drugs, hate, locations).
  - Mechanism: Regex-based detection (optional spaCy NER). Aggregates entity weights to boost A/B/C scores and returns explanations.

- `m6_anomaly.py` (Anomaly Detector)
  - Purpose: Flag outliers and suspicious text based on statistical patterns.
  - Mechanism: Isolation Forest and One-Class SVM over TF-IDF and handcrafted features; PCA and scaling.

Detailed Model Functions (Step‑by‑Step)

- `m1_xlmr_classifier` (how it works):
  - Normalizes text and feeds it to XLM‑R to get a sentence embedding.
  - A small MLP maps the embedding to four logits; the highest logit becomes the label.
  - If XLM‑R cannot load, a zero‑shot pipeline is used as a fallback.

- `m2_rules` (how it works):
  - Builds a pattern index (Aho‑Corasick if available) per language and category.
  - Scores exact matches higher than partial matches; boosts when contextual terms appear.
  - Sums per‑class scores and returns detailed hits for explainability.

- `m3_embeddings` (how it works):
  - Embeds input text via a sentence transformer.
  - Computes cosine similarity against prototype examples for A/B/C/D.
  - Picks the label with the highest similarity and provides similarity evidence.

- `m5_entities` (how it works):
  - Applies regex (and optional spaCy) to detect entities like card numbers, bank accounts, weapons, personal data, drugs, hate targets, and locations.
  - Aggregates entity‑specific weights to boost Fraud (B), Violence (A), and Toxic (C) scores.
  - Returns which entities were found and why they matter.

- `m6_anomaly` (how it works):
  - Extracts features: TF‑IDF plus simple text stats (length, word count, entropy, URL/email patterns).
  - Fits or uses anomaly models to flag unusual samples (unsupervised).
  - Helps catch novel or obfuscated threats beyond keyword lists.

Core Threat Engine

- File: `src/core/threat_detection_engine.py`
- Combines: lexicon/pattern hits, Pakistan-specific categories, sentiment indicators, and risk factors into `threat_level` and `confidence_score`.
- Provides: Detailed analysis records, categories hit, and contributing factors.

Datasets and Accuracy (Actual Information Only)

- Central training datasets: Not included.
- Persisted databases: `data/pakistan_security.db`, `data/dark_watch.db` store keywords/analysis data, not training corpora for models.
- Accuracy/metrics: Not documented in the repository.

How to Run

1) Install dependencies
   - `pip install -r pakistan_security_project/requirements.txt`

2) Launch the UI
   - `streamlit run pakistan_security_project/main.py`

How to Use (Programmatic)

- Example:
  - `from pakistan_security_project.src.core.threat_detection_engine import ThreatDetectionEngine`
  - `engine = ThreatDetectionEngine()`
  - `result = engine.analyze_comment("death to the government", metadata={"source":"social"})`
  - `result` includes `threat_level`, `confidence_score`, and detailed breakdowns.

File Paths

- Entry point: `pakistan_security_project/main.py`
- Requirements: `pakistan_security_project/requirements.txt`
- Config: `pakistan_security_project/config/`
- Docs: `pakistan_security_project/docs/`
- Models: `pakistan_security_project/src/models/`
- Core engine: `pakistan_security_project/src/core/threat_detection_engine.py`

Limitations

- No documented datasets or accuracy metrics in the repository.
- Capabilities vary if optional dependencies (Aho-Corasick, spaCy) are absent.
- Mixed modeling styles without ensemble calibration metrics.

Simple Usage Guide

- UI:
  - `streamlit run pakistan_security_project/main.py`
  - Enter text/comments and review the reported `threat_level` and `confidence_score` alongside detailed analysis.
- Programmatic:
  - `from pakistan_security_project.src.core.threat_detection_engine import ThreatDetectionEngine`
  - `engine = ThreatDetectionEngine()`
  - `result = engine.analyze_comment("death to the government", metadata={"source":"social"})`
  - Inspect `result["threat_level"]`, `result["confidence_score"]`, and `result["analysis_details"]`.

Examples (Illustrative)

- Example call:
  - Input: `"We should attack the convoy tomorrow."`
  - Output shape: `{ "threat_level": x.xx, "confidence_score": y.yy, "categories": [...], "rule_hits": [...], "entities": [...], "sentiment": {...} }`
  - Note: Exact numbers depend on text content, lexicons, and active models.

Suggested Thresholds

- Consider operational tiers for `threat_level` and `confidence_score` (example starting points):
  - Critical: `threat_level ≥ 0.80` and `confidence_score ≥ 0.80` → immediate escalation.
  - High: `0.60–0.80` → prioritize review.
  - Medium: `0.40–0.60` → triage and monitor.
  - Low: `< 0.40` → log only or dismiss if benign.