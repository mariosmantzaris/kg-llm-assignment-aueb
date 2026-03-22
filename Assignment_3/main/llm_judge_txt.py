"""
LLM-as-a-Judge System for Entity Extraction Evaluation (TXT File Version)

This system uses an LLM to judge whether predicted entities match ground truth,
replacing hard-coded string matching logic with semantic understanding.

This version reads from extraction_results.txt instead of JSON.
"""

import os
import ollama
import sys
from typing import List, Dict, Tuple
from evaluation_texts.evaluation_dataset import EVALUATION_DATA, get_evaluation_texts


def parse_extraction_results(file_path: str) -> List[Dict]:
    """
    Parse extraction_results.txt file and return list of entities.

    Format expected:
    TEXT #1
    ...
    EXTRACTED ENTITIES FROM TEXT #1:
    Brand:
      - Apple
    Product:
      - iPhone

    Returns:
        List of dicts with keys: term, class, source_text_index
    """
    entities = []

    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    current_text_idx = None
    current_class = None
    in_entities_section = False

    for line in lines:
        line_stripped = line.strip()

        # Detect TEXT # marker
        if line_stripped.startswith('TEXT #'):
            try:
                text_num = int(line_stripped.replace('TEXT #', '').strip())
                current_text_idx = text_num - 1  # Convert to 0-indexed
                in_entities_section = False
                current_class = None
            except ValueError:
                pass
            continue

        # Detect start of entities section
        if 'EXTRACTED ENTITIES FROM TEXT #' in line_stripped:
            in_entities_section = True
            continue

        # Stop at summary
        if 'SUMMARY' in line_stripped or 'END OF REVIEW' in line_stripped:
            break

        # Only process if we're in an entities section and have a text index
        if in_entities_section and current_text_idx is not None:
            # Check for class name (Brand: or Product:)
            if line_stripped.endswith(':') and not line_stripped.startswith('-') and line_stripped in ['Brand:', 'Product:']:
                current_class = line_stripped.rstrip(':')
                continue

            # Extract entity term
            if line_stripped.startswith('- ') and current_class:
                term = line_stripped[2:]  # Remove '- '
                if term:
                    entities.append({
                        "term": term,
                        "class": current_class,
                        "source_text_index": current_text_idx
                    })

    return entities


JUDGE_PROMPT = """You are evaluating entity extraction results.

Given:
- Original text
- Predicted entity (term and class)
- Ground truth entities for that class

Determine if the predicted entity matches ANY of the ground truth entities.
Consider semantic equivalence, not just exact string matching.

Examples of matches:
- "MacBook" matches ["MacBook", "MacBooks"] (singular/plural)
- "Coca-Cola" matches ["Coca Cola", "Coke"] (variants, abbreviations)
- "Windows" matches ["Microsoft Windows 11"] (substring)
- "BMW" matches ["BMW®"] (with/without symbols)

Examples of non-matches:
- "Honda" does NOT match ["Toyota"]
- "Galaxy S23" does NOT match ["Galaxy"] if "S23" doesn't exist in text
- "Nike" does NOT match ["Adidas"]

ORIGINAL TEXT:
{text}

PREDICTED ENTITY:
Term: "{predicted_term}"
Class: {predicted_class}

GROUND TRUTH {predicted_class}s:
{ground_truth_list}

Does the predicted entity match any ground truth entity?
Respond with ONLY one word: MATCH or NO_MATCH

YOUR RESPONSE:"""


def llm_judge_entity(
    text: str,
    predicted_term: str,
    predicted_class: str,
    ground_truth_list: List[str],
    model: str = "phi3:medium"
) -> bool:
    """
    Use LLM to judge if predicted entity matches any ground truth entity.

    Args:
        text: Original source text
        predicted_term: Predicted entity term
        predicted_class: Predicted entity class (Brand/Product)
        ground_truth_list: List of ground truth entities for this class
        model: Ollama model to use

    Returns:
        True if LLM judges it as a match, False otherwise
    """
    if not ground_truth_list:
        return False

    # Format ground truth list
    gt_formatted = "\n".join([f"- {gt}" for gt in ground_truth_list])

    prompt = JUDGE_PROMPT.format(
        text=text,
        predicted_term=predicted_term,
        predicted_class=predicted_class,
        ground_truth_list=gt_formatted
    )

    try:
        response = ollama.chat(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            options={"temperature": 0}
        )

        content = response["message"]["content"].strip().upper()

        # Parse response
        if "MATCH" in content and "NO_MATCH" not in content:
            return True
        else:
            return False

    except Exception as e:
        print(f"Error in LLM judge: {e}")
        return False


