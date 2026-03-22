"""
Evaluation Script for Entity Extractor
Measures precision, recall, and F1-score of the entity extraction system.
"""

import os
import re
import sys
import json
from typing import List, Dict, Tuple


from evaluation_texts.evaluation_dataset import EVALUATION_DATA, get_evaluation_texts


def load_extraction_results(json_file: str) -> List[Dict]:
    """
    Load extraction results from JSON file.

    Args:
        json_file: Path to extraction_results.json

    Returns:
        List of dicts with keys: term, class, source_text_index
    """
    with open(json_file, 'r', encoding='utf-8') as f:
        entities = json.load(f)
    return entities


def normalize_term(term: str) -> str:
    """Normalize term for comparison (lowercase, strip whitespace, remove special chars)."""
    # Remove special characters and symbols, keep alphanumeric and spaces
    normalized = re.sub(r'[®™©\s]+', ' ', term.strip().lower())
    # Remove extra spaces
    normalized = ' '.join(normalized.split())
    return normalized


def terms_match(term1: str, term2: str) -> bool:
    """
    Check if two terms match using fuzzy comparison.
    Returns True if one term contains the other or they share significant overlap.
    """
    norm1 = normalize_term(term1)
    norm2 = normalize_term(term2)

    # Exact match
    if norm1 == norm2:
        return True

    # One contains the other
    if norm1 in norm2 or norm2 in norm1:
        return True

    # Check for significant word overlap
    words1 = set(norm1.split())
    words2 = set(norm2.split())

    # If they share at least 50% of words (and at least 2 words), consider it a match
    if len(words1) >= 2 and len(words2) >= 2:
        overlap = len(words1 & words2)
        min_words = min(len(words1), len(words2))
        if overlap / min_words >= 0.5:
            return True

    return False


def calculate_metrics(predicted: List[Dict], ground_truth: List[Dict], text_id: int, ground_truth_raw: Dict) -> Tuple[int, int, int]:
    """
    Calculate true positives, false positives, and false negatives for a single text.

    Rules:
    1. Multiple ground truth items (e.g., ["iPhone", "iPhones"]) are treated as ONE entity
    2. Finding ANY of them counts as finding the entity (no penalty for not finding all)
    3. Matching uses fuzzy comparison (substring, word overlap, removes special chars)

    Args:
        predicted: List of predicted entities from extractor
        ground_truth: List of ground truth entities (not used, kept for compatibility)
        text_id: ID of the text being evaluated
        ground_truth_raw: Raw ground truth data with brands and products lists

    Returns:
        Tuple of (true_positives, false_positives, false_negatives)
    """
    # Filter predictions for this text
    pred_for_text = [p for p in predicted if p.get("source_text_index") == text_id]

    # Ground truth: treat all brands as ONE entity, all products as ONE entity
    has_brand_gt = len(ground_truth_raw["brands"]) > 0
    has_product_gt = len(ground_truth_raw["products"]) > 0
    total_gt_entities = (1 if has_brand_gt else 0) + (1 if has_product_gt else 0)

    # Track which entity types were found
    brand_found = False
    product_found = False
    matched_predictions = set()

    # Check if any predicted brand matches any ground truth brand (fuzzy)
    if has_brand_gt:
        for pred in pred_for_text:
            if pred["class"] == "Brand":
                for gt_brand in ground_truth_raw["brands"]:
                    if terms_match(pred["term"], gt_brand):
                        brand_found = True
                        matched_predictions.add(id(pred))  # Use id to track matched predictions
                        break
                if brand_found:
                    break

    # Check if any predicted product matches any ground truth product (fuzzy)
    if has_product_gt:
        for pred in pred_for_text:
            if pred["class"] == "Product":
                for gt_product in ground_truth_raw["products"]:
                    if terms_match(pred["term"], gt_product):
                        product_found = True
                        matched_predictions.add(id(pred))  # Use id to track matched predictions
                        break
                if product_found:
                    break

    # Calculate metrics
    true_positives = (1 if brand_found else 0) + (1 if product_found else 0)
    false_negatives = total_gt_entities - true_positives

    # False positives: predictions that didn't match any ground truth
    false_positives = len(pred_for_text) - len(matched_predictions)

    return true_positives, false_positives, false_negatives


