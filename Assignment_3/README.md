# Assignment 3 — Entity Extraction and Evaluation System

This was a low-scope assignment focused on understanding how LLMs can be used for Named Entity
Recognition (NER), and how to evaluate extraction quality with both rule-based and LLM-based
approaches. The extracted entities (brands and products) are the kind of nodes that would
populate a product knowledge graph.

---

## Overview

This project implements an LLM-based entity extraction system for Brand and Product entities, along with two evaluation approaches: hard-coded fuzzy matching and LLM-as-a-judge semantic evaluation.

## Project Structure

```
Assignment_3/
├── README.md                          # This file
├── commands_used.sh                   # Installation and setup commands
└── main/                              # Main implementation directory
    ├── entity_extractor.py            # Core extraction engine
    ├── evaluate_extractor.py          # Hard-coded evaluation logic
    ├── llm_judge.py                   # LLM-based semantic evaluation
    ├── run_all.sh                     # Pipeline execution script
    ├── evaluation_texts/              # Evaluation dataset
    │   └── evaluation_dataset.py      # Ground truth data (11 texts)
    └── output_files/                  # Generated results (created at runtime)
        ├── extraction_results.txt     # Human-readable extraction output
        ├── extraction_results.json    # Machine-readable extraction output
        ├── evaluation_results.txt     # Hard-coded evaluation results
        └── llm_judge_results.txt      # LLM judge evaluation results
```

## System Architecture

### 1. Entity Extractor (`main/entity_extractor.py`)

**Purpose**: Extract Brand and Product entities from text using a local LLM (phi3:medium by default).

**Key Design Decisions**:

- **Model Choice**: Uses `phi3:medium` as default (7.9GB) for excellent instruction following and structured output generation
- **Dual Output Format**: Saves both `.txt` (human-readable) and `.json` (machine-readable) files
  - **Why both?**: Non-technical reviewers need readable text format, while evaluation programs need structured JSON
- **Validation Layer**: Verifies extracted terms exist in source text (case-insensitive substring matching)
  - **Why?**: Prevents LLM hallucinations like extracting "iPhone 14" when text only mentions "iPhone"
- **Deduplication**: Removes duplicate entities using case-insensitive comparison
- **Source Text Indexing**: Each entity tracks which text it came from (`source_text_index`)

**Key Functions**:

```python
def extract_entities(texts: List[str], model: str) -> List[Dict]:
    """
    Main extraction logic:
    1. Sends prompt to LLM via ollama
    2. Parses JSON response (handles markdown wrapping)
    3. Validates terms exist in source text
    4. Returns list of {term, class, source_text_index}
    """

def save_review_file(entities: List[Dict], texts: List[str], output_file: str):
    """
    Creates human-readable report:
    - Shows each text with extracted entities below it
    - Groups entities by class (Brand/Product)
    - Includes summary section at end
    """

def process_texts(texts: List[str], model: str) -> List[Dict]:
    """
    Main pipeline:
    1. Extract entities
    2. Save .txt file for humans
    3. Save .json file for programs
    """
```

**Usage**:
```bash
# Use evaluation dataset
python3 entity_extractor.py --dataset

# Process custom texts
python3 entity_extractor.py "Apple released iPhone" "Samsung Galaxy S23"

# Use different model
python3 entity_extractor.py --dataset --model qwen2.5:7b
```

**Extraction Prompt Design**:
- Emphasizes extracting ONLY exact substrings from input text
- Explicitly prohibits normalization or term invention
- Requests pure JSON output (no markdown, no explanation)
- Temperature set to 0 for deterministic results

### 2. Evaluation Dataset (`main/evaluation_texts/evaluation_dataset.py`)

**Purpose**: Provide ground truth data for measuring extraction system performance.

**Dataset Characteristics**:
- **Size**: 11 texts covering diverse domains
- **Entities**: 11 brands, 15 products (26 total entities)
- **Sources**: Mix of technology, entertainment, automotive domains
- **Variant Handling**: Multiple acceptable forms per entity (e.g., ["iPhone", "iPhones"])

**Key Design Decisions**:

