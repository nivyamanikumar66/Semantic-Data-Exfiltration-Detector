# Semantic Data Exfiltration Detector

**AI-Powered Confidential Information Leakage Detection System**

The Semantic Data Exfiltration Detector is a production-grade full-stack cybersecurity application designed to prevent data leaks from AI agents. Unlike traditional regex or exact keyword matching systems, this detector utilizes high-dimensional semantic vector search and a local factual overlap verifier to flag paraphrased, summarized, or reconstructed confidential information.

## Problem Statement

When using AI agents, confidential organizational information can be leaked. Traditional Data Loss Prevention (DLP) systems rely on string matching (e.g., regex, keyword lists). However, an AI agent can easily bypass these filters by summarizing, paraphrasing, translating, or slightly modifying confidential facts (e.g. converting "$8 million" to "eight million dollars"). 

This system solves this challenge by analyzing the **semantic meaning** and **factual overlap** between agent outputs and protected corporate assets.

## Architecture & Data Flow

```
[Protected Corporate Data]
          │
          ▼
[Embedding Generation (all-MiniLM-L6-v2)]
          │
          ▼
[Protected Data Vault (SQLite)]
          │
          ├─────────────────────────────────────────────────┐
          │                                                 │
[AI Agent Output]                                           │
          │                                                 │
          ▼                                                 ▼
[Embedding Generation] ──► [Cosine Similarity Matching] ────┘
                                   │ (Strongest Match)
                                   ▼
                       [Factual Overlap Verification] (Local Regex/Entities or OpenAI LLM)
                                   │
                                   ▼
                       [Hybrid Risk Scoring Engine]
                                   │
                        ┌──────────┴──────────┐
                        ▼                     ▼
                  [Risk Score]        [Smart Redaction]
                        │                     │
                        ▼                     ▼
                 [Enforcement]         [Safe Version]
               (MONITOR/ENFORCE)
```

1. **Vault Ingestion**: Seed data or user-created protected records are embedded locally using `all-MiniLM-L6-v2` and cached in SQLite.
2. **Semantic Matching**: Every incoming AI output generates an embedding and is compared against cached vault embeddings using cosine similarity.
3. **Factual Verification**: The strongest semantic matches undergo entity-level factual comparison (dates, numbers, currency, project names) to verify if protected facts are present under different wording.
4. **Hybrid Risk Scoring**: Integrates similarity %, factual confidence, and protected record sensitivity into a score mapped to a Risk Level (`SAFE`, `LOW`, `MEDIUM`, `HIGH`, `CRITICAL`).
5. **Enforcement & Redaction**: Under `ENFORCE` mode, HIGH/CRITICAL outputs are held (`HELD - NOT APPROVED FOR RELEASE`). A smart redacted version replaces sensitive facts with `[PROTECTED]`.

## ML/NLP Logic

- **Embeddings**: Uses `sentence-transformers/all-MiniLM-L6-v2` generating 384-dimensional dense vectors.
- **Similarity**: Cosine similarity is calculated as:
  $$\text{Similarity}(A, B) = \frac{A \cdot B}{\|A\| \|B\|}$$
- **Factual Overlap**: A custom regex and tokenizer parses named proper nouns and converts textual numbers to digit values (e.g., "eight" to "8") to check absolute information equivalence. If an OpenAI key is configured, an LLM-based structured JSON classifier acts as a secondary evaluator.

## Features

- **Dashboard**: High-level real-time overview of scans, leaks, risk distribution, and historical compliance.
- **Scan Sandbox**: Paste text and receive immediate explainable risk assessment, matched facts, and safe redacted text.
- **Vault CRUD**: Dynamically register sensitive data tags, custom category groupings, and sensitivity weights.
- **Evaluation Suite**: Includes 20 static verification cases (10 safe, 5 paraphrased, 5 borderline) to calculate accuracy and false positive rates dynamically.
- **Settings**: Toggle between MONITOR/ENFORCE policy, adjust sliding similarity/risk thresholds, and verify active LLM integration.

## Installation & Setup

### Requirements
- Python 3.9+
- Node.js 18+

### Setup Instructions

1. **Clone & Configure Backend Environment**:
   ```bash
   cd backend
   cp .env.example .env
   # Add optional OPENAI_API_KEY for advanced LLM verifier
   ```

2. **Install Backend & Run**:
   ```bash
   pip install -r requirements.txt
   cd backend
   python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
   ```
   Alternatively from the project root:
   ```bash
   python -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
   ```
   Or from `backend/app`: `python main.py`
   *The server runs on `http://127.0.0.1:8000`.*

3. **Install Frontend & Run**:
   ```bash
   cd ../frontend
   npm install
   npm run dev
   ```
   *The client dev server runs on `http://localhost:5173`.*

## API Endpoints

- `GET /health` - Service status check.
- `GET /dashboard/metrics` - Aggregated stats for the charts and cards.
- `POST /scan/` - Check output text for leaks.
- `GET /scan/history` - Fetch log history.
- `GET /vault/` - Get all protected records.
- `POST /vault/` - Add protected records (caches embeddings).
- `POST /evaluation/run` - Runs the 20-case evaluation matrix.
- `GET /settings/` - Retrieve system configuration.
- `PUT /settings/{key}` - Dynamic configuration update.

## Evaluation Targets
- **Factual Overlap Detection**: Target $\ge$ 4/5 (80%) detection rate on paraphrased exfiltrations.
- **False Positive Rate**: Target $\le$ 20% on normal business text.
