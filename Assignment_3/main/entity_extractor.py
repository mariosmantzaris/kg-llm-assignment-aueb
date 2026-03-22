"""
Extracts Product and Brand entities from text using LLM (phi3:medium)
"""

import json
import ollama
import os
import argparse
from typing import List, Dict


from evaluation_texts.evaluation_dataset import get_evaluation_texts


EXTRACT_PROMPT = """You are an entity extractor.

Extract ONLY the exact substrings from the input text that are instances of:
- Product (specific product names, e.g., "iPhone", "MacBook Pro")
- Brand (company or manufacturer names, e.g., "Apple", "Samsung")

CRITICAL RULES:
1. Only extract strings that appear EXACTLY as written in the input text
2. Do NOT invent, normalize, or modify any terms
3. Output distinct items only (no duplicates)
4. Return ONLY valid JSON with no markdown, no code blocks, no explanation

OUTPUT FORMAT (JSON array only):
[{{"term": "iPhone", "class": "Product"}}, {{"term": "Apple", "class": "Brand"}}]

If nothing is found, return: []

INPUT TEXT:
{text}

YOUR RESPONSE (JSON only):"""


def extract_entities(texts: List[str], model: str = "phi3:medium") -> List[Dict]:
    """
    Extract Product and Brand entities from one or more texts.

    Args:
        texts: List of text strings to extract entities from
        model: Ollama model to use for extraction

    Returns:
        List of dicts with keys: term, class, source_text_index
    """
    all_entities = []

    for idx, text in enumerate(texts):
        print(f"Processing text {idx + 1}/{len(texts)}...")

        # Call LLM for extraction
        try:
            response = ollama.chat(
                model=model,
                messages=[{"role": "user", "content": EXTRACT_PROMPT.format(text=text)}],
                options={"temperature": 0}
            )
        except Exception as e:
            print(f"Error calling ollama: {e}")
            print(f"Make sure ollama is running and model is available:")
            print(f"ollama pull {model}")
            continue

        # Parse response
        content = response["message"]["content"].strip()

        # Handle markdown-wrapped JSON
        if content.startswith("```"):
            lines = content.split("\n")
            content = "\n".join(lines[1:-1]) if len(lines) > 2 else content
            content = content.replace("```json", "").replace("```", "").strip()

        # Parse JSON
        try:
            entities = json.loads(content)
            if not isinstance(entities, list):
                print(f"Warning: Expected list, got {type(entities)}")
                continue
        except json.JSONDecodeError as e:
            print(f"JSON parsing failed: {e}")
            print(f"Raw output: {content[:200]}...")
            continue

        # Add source text index and validate term exists in text
        for entity in entities:
            if not isinstance(entity, dict):
                continue

            term = entity.get("term", "").strip()
            entity_class = entity.get("class", "").strip()

            if term and entity_class:
                # Verify term exists in source text (case-insensitive)
                if term.lower() in text.lower():
                    all_entities.append({
                        "term": term,
                        "class": entity_class,
                        "source_text_index": idx
                    })
                else:
                    print(f"Skipping '{term}' - not found in source text")

        print(f"Extracted {len(entities)} entities from text {idx + 1}")

    # Remove duplicates (case-insensitive)
    seen = set()
    unique_entities = []
    for entity in all_entities:
        key = (entity["term"].lower(), entity["class"])
        if key not in seen:
            seen.add(key)
            unique_entities.append(entity)

    return unique_entities


