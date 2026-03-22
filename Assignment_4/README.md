# Assignment 4 — Knowledge Graph QA System

## Overview

A multi-pattern Retrieval-Augmented Generation (RAG) system that answers natural language
questions about a product catalog stored in a Neo4j knowledge graph. All LLM inference runs
locally via Ollama — no external AI API is required.

This was a low-scope assignment focused on understanding how a knowledge graph can serve as
a structured retrieval backend for an LLM, rather than engineering a production-grade system.

## System Architecture

```
User Question
     │
     ▼
KnowledgeGraphQA Orchestrator
     │
     ├── Pattern 1: Schema-based  → Cypher query generation
     ├── Pattern 2: Similarity-based → Few-shot examples via vector search
     └── Pattern 3: Semantic facts  → Fact retrieval via embeddings
     │
     ▼
Context Merging
     │
     ▼
LLM Answer Generation (phi3:medium via Ollama)
```

### RAG Patterns

| Pattern | Strategy | Description |
|---------|----------|-------------|
| 1 | Schema-based | Converts the question to a Cypher query using the graph schema |
| 2 | Similarity-based | Augments query generation with similar past example questions (dynamic few-shot) |
| 3 | Semantic facts | Retrieves relevant graph facts using vector embeddings as a fallback |

### Knowledge Graph (Neo4j)

- **Nodes**: Product, Category, Manufacturer, Country
- **Relationships**: `BELONGS_TO`, `MANUFACTURED_BY`, `PRODUCED_IN`
- **Properties**: name, price, rating, stock_status, features (sustainable, wireless, …)

## Project Structure

```
Assignment_4/
├── README.md                              # This file
├── REPORT.md                              # Detailed system and evaluation report
├── populate_neo4j_graph.cypher            # Cypher script to populate the Neo4j database
├── setup_vector_indexes.py                # Creates vector indexes for Patterns 2 & 3
└── qa_app/
    ├── requirements.txt                   # Python dependencies
    ├── .env.example                       # Environment variable template
    ├── .env                               # Your credentials (NOT committed)
    ├── run_qa_system.py                   # CLI entry point
    ├── qa_system.py                       # Core orchestrator
    └── managers/
    │   ├── neo4j_manager.py              # Graph DB operations
    │   ├── prompt_manager.py             # LLM prompt construction
    │   ├── embedding_manager.py          # Vector embedding generation
    │   └── vector_store_manager.py       # Similarity search
    └── evaluation/
        ├── run_evaluation.py             # Generate answers for 25 standard questions
        ├── run_adversarial_evaluation.py # Generate answers for 5 adversarial questions
        ├── evaluate_answers.py           # RAGAS metrics on standard answers
        ├── evaluate_adversarial.py       # RAGAS + robustness metrics on adversarial answers
        └── evaluation_dataset/           # 30 JSON files with questions and ground truth
```

## Setup Guide

### Prerequisites

