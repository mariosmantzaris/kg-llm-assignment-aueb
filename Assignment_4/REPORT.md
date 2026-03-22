# Knowledge Graph QA System Report

## System Architecture

### Overview
A multi-pattern Retrieval-Augmented Generation (RAG) system that answers natural language questions about products using a Neo4j knowledge graph and local LLMs via Ollama.

### Core Components

**1. Knowledge Graph (Neo4j)**
- Stores product catalog with entities: Products, Categories, Manufacturers, Countries
- Relationships: BELONGS_TO, MANUFACTURED_BY, PRODUCED_IN
- Properties: name, price, rating, stock_status, features (sustainable, wireless, etc.)

**2. RAG Patterns**
- **Pattern 1 (Schema-based)**: Converts questions to Cypher queries using graph schema
- **Pattern 2 (Similarity-based)**: Enhances query generation with similar example questions (dynamic few-shot)
- **Pattern 3 (Semantic facts)**: Retrieves relevant facts using vector embeddings as fallback

**3. Retrieval Strategies**
- Pattern 1 only (baseline)
- Pattern 1 + 2 (schema + examples)
- Pattern 1 + 3 (schema + semantic fallback)
- All patterns parallel (merge contexts)
- All patterns fallback (default)

**4. Technology Stack**
- Neo4j Aura for graph database
- Ollama (phi3:medium for generation, nomic-embed-text for embeddings)
- Python with neo4j driver

## Development Process

### Phase 1: Data Setup
1. Populated Neo4j graph with product catalog using `populate_neo4j_graph.cypher`
2. Created vector indexes for Pattern 2 (question embeddings) and Pattern 3 (fact embeddings) using `setup_vector_indexes.py`

### Phase 2: System Implementation
1. Implemented manager modules:
   - `Neo4jManager`: Graph operations and schema retrieval
   - `PromptManager`: LLM prompt generation and response handling
   - `EmbeddingManager`: Vector embedding generation
   - `VectorStoreManager`: Vector similarity search for patterns 2 & 3

2. Implemented `KnowledgeGraphQA` orchestrator supporting multiple RAG patterns and strategies

### Phase 3: Evaluation Framework
1. Created 25 standard questions covering:
   - Rating-based queries
   - Price-based queries
   - Feature-based queries (materials, properties)
   - Category-based queries
   - Compound queries (multiple constraints)

2. Created 5 adversarial questions testing:
   - Negation logic
   - Synonym paraphrasing
   - Spelling errors/typos
   - Semantic ambiguity
   - Compound logical conditions

### Phase 4: Evaluation Implementation
1. Implemented evaluation scripts:
   - `run_evaluation.py`: Generates answers for 25 standard questions using the QA system
   - `run_adversarial_evaluation.py`: Generates answers for 5 adversarial questions
   - `evaluate_answers.py`: Evaluates standard answers using RAGAS framework metrics
   - `evaluate_adversarial.py`: Evaluates adversarial answers using RAGAS + custom robustness metrics

2. Integrated RAGAS framework for comprehensive evaluation:
   - Answer Correctness, Answer Relevancy, Faithfulness
   - Context Relevancy, Context Recall, Context Precision
   - Integration with Ollama LLM for local evaluation

## System Pipeline

### Setup (One-Time)
1. **Populate Neo4j Database**: Run `populate_neo4j_graph.cypher` to create product graph
2. **Create Vector Indexes**: Run `setup_vector_indexes.py` to create embeddings for Patterns 2 & 3
3. **Install Dependencies**: Install required packages from `qa_app/requirements.txt`

### Question Answering Pipeline
1. **Input**: User provides natural language question
2. **KnowledgeGraphQA Orchestrator**: 
   - Selects retrieval strategy (default: all patterns fallback)
   - Coordinates pattern execution
3. **RAG Pattern Execution**:
   - **Pattern 1**: Retrieves graph schema, generates Cypher query
   - **Pattern 2**: Finds similar example questions via vector search
   - **Pattern 3**: Retrieves semantic facts via vector embeddings
