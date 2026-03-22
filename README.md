# Knowledge Graphs & LLMs — Assignments

Coursework for the **Knowledge Graphs & Large Language Models** course at AUEB (2025).

The course's practical focus was on building a knowledge graph from scratch and developing a
Retrieval-Augmented Generation (RAG) system that uses the graph as its knowledge source.
Assignments were intentionally kept low in scope so that effort could go into understanding
the core concepts rather than engineering at scale.

---

## Assignments

| # | Title | Focus |
|---|-------|-------|
| [1](./Assignment_1/) | Foundations | Theoretical questions on KGs and LLMs |
| [2](./Assignment_2/) | Ontology Design | RDF/OWL ontology for a movies domain |
| [3](./Assignment_3/) | Entity Extraction | LLM-based NER with dual evaluation strategies |
| [4](./Assignment_4/) | Knowledge Graph QA | Multi-pattern RAG over a Neo4j product graph |

---

## Repository Structure

```
Assignments/
├── Assignment_1/        # Theory & conceptual questions
├── Assignment_2/        # RDF/OWL ontology (movies domain)
├── Assignment_3/        # Entity extraction pipeline + evaluation
├── Assignment_4/        # KG-backed QA system (Neo4j + Ollama)
└── Other/               # Reference materials and sample queries
```

---

## Technology Stack

- **Knowledge Graph**: Neo4j Aura (cloud), RDF/OWL (ontology)
- **LLM Inference**: [Ollama](https://ollama.com/) — all models run locally
- **Models used**: `phi3:medium`, `gemma2:2b`, `nomic-embed-text`
- **Evaluation**: Fuzzy matching, LLM-as-a-judge, RAGAS framework
- **Language**: Python 3.7+, Cypher, Bash

---

## Quick Start

Each assignment folder contains its own README with setup and run instructions.
For the two implemented systems:

- **Assignment 3** — see [Assignment_3/README.md](./Assignment_3/README.md)
- **Assignment 4** — see [Assignment_4/README.md](./Assignment_4/README.md)

The only shared prerequisite is having **Ollama** installed:

```bash
curl -fsSL https://ollama.com/install.sh | sh
```