- **Variant Lists**: Each entity can have multiple ground truth forms
  - **Why?**: Real-world texts use plural forms, abbreviations, full names
  - **Example**: `"brands": ["Apple"]` vs `"products": ["iPhone", "iPhones"]`
- **One Entity Per Type**: All variants treated as single entity for evaluation
  - **Why?**: Finding "iPhone" OR "iPhones" should count as ONE success, not penalize for not finding both

**Data Format**:
```python
{
    "id": 1,
    "text": "Apple launched a new series of iPhones...",
    "brands": ["Apple"],           # Single acceptable form
    "products": ["iPhone", "iPhones"],  # Multiple acceptable forms
    "source": "https://..."
}
```

### 3. Hard-Coded Evaluator (`main/evaluate_extractor.py`)

**Purpose**: Measure extraction performance using fuzzy string matching logic.

**Key Design Decisions**:

- **Fuzzy Matching**: Uses `terms_match()` function with three strategies:
  1. **Exact match**: After normalization (lowercase, special char removal)
  2. **Substring match**: One term contains the other
  3. **Word overlap**: ≥50% shared words for multi-word terms

  **Why fuzzy?**: Handles real-world variations:
  - Special characters: "LEGO®" matches "LEGO"
  - Substrings: "Star Wars" matches "LEGO Star Wars Death Star"
  - Plural forms: "iPhone" matches "iPhones"

- **Normalization**: Removes ®™© symbols, converts to lowercase, normalizes whitespace
  - **Why?**: These variations shouldn't affect entity identity

- **One-Entity-Per-Type Rule**: Treats all brand variants as ONE entity, all product variants as ONE entity
  - **Why?**: Reflects realistic evaluation - finding ANY variant = success
  - **Implementation**: Sets boolean flags `brand_found`, `product_found` instead of counting individual matches

**Metrics Calculation**:

```python
# Ground truth: 1 brand entity (even if multiple variants listed)
has_brand_gt = len(ground_truth_raw["brands"]) > 0
total_gt_entities = (1 if has_brand_gt else 0) + (1 if has_product_gt else 0)

# True Positives: Found the brand entity AND/OR product entity
tp = (1 if brand_found else 0) + (1 if product_found else 0)

# False Negatives: Ground truth entities we didn't find
fn = total_gt_entities - tp

# False Positives: Predictions that didn't match any ground truth
fp = len(predictions) - len(matched_predictions)
```

**Output**: Saves detailed per-text results and overall metrics to `evaluation_results.txt`

### 4. LLM Judge (`main/llm_judge.py`)

**Purpose**: Evaluate extractions using LLM semantic understanding instead of hard-coded rules.

**Key Design Decisions**:

- **Semantic Matching**: Uses LLM to judge if predicted entity matches any ground truth variant
  - **Why?**: Can understand semantic equivalence beyond string matching
  - **Example**: Can recognize "PS5" matches "PlayStation 5" even though substring match fails

- **Judge Prompt Design**:
  - Provides clear examples of MATCH vs NO_MATCH cases
  - Uses examples NOT in test set to avoid data leakage
  - Requests binary response: "MATCH" or "NO_MATCH"
  - Temperature 0 for consistency

- **Same Evaluation Logic**: Uses identical one-entity-per-type rule as hard-coded evaluator
  - **Why?**: Ensures fair comparison between evaluation methods

**Judge Prompt Examples** (safe, not from test set):
```
Examples of matches:
- "MacBook" matches ["MacBook", "MacBooks"] (singular/plural)
- "Coca-Cola" matches ["Coca Cola", "Coke"] (variants, abbreviations)
- "Windows" matches ["Microsoft Windows 11"] (substring)
- "BMW" matches ["BMW®"] (with/without symbols)

Examples of non-matches:
- "Honda" does NOT match ["Toyota"]
- "Galaxy S23" does NOT match ["Galaxy"] if "S23" doesn't exist in text
```

**Advantages over Hard-Coded Logic**:
- Understands abbreviations (PS5 = PlayStation 5)
- Recognizes brand-product relationships (iPhone belongs to Apple)
- Can reason about context and semantic equivalence
- More robust to naming variations