def evaluate_extractor(model: str = "phi3:medium", verbose: bool = True):
    """
    Evaluate the entity extractor on the evaluation dataset.

    Args:
        model: Ollama model to use for extraction
        verbose: Whether to print detailed results

    Returns:
        Dictionary with evaluation metrics
    """
    print("ENTITY EXTRACTOR EVALUATION")
    print(f"Model: {model}")
    print(f"Dataset: {len(EVALUATION_DATA)} texts\n")

    # Get evaluation texts
    texts = get_evaluation_texts()

    # Load extraction results from JSON file
    print("Loading extraction results...")
    print("-"*80)

    results_file = "output_files/extraction_results.json"
    if not os.path.exists(results_file):
        print(f"ERROR: {results_file} not found!")
        print("Please run entity_extractor.py with --dataset flag first:")
        print("  python3 entity_extractor.py --dataset")
        return None

    predicted_entities = load_extraction_results(results_file)
    print(f"Loaded {len(predicted_entities)} predicted entities from {results_file}\n")

    # Initialize counters
    total_tp = 0
    total_fp = 0
    total_fn = 0

    # Prepare ground truth in comparable format
    all_ground_truth = []
    for item in EVALUATION_DATA:
        # Add brands
        for brand in item["brands"]:
            all_ground_truth.append({
                "term": brand,
                "class": "Brand",
                "text_id": item["id"] - 1  # Convert to 0-indexed for comparison
            })
        # Add products
        for product in item["products"]:
            all_ground_truth.append({
                "term": product,
                "class": "Product",
                "text_id": item["id"] - 1  # Convert to 0-indexed for comparison
            })

    # Evaluate each text
    if verbose:
        print("\n" + "="*80)
        print("DETAILED RESULTS BY TEXT")
        print("="*80)

    per_text_results = []

    for idx, item in enumerate(EVALUATION_DATA):
        # Get ground truth for this text
        gt_for_text = [gt for gt in all_ground_truth if gt["text_id"] == idx]

        # Calculate metrics for this text (pass raw item data)
        tp, fp, fn = calculate_metrics(predicted_entities, gt_for_text, idx, item)

        total_tp += tp
        total_fp += fp
        total_fn += fn

        # Calculate per-text metrics
        text_precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        text_recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        text_f1 = 2 * (text_precision * text_recall) / (text_precision + text_recall) if (text_precision + text_recall) > 0 else 0.0

        per_text_results.append({
            "text_id": item["id"],
            "tp": tp,
            "fp": fp,
            "fn": fn,
            "precision": text_precision,
            "recall": text_recall,
            "f1": text_f1
        })

        if verbose:
            print(f"\nText {item['id']}:")
            print(f"  Text: {item['text'][:80]}...")
            print(f"  Ground Truth: {len(gt_for_text)} entities")

            # Show ground truth
            gt_brands = [gt["term"] for gt in gt_for_text if gt["class"] == "Brand"]
            gt_products = [gt["term"] for gt in gt_for_text if gt["class"] == "Product"]
            if gt_brands:
                print(f"    Brands: {', '.join(gt_brands)}")
            if gt_products:
                print(f"    Products: {', '.join(gt_products)}")

            # Show predictions
            pred_for_text = [p for p in predicted_entities if p.get("source_text_index") == idx]
            print(f"  Predicted: {len(pred_for_text)} entities")

            pred_brands = [p["term"] for p in pred_for_text if p["class"] == "Brand"]
            pred_products = [p["term"] for p in pred_for_text if p["class"] == "Product"]
            if pred_brands:
                print(f"    Brands: {', '.join(pred_brands)}")
            if pred_products:
                print(f"    Products: {', '.join(pred_products)}")

            print(f"  Metrics: TP={tp}, FP={fp}, FN={fn}")
            print(f"  Precision: {text_precision:.2%}, Recall: {text_recall:.2%}, F1: {text_f1:.2%}")

    # Calculate overall metrics
    overall_precision = total_tp / (total_tp + total_fp) if (total_tp + total_fp) > 0 else 0.0
    overall_recall = total_tp / (total_tp + total_fn) if (total_tp + total_fn) > 0 else 0.0
    overall_f1 = 2 * (overall_precision * overall_recall) / (overall_precision + overall_recall) if (overall_precision + overall_recall) > 0 else 0.0

    # Calculate accuracy (correct predictions / total predictions)
    total_predictions = total_tp + total_fp
    accuracy = total_tp / total_predictions if total_predictions > 0 else 0.0

    # Print summary
    print("OVERALL EVALUATION METRICS")
    print(f"Total Ground Truth Entities: {total_tp + total_fn}")
    print(f"Total Predicted Entities: {total_tp + total_fp}")
    print(f"True Positives: {total_tp}")
    print(f"False Positives: {total_fp}")
    print(f"False Negatives: {total_fn}")
    print()
    print(f"Accuracy: {accuracy:.2%} (correct predictions / total predictions)")
    print(f"Precision: {overall_precision:.2%} (TP / (TP + FP))")
    print(f"Recall: {overall_recall:.2%} (TP / (TP + FN))")
    print(f"F1-Score: {overall_f1:.2%} (harmonic mean of precision and recall)")

    # Save results to file (replace if exists)
    results_file = "output_files/evaluation_results.txt"

    # Remove old file if it exists
    if os.path.exists(results_file):
        os.remove(results_file)

    with open(results_file, 'w', encoding='utf-8') as f:
        f.write("ENTITY EXTRACTOR EVALUATION RESULTS\n")
        f.write(f"Model: {model}\n")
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

        f.write("DETAILED RESULTS BY TEXT\n")

        for idx, result in enumerate(per_text_results):
            item = EVALUATION_DATA[idx]
            f.write(f"Text {result['text_id']}:\n")
            f.write(f"  {item['text']}\n\n")
            f.write(f"  Ground Truth:\n")
            f.write(f"    Brands: {', '.join(item['brands'])}\n")
            f.write(f"    Products: {', '.join(item['products'])}\n")

            pred_for_text = [p for p in predicted_entities if p.get("source_text_index") == idx]
            pred_brands = [p["term"] for p in pred_for_text if p["class"] == "Brand"]
            pred_products = [p["term"] for p in pred_for_text if p["class"] == "Product"]

            f.write(f"  Predictions:\n")
            f.write(f"    Brands: {', '.join(pred_brands) if pred_brands else 'None'}\n")
            f.write(f"    Products: {', '.join(pred_products) if pred_products else 'None'}\n\n")
            f.write(f"  Metrics: TP={result['tp']}, FP={result['fp']}, FN={result['fn']}\n")
            f.write(f"  Precision: {result['precision']:.2%}, Recall: {result['recall']:.2%}, F1: {result['f1']:.2%}\n")
            f.write("\n" + "-"*80 + "\n\n")

        f.write("END OF EVALUATION\n")

    print(f"\nDetailed results saved to: {results_file}")

    return {
        "accuracy": accuracy,
        "precision": overall_precision,
        "recall": overall_recall,
        "f1": overall_f1,
        "true_positives": total_tp,
        "false_positives": total_fp,
        "false_negatives": total_fn,
        "per_text_results": per_text_results
    }


if __name__ == "__main__":
    # Run evaluation with default model
    model = "phi3:medium"
    if len(sys.argv) > 1:
        model = sys.argv[1]

    results = evaluate_extractor(model=model, verbose=True)