4. **Context Merging**: Combines retrieved facts from active patterns
5. **LLM Generation**: Uses Ollama (phi3:medium) to generate final answer from context
6. **Output**: Returns answer with metadata (query, facts, patterns used)

### Evaluation Pipeline
1. **Generate Answers**: 
   - `run_evaluation.py` or `run_adversarial_evaluation.py` processes all questions
   - Each question goes through the QA pipeline
   - Results saved to `qa_app/rag_answers/` as JSON files
2. **Evaluate Results**:
   - `evaluate_answers.py` analyzes standard answers with RAGAS metrics
   - `evaluate_adversarial.py` analyzes adversarial answers with RAGAS + robustness checks
   - Generates aggregate statistics and detailed reports

## Evaluation Results

### Standard Evaluation (25 Questions)

**Overall Performance**
- Total Questions: 25

**RAGAS Metrics**
- Answer Correctness: 0.568
- Answer Relevancy: 0.603
- Faithfulness: 0.795
- Context Relevancy: 0.219
- Context Recall: 0.980
- Context Precision: 0.875

**Performance by Category (Answer Relevancy)**
| Category | Answer Relevancy |
|----------|-----------------|
| attribute_based | 0.881 |
| certification_based | 0.851 |
| material_based | 0.838 |
| availability_based | 0.776 |
| price_based | 0.681 |
| category_based | 0.673 |
| feature_based | 0.475 |
| brand_based | 0.452 |
| rating_based | 0.526 |
| combined / origin_based | 0 |

**Performance by Difficulty (Answer Relevancy)**
| Difficulty | Answer Relevancy |
|------------|-----------------|
| easy | 0.631 |
| medium | 0.455 |

### Adversarial Evaluation (5 Questions)

**Robustness Performance**
- Total Adversarial Questions: 5
- Average Robustness Score: 0.95

**RAGAS Metrics (Applied to Adversarial Questions)**
- Answer Correctness: 0.434
- Answer Relevancy: 0.606
- Faithfulness: 0.633
- Context Relevancy: 0.123
- Context Recall: 0.832
- Context Precision: 0.393

**Robustness by Adversarial Type**
| Adversarial Type | Robustness Score | Answer Correctness |
|-----------------|------------------|--------------------|
| negation | 1.00 | 0.188 |
| synonym_paraphrase | 1.00 | 0.465 |
| spelling_errors | 1.00 | 0.785 |
| semantic_ambiguity | 0.75 | 0.182 |
| compound_logical_conditions | 1.00 | 0.548 |

## Evaluation Metrics

**RAGAS Framework Metrics (Standard & Adversarial)**
- **Answer Correctness**: Semantic similarity between predicted and ground truth answers
- **Answer Relevancy**: How well the answer addresses the question asked
- **Faithfulness**: Whether the answer is grounded in the retrieved context (hallucination detection)
- **Context Relevancy**: Relevance of retrieved context to the question
- **Context Recall**: Coverage of ground truth information in retrieved context
- **Context Precision**: Precision of retrieved context (relevant vs irrelevant facts)

**Custom Robustness Metrics (Adversarial Only)**
- **Robustness Score**: Aggregate score based on type-specific checks (0-1)
- **Query Generated**: Whether valid Cypher query was produced
- **Facts Retrieved**: Whether relevant facts were found
- **Type-Specific Checks**:
  - Negation: Handles NOT logic correctly
  - Synonym/Paraphrase: Understands semantic equivalence
  - Spelling Errors: Resilient to typos
  - Semantic Ambiguity: Acknowledges or interprets ambiguity
  - Compound Logic: Handles multiple AND conditions

## Running the Evaluation

```bash
# Run standard evaluation
python3 qa_app/evaluation/run_evaluation.py

# Run adversarial evaluation
python3 qa_app/evaluation/run_adversarial_evaluation.py

# Evaluate results
python3 qa_app/evaluation/evaluate_answers.py
python3 qa_app/evaluation/evaluate_adversarial.py
```

Results are saved to `qa_app/rag_answers/` with detailed reports in JSON format.