**Output**: Saves per-text judgments and overall metrics to `llm_judge_results.txt`

### 5. Pipeline Script (`main/run_all.sh`)

**Purpose**: Execute complete evaluation pipeline in correct order.

**Why Simple Design?**:
- No error handling or verbose logging
- Just three sequential commands
- Easy to understand and modify
- Fails fast if any step has issues

```bash
#!/bin/bash

python3 entity_extractor.py --dataset
python3 evaluate_extractor.py
python3 llm_judge.py
```

**Execution Order**:
1. **Extract**: Generate `extraction_results.json` and `extraction_results.txt`
2. **Hard-coded Eval**: Read JSON, evaluate with fuzzy matching
3. **LLM Judge**: Read JSON, evaluate with semantic understanding

## Development Process

### Phase 1: Basic Extraction (Initial Implementation)

**Challenge**: Initial implementation returned empty `[]` results

**Root Causes Identified**:
1. Silent error handling (no visibility into failures)
2. LLM wrapping JSON in markdown code blocks
3. No validation of ollama service availability

**Solutions Implemented**:
- Added debug output showing raw LLM responses
- Implemented markdown stripping logic
- Added error messages for ollama connection issues
- Added JSON parsing error handling

### Phase 2: Model Selection

**Constraint**: Maximum 8GB RAM for model

**Models Evaluated**:
- `qwen2.5:7b` (~4.5GB) - Best for structured output
- `gemma2:9b` (~5.5GB) - Best overall balance
- `phi3:medium` (~7.9GB) - Excellent instruction following ✓ **Selected as default**
- `llama3.1:8b` (~4.7GB) - Improved version of llama3

**Decision**: `phi3:medium` chosen for superior instruction following and JSON generation

### Phase 3: Output Format Design

**Initial Approach**: JSON-only output

**User Feedback**: "JSON is not easily reviewed by someone with no knowledge of what a json is"

**Solution**: Dual output system
- `extraction_results.txt` - Human-readable with context
- `extraction_results.json` - Machine-readable for programs

**Benefit**: Satisfies both audiences without compromise

### Phase 4: Evaluation Metric Design

**Initial Approach**: Count each variant as separate entity

**User Feedback**: "If it finds at least one of the choices it counts as correct"

**Rationale**:
- Realistic evaluation approach
- Avoids penalizing extractor for finding "iPhone" instead of "iPhones"
- Reflects real-world use case: finding the entity is what matters

**Implementation**: Boolean flags per entity type, not variant counting

### Phase 5: Hallucination Prevention

**Challenge**: LLM sometimes extracted terms not in source text

**Example**: Extracting "iPhone 14" when text only mentions "iPhone"

**Solution**: Validation layer
```python
if term.lower() in text.lower():
    all_entities.append(entity)
else:
    print(f"Skipping '{term}' - not found in source text")
```

**Trade-off**: May reject valid extractions with slight variations, but prevents hallucinations

### Phase 6: Fuzzy Matching Implementation

**Challenge**: Exact string matching too strict for real-world variations

**Requirements**:
- Handle special characters (LEGO® vs LEGO)
- Handle substrings (Star Wars in "LEGO Star Wars Death Star")
- Handle plural forms (iPhone vs iPhones)

**Solution**: Three-tier matching strategy
1. Normalized exact match
2. Substring containment
3. Word overlap threshold (50% for multi-word terms)

**Result**: Robust matching without being overly permissive

### Phase 7: LLM Judge Development

**Goal**: Compare semantic understanding vs hard-coded logic

**Challenge**: Avoiding data leakage in prompt examples

**Initial Issue**: Used test set examples (iPhone, LEGO, PlayStation)

**User Feedback**: "Those are found directly in the test set. We do not want to influence the LLM"

**Solution**: Replaced with safe examples not in dataset (MacBook, Coca-Cola, BMW, Windows)

### Phase 8: File Organization

**Evolution**:
1. All files in root directory
2. Created `main/` folder for Python scripts
3. Moved evaluation dataset to `main/evaluation_texts/`
4. Created `output_files/` for generated results