def evaluate_with_llm_judge(model: str = "phi3:medium", verbose: bool = True):
    """
    Evaluate entity extractor using LLM as judge instead of hard-coded logic.
    Reads from extraction_results.txt file.

    Args:
        model: Ollama model to use for both extraction and judging
        verbose: Whether to print detailed results

    Returns:
        Dictionary with evaluation results
    """
    print("LLM-AS-A-JUDGE EVALUATION (TXT Parser Version)")
    print(f"Extraction Model: {model}")
    print(f"Judge Model: {model}")
    print(f"Dataset: {len(EVALUATION_DATA)} texts\n")

    # Get evaluation texts
    texts = get_evaluation_texts()

    # Load extraction results from TXT file
    print("Loading extraction results from TXT file...")
    print("-"*80)

    results_file = "output_files/extraction_results.txt"
    if not os.path.exists(results_file):
        print(f"ERROR: {results_file} not found!")
        print("Please run entity_extractor.py with --dataset flag first:")
        print("  python3 entity_extractor.py --dataset")
        return None

    predicted_entities = parse_extraction_results(results_file)
    print(f"Loaded {len(predicted_entities)} predicted entities from {results_file}\n")

    # Initialize counters
    total_tp = 0
    total_fp = 0
    total_fn = 0

    # Track judgments for each text
    per_text_results = []

    if verbose:
        print("\nJudging extractions...")
        print("="*80)

    for idx, item in enumerate(EVALUATION_DATA):
        # Get predictions for this text
        pred_for_text = [p for p in predicted_entities if p.get("source_text_index") == idx]

        # Get ground truth
        gt_brands = item["brands"]
        gt_products = item["products"]

        # Track matches
        brand_matched = False
        product_matched = False
        matched_predictions = []

        if verbose:
            print(f"\nText {item['id']}: {item['text'][:60]}...")
            print(f"  Ground Truth: Brands={gt_brands}, Products={gt_products}")
            print(f"  Predictions: {len(pred_for_text)} entities")

        # Judge each prediction
        for pred in pred_for_text:
            pred_term = pred["term"]
            pred_class = pred["class"]

            if pred_class == "Brand" and gt_brands:
                # Ask LLM to judge
                is_match = llm_judge_entity(
                    text=item["text"],
                    predicted_term=pred_term,
                    predicted_class="Brand",
                    ground_truth_list=gt_brands,
                    model=model
                )

                if is_match:
                    brand_matched = True
                    matched_predictions.append(pred)
                    if verbose:
                        print(f"  '{pred_term}' (Brand) -> MATCH")
                else:
                    if verbose:
                        print(f"  '{pred_term}' (Brand) -> NO_MATCH")

            elif pred_class == "Product" and gt_products:
                # Ask LLM to judge
                is_match = llm_judge_entity(
                    text=item["text"],
                    predicted_term=pred_term,
                    predicted_class="Product",
                    ground_truth_list=gt_products,
                    model=model
                )

                if is_match:
                    product_matched = True
                    matched_predictions.append(pred)
                    if verbose:
                        print(f"  '{pred_term}' (Product) -> MATCH")
                else:
                    if verbose:
                        print(f"  '{pred_term}' (Product) -> NO_MATCH")

        # Calculate metrics for this text
        has_brand_gt = len(gt_brands) > 0
        has_product_gt = len(gt_products) > 0
        total_gt_entities = (1 if has_brand_gt else 0) + (1 if has_product_gt else 0)

        tp = (1 if brand_matched else 0) + (1 if product_matched else 0)
        fn = total_gt_entities - tp
        fp = len(pred_for_text) - len(matched_predictions)

        total_tp += tp
        total_fp += fp
        total_fn += fn

        per_text_results.append({
            "text_id": item["id"],
            "tp": tp,
            "fp": fp,
            "fn": fn
        })

    # Calculate overall metrics
    overall_precision = total_tp / (total_tp + total_fp) if (total_tp + total_fp) > 0 else 0.0
    overall_recall = total_tp / (total_tp + total_fn) if (total_tp + total_fn) > 0 else 0.0
    overall_f1 = 2 * (overall_precision * overall_recall) / (overall_precision + overall_recall) if (overall_precision + overall_recall) > 0 else 0.0
    accuracy = total_tp / (total_tp + total_fp) if (total_tp + total_fp) > 0 else 0.0

    # Print summary
    print("\n" + "="*80)
    print("LLM JUDGE EVALUATION RESULTS (TXT Parser)")
    print("="*80)
    print(f"Total Ground Truth Entities: {total_tp + total_fn}")
    print(f"Total Predicted Entities: {total_tp + total_fp}")
    print(f"True Positives: {total_tp}")
    print(f"False Positives: {total_fp}")
    print(f"False Negatives: {total_fn}")
    print()
    print(f"Accuracy: {accuracy:.2%}")
    print(f"Precision: {overall_precision:.2%}")
    print(f"Recall: {overall_recall:.2%}")
    print(f"F1-Score: {overall_f1:.2%}")
    print("="*80)

    # Save results (replace if exists)
    os.makedirs("output_files", exist_ok=True)
    results_file = "output_files/llm_judge_txt_results.txt"

    # Remove old file if it exists
    if os.path.exists(results_file):
        os.remove(results_file)

    with open(results_file, 'w', encoding='utf-8') as f:
        f.write("LLM-AS-A-JUDGE EVALUATION RESULTS (TXT Parser Version)\n")
        f.write(f"Extraction Model: {model}\n")
        f.write(f"Judge Model: {model}\n")
        f.write(f"Dataset: {len(EVALUATION_DATA)} texts\n\n")

        f.write("OVERALL METRICS\n")
        f.write("-"*80 + "\n")
        f.write(f"Total Ground Truth Entities: {total_tp + total_fn}\n")
        f.write(f"Total Predicted Entities: {total_tp + total_fp}\n")
        f.write(f"True Positives: {total_tp}\n")
        f.write(f"False Positives: {total_fp}\n")
        f.write(f"False Negatives: {total_fn}\n\n")
        f.write(f"Accuracy: {accuracy:.2%}\n")
        f.write(f"Precision: {overall_precision:.2%}\n")
        f.write(f"Recall: {overall_recall:.2%}\n")
        f.write(f"F1-Score: {overall_f1:.2%}\n\n")

        f.write("-"*80 + "\n")
        f.write("END OF EVALUATION\n")

    print(f"\nResults saved to: {results_file}")

    return {
        "accuracy": accuracy,
        "precision": overall_precision,
        "recall": overall_recall,
        "f1": overall_f1,
        "true_positives": total_tp,
        "false_positives": total_fp,
        "false_negatives": total_fn
    }


if __name__ == "__main__":
    model = "phi3:medium"
    if len(sys.argv) > 1:
        model = sys.argv[1]

    results = evaluate_with_llm_judge(model=model, verbose=True)