- Python 3.7+
- A free [Neo4j Aura](https://neo4j.com/cloud/aura/) instance
- [Ollama](https://ollama.com/) installed and running locally

### 1. Install Ollama and pull models

```bash
curl -fsSL https://ollama.com/install.sh | sh

ollama pull phi3:medium        # Main LLM (~7.9 GB)
ollama pull gemma2:2b          # Evaluation LLM (~1.6 GB)
ollama pull nomic-embed-text   # Embedding model
```

### 2. Set up Neo4j Aura

1. Create a free instance at https://neo4j.com/cloud/aura/
2. Note your connection URI, username, and password
3. In Neo4j Browser, run the contents of `populate_neo4j_graph.cypher` to load the product graph

### 3. Configure environment variables

```bash
cd qa_app/
cp .env.example .env
# Edit .env and fill in your Neo4j URI and password
```

### 4. Install Python dependencies

```bash
pip install -r qa_app/requirements.txt
```

### 5. Create vector indexes

```bash
python3 setup_vector_indexes.py
```

This embeds the example questions (Pattern 2) and graph facts (Pattern 3) into Neo4j vector indexes.

## Running the QA System

All commands must be run from inside the `qa_app/` directory.

```bash
cd qa_app/

# Ask a single question
python3 run_qa_system.py "What products are made in Germany?"
```

## Running the Evaluation

All evaluation scripts must also be run from inside `qa_app/`.

```bash
cd qa_app/

# Generate answers (full run or a subset)
python3 evaluation/run_evaluation.py                  # all 25 questions
python3 evaluation/run_evaluation.py --range 1-5      # questions 1-5 only
python3 evaluation/run_evaluation.py -q q01 q02       # specific questions

python3 evaluation/run_adversarial_evaluation.py               # all 5
python3 evaluation/run_adversarial_evaluation.py --range 1-3

# Evaluate results
python3 evaluation/evaluate_answers.py
python3 evaluation/evaluate_adversarial.py

# Recalculate overall metrics without re-running questions
python3 evaluation/evaluate_answers.py --calculate-only
```

> **Note**: Each question requires multiple LLM calls via Ollama and can be slow. Pre-generated
> results are included in `rag_answers/` so you can run `--calculate-only` without re-running everything.
>
> You may see warnings like `Failed to parse output. Returning None.` from RAGAS — these are
> harmless; wait for the evaluation to finish and check the final JSON output.

Results are saved to `qa_app/rag_answers/` as JSON files.

### Evaluation Coverage

- **25 standard questions**: rating-based, price-based, feature-based, category-based, compound
- **5 adversarial questions**: negation, synonym paraphrasing, typos, semantic ambiguity, compound logic
- **Metrics**: RAGAS (Answer Correctness, Relevancy, Faithfulness, Context metrics) + custom robustness scores

## Evaluation Results

### Standard Evaluation (25 Questions)

| Metric | Score |
|--------|-------|
| Answer Correctness | 0.568 |
| Answer Relevancy | 0.603 |
| Faithfulness | 0.795 |
| Context Relevancy | 0.219 |
| Context Recall | 0.980 |
| Context Precision | 0.875 |

**Answer Relevancy by Category**

| Category | Answer Relevancy |
|----------|-----------------|
| Attribute based | 0.881 |
| Certification based | 0.851 |
| Material based | 0.838 |
| Availability based | 0.776 |
| Price based | 0.681 |
| Category based | 0.673 |
| Feature based | 0.475 |
| Brand based | 0.452 |
| Rating based | 0.526 |
| Combined / Origin based | 0 |

**Answer Relevancy by Difficulty**

| Difficulty | Answer Relevancy |
|------------|-----------------|
| Easy | 0.631 |
| Medium | 0.455 |

### Adversarial Evaluation (5 Questions)

| Metric | Score |
|--------|-------|
| Robustness Score | 0.95 |
| Answer Correctness | 0.434 |
| Answer Relevancy | 0.606 |
| Faithfulness | 0.633 |
| Context Relevancy | 0.123 |
| Context Recall | 0.832 |
| Context Precision | 0.393 |

**Robustness by Adversarial Type**

| Adversarial Type | Robustness Score | Answer Correctness |
|-----------------|------------------|--------------------|
| Negation | 1.00 | 0.188 |
| Synonym Paraphrase | 1.00 | 0.465 |
| Spelling Errors | 1.00 | 0.785 |
| Semantic Ambiguity | 0.75 | 0.182 |
| Compound Logical Conditions | 1.00 | 0.548 |

## Dependencies

```
neo4j==6.0.3
requests==2.31.0
python-dotenv==1.0.0
ragas==0.1.9
langchain-core==0.2.20
langchain-ollama==0.1.1
```

## Notes

- The `rag_answers/` directory is not committed — it is generated by running the evaluation scripts.
- The `.env` file is not committed. Use `.env.example` as a template.
- For architecture and evaluation details, see [REPORT.md](./REPORT.md).