**Benefit**: Clean separation of source code, data, and outputs

## Evaluation Results

### System Performance (phi3:medium)

**Hard-Coded Fuzzy Matching Evaluation**:
- **Precision**: 94.12%
- **Recall**: 72.73%
- **F1-Score**: 82.05%
- **True Positives**: 16
- **False Positives**: 1
- **False Negatives**: 6

**LLM Judge Evaluation** (phi3:medium as judge):
- **Precision**: 94.12%
- **Recall**: 72.73%
- **F1-Score**: 82.05%
- **Agreement with Hard-Coded Logic**: Exact same results — both methods agreed on every judgment

### Performance Characteristics

**Extraction Speed**: ~2-5 seconds per text (phi3:medium)

**Memory Usage**: ~8GB RAM during extraction

**Accuracy Characteristics**:
- Conservative extraction (high precision expected)
- May miss some implicit references (recall challenge)
- Strong on explicit brand/product mentions

## Usage Instructions

### Installation

```bash
# Install ollama
curl -fsSL https://ollama.com/install.sh | sh

# Pull models (choose one or more)
ollama pull phi3:medium      # Default, 7.9GB - Excellent instruction following
ollama pull qwen2.5:7b       # 4.5GB - Best for structured output
ollama pull gemma2:9b        # 5.5GB - Best overall balance
ollama pull llama3.1:8b      # 4.7GB - Improved version
```

### Running the System

```bash
cd main/

# Run complete pipeline
bash run_all.sh

# Or run components individually:
python3 entity_extractor.py --dataset
python3 evaluate_extractor.py
python3 llm_judge.py
```

### Custom Text Extraction

```bash
# Single text
python3 entity_extractor.py "Apple released the new iPhone 15"

# Multiple texts
python3 entity_extractor.py "Apple iPhone" "Samsung Galaxy" "Tesla Model 3"

# Different model
python3 entity_extractor.py --dataset --model qwen2.5:7b
```

### Output Files

After running the pipeline, check `main/output_files/`:

1. **extraction_results.txt** - Review extractions by text
2. **extraction_results.json** - Structured data for programs
3. **evaluation_results.txt** - Hard-coded evaluation metrics
4. **llm_judge_results.txt** - LLM judge metrics and comparison

## Design Philosophy

### Simplicity First
- Clear, readable code over clever abstractions
- Simple bash script over complex orchestration
- Straightforward evaluation logic over sophisticated algorithms

### Dual Audiences
- **Human reviewers**: Readable text output with context
- **Programs**: Clean JSON for automated evaluation
- Neither audience compromised for the other

### Robustness
- Validation at extraction time (term exists in text)
- Fuzzy matching for real-world variations
- Duplicate removal for clean results
- Error messages guide troubleshooting

### Transparency
- All evaluation logic explicit and inspectable
- Both hard-coded and LLM approaches for comparison
- Detailed per-text results for debugging
- Source tracking for every extracted entity

## Limitations and Future Work

### Current Limitations

1. **Conservative Extraction**: May miss implicit references or complex product names
2. **Binary Classification**: Only handles Brand and Product (not other entity types)
3. **English Only**: No multilingual support
4. **Local Inference**: Requires ollama setup, not cloud-based
5. **Small Dataset**: 11 texts may not capture full variation

### Potential Improvements

1. **Expand Dataset**: Add more texts covering diverse domains and languages
2. **Multi-Class Support**: Add Location, Person, Organization entities
3. **Confidence Scores**: Track LLM confidence in extractions
4. **Active Learning**: Use disagreements between judges to improve prompts
5. **Benchmark Comparison**: Compare against established NER systems
6. **Cross-Model Evaluation**: Test multiple judge models for consistency
7. **Error Analysis**: Systematic categorization of false positives/negatives

## Technical Requirements

- Python 3.7+
- ollama installed and running
- 8GB+ RAM recommended
- 10GB+ disk space for models

## License

Educational project for Knowledge Graphs & LLMs course.

## Authors

Assignment 3 - Entity Extraction and Evaluation System