def save_review_file(entities: List[Dict], texts: List[str], output_file: str = "extraction_review.txt"):
    """
    Save extraction results to a text file for easy human review.

    Format shows each input text followed by entities extracted from it.
    Non-technical reviewers can easily verify if extractions are correct.

    Args:
        entities: List of extracted entity dicts
        texts: Original source texts
        output_file: Path to output .txt file
    """
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("ENTITY EXTRACTION REVIEW\n")
        f.write(f"Total texts processed: {len(texts)}\n")
        f.write(f"Total distinct entities found: {len(entities)}\n")

        # Process each text
        for idx, text in enumerate(texts):
            f.write(f"\n{'#'*80}\n")
            f.write(f"TEXT #{idx + 1}\n")
            f.write(f"{'#'*80}\n\n")
            f.write(text.strip() + "\n\n")

            # Find entities from this text
            text_entities = [e for e in entities if e["source_text_index"] == idx]

            if text_entities:
                f.write(f"EXTRACTED ENTITIES FROM TEXT #{idx + 1}:\n")
                f.write("-" * 80 + "\n\n")

                # Group by class
                by_class = {}
                for entity in text_entities:
                    entity_class = entity["class"]
                    if entity_class not in by_class:
                        by_class[entity_class] = []
                    by_class[entity_class].append(entity["term"])

                # Display each class
                for entity_class in sorted(by_class.keys()):
                    f.write(f"{entity_class}:\n")
                    for term in by_class[entity_class]:
                        f.write(f"  - {term}\n")
                    f.write("\n")
            else:
                f.write(f"No entities extracted from this text.\n\n")

        # Summary section at the end
        f.write("SUMMARY - ALL EXTRACTED ENTITIES\n")

        # Group all entities by class
        all_by_class = {}
        for entity in entities:
            entity_class = entity["class"]
            if entity_class not in all_by_class:
                all_by_class[entity_class] = []
            all_by_class[entity_class].append(entity["term"])

        for entity_class in sorted(all_by_class.keys()):
            f.write(f"{entity_class} ({len(all_by_class[entity_class])} found):\n")
            for term in all_by_class[entity_class]:
                f.write(f"  - {term}\n")
            f.write("\n")

        f.write("END OF REVIEW\n")


def process_texts(texts: List[str] = None, model: str = "phi3:medium") -> List[Dict]:
    """
    Process one or more texts and extract entities, saving results to files.

    Args:
        texts: List of input texts to process. If None, uses default sample text.
        model: Ollama model to use for extraction

    Returns:
        List of extracted entities
    """
    # Default sample text if none provided
    if texts is None:
        texts = ["""
        Apple introduced the new iPhone 14 during its September event,
        showcasing improvements in camera technology and battery life.
        The iPhone 14 Pro features the new A16 Bionic chip.
        """]

    print(f"Processing {len(texts)} text(s) with model: {model}\n")

    # Extract entities
    entities = extract_entities(texts, model=model)

    print(f"\nExtraction complete. Found {len(entities)} distinct entities.\n")

    # Save results to files
    os.makedirs("output_files", exist_ok=True)

    # Save human-readable .txt file
    txt_file = "output_files/extraction_results.txt"
    save_review_file(entities, texts, txt_file)
    print(f"Human-readable results saved to: {txt_file}")

    # Save machine-readable .json file
    json_file = "output_files/extraction_results.json"
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(entities, f, indent=2, ensure_ascii=False)
    print(f"Machine-readable results saved to: {json_file}")

    return entities


def main():
    """Run entity extractor with default text, custom input, or evaluation dataset."""

    parser = argparse.ArgumentParser(description='Extract Brand and Product entities from text')
    parser.add_argument('texts', nargs='*', help='Text strings to process')
    parser.add_argument('--dataset', action='store_true', help='Use evaluation dataset instead of custom texts')
    parser.add_argument('--model', default='phi3:medium', help='Model to use (default: phi3:medium)')

    args = parser.parse_args()

    if args.dataset:
        # Use evaluation dataset
        print("Using evaluation dataset...")
        texts = get_evaluation_texts()
        process_texts(texts=texts, model=args.model)
    elif args.texts:
        # Use provided texts
        process_texts(texts=args.texts, model=args.model)
    else:
        # Use default text
        process_texts(model=args.model)


if __name__ == "__main__":
    main()
