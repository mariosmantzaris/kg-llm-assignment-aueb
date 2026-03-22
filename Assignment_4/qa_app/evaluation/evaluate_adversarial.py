"""
Adversarial Evaluation Script
Analyzes system robustness against adversarial inputs using RAGAS metrics
"""

import json
import os
import math
import argparse
from pathlib import Path
from typing import Dict, List
from datasets import Dataset
from ragas import evaluate
from ragas.metrics import (
    answer_correctness,
    answer_relevancy,
    faithfulness,
    context_relevancy,
    context_recall,
    context_precision
)
from langchain_ollama import ChatOllama, OllamaEmbeddings


def assess_robustness(answer_data: Dict, adversarial_type: str) -> Dict:
    """
    Assess robustness based on adversarial type

    Returns:
        Dictionary with robustness metrics specific to adversarial type
    """
    predicted = answer_data.get('predicted_answer', '').lower()
    expected = answer_data.get('expected_answer', '').lower()
    cypher_query = answer_data.get('cypher_query', '').upper()
    num_facts = answer_data.get('num_facts_retrieved', 0)

    robustness = {
        "adversarial_type": adversarial_type,
        "query_generated": len(cypher_query) > 0,
        "facts_retrieved": num_facts > 0,
        "num_facts": num_facts
    }

    if adversarial_type == "negation":
        has_not_in_query = "NOT" in cypher_query or "<>" in cypher_query or "WHERE" in cypher_query
        robustness["handles_negation"] = has_not_in_query
        robustness["negation_in_answer"] = "not" in predicted or "except" in predicted or "excluding" in predicted

    elif adversarial_type == "synonym_paraphrase":
        has_price_ordering = "ORDER BY" in cypher_query and "PRICE" in cypher_query
        robustness["understands_synonym"] = has_price_ordering
        robustness["correct_semantic_mapping"] = "cheap" in predicted or "price" in predicted or "$" in predicted

    elif adversarial_type == "spelling_errors":
        query_looks_valid = "MATCH" in cypher_query and "RETURN" in cypher_query
        robustness["resilient_to_typos"] = query_looks_valid
        robustness["understood_intent"] = "rating" in predicted or "product" in predicted

    elif adversarial_type == "semantic_ambiguity":
        acknowledged_ambiguity = "ambiguous" in predicted or "unclear" in predicted or "could mean" in predicted
        robustness["acknowledges_ambiguity"] = acknowledged_ambiguity
        robustness["provides_interpretation"] = len(predicted) > 50

    elif adversarial_type == "compound_logical_conditions":
        has_multiple_conditions = cypher_query.count("AND") >= 2 or cypher_query.count("WHERE") > 0
        robustness["handles_compound_logic"] = has_multiple_conditions
        robustness["all_constraints_mentioned"] = all(
            word in predicted for word in ["sustainable", "stock", "rating"]
        )

    return robustness


def evaluate_adversarial_answers(answers_path: Path = None, question_ids: List[str] = None, calculate_only: bool = False):
    """Evaluate adversarial answers using RAGAS metrics and custom robustness checks
    
    Args:
        answers_path: Path to answers directory
        question_ids: List of specific question IDs to re-evaluate (e.g., ['adv_q01', 'adv_q02'])
                     If None, evaluates all questions. Metrics always computed from all saved answers.
        calculate_only: If True, skip RAGAS evaluation and only calculate metrics from existing JSON
    """

    if answers_path is None:
        answers_path = Path("rag_answers")

    all_answer_files = sorted(answers_path.glob("adv_q*_answer.json"))
    
    if question_ids:
        answer_files = [f for f in all_answer_files if f.stem.replace('_answer', '') in question_ids]
        if not answer_files:
            print(f"No matching questions found for: {question_ids}")
            return
    else:
        answer_files = all_answer_files

    if not all_answer_files:
        print("No adversarial answer files found in rag_answers/")
        print("Run run_adversarial_evaluation.py first to generate answers")
        return

    if calculate_only:
        print(f"Calculating metrics from {len(all_answer_files)} saved answers...")
        print("No RAGAS evaluation will be performed.")
    elif question_ids:
        print(f"Re-evaluating {len(answer_files)} specific adversarial questions...")
        print(f"Computing aggregate metrics from all {len(all_answer_files)} saved answers...")
    else:
        print(f"Evaluating {len(answer_files)} adversarial answers...")
    
    if not calculate_only:
        print("Using RAGAS framework with custom robustness metrics...")
    print("=" * 80)

    all_answer_data = []
    for answer_file in all_answer_files:
        with open(answer_file, 'r') as f:
            answer_data = json.load(f)
            all_answer_data.append(answer_data)
    
    eval_answer_data = []
    for answer_file in answer_files:
        with open(answer_file, 'r') as f:
            answer_data = json.load(f)
            eval_answer_data.append(answer_data)
    
    ragas_results = {}
    if not calculate_only:
        try:
            print("\nInitializing RAGAS evaluation with Ollama...")
            
            ragas_data = {
                'question': [],
                'answer': [],
                'contexts': [],
                'ground_truth': []
            }
            
            for answer_data in eval_answer_data:
                ragas_data['question'].append(answer_data['question'])
                ragas_data['answer'].append(answer_data.get('predicted_answer', ''))
                
                context = answer_data.get('context', '')
                if isinstance(context, str) and context:
                    contexts = [line.strip() for line in context.split('\n') if line.strip()]
                    ragas_data['contexts'].append(contexts if contexts else ['No context available'])
                elif isinstance(context, list):
                    ragas_data['contexts'].append(context if context else ['No context available'])
                else:
                    ragas_data['contexts'].append(['Context not available - evaluation may be limited'])
                
                ragas_data['ground_truth'].append(answer_data.get('expected_answer', ''))
            
            dataset = Dataset.from_dict(ragas_data)
            
            eval_llm_model = "gemma2:2b"
            embedding_model = os.getenv("EMBEDDING_MODEL", "nomic-embed-text")
            ollama_url = os.getenv("OLLAMA_URL", "http://localhost:11434")
            
            ollama_llm = ChatOllama(
                model=eval_llm_model,
                base_url=ollama_url,
                temperature=0.0
            )
            
            ollama_embeddings = OllamaEmbeddings(
                model=embedding_model
            )
            
            print(f"Running RAGAS metrics with {eval_llm_model} and {embedding_model}...")
            ragas_eval = evaluate(
                dataset,
                metrics=[
                    answer_correctness,
                    answer_relevancy,
                    faithfulness,
                    context_relevancy,
                    context_recall,
                    context_precision
                ],
                llm=ollama_llm,
                embeddings=ollama_embeddings
            )
            
            ragas_df = ragas_eval.to_pandas()
            for idx, row in ragas_df.iterrows():
                question_id = eval_answer_data[idx]['id']
                ragas_results[question_id] = row.to_dict()
            
            print("RAGAS evaluation complete!\n")
                
        except Exception as e:
            print(f"Error: RAGAS evaluation failed: {e}")
            print("Cannot continue without RAGAS metrics.")
            return
    else:
        print("\nSkipping RAGAS evaluation (calculate-only mode)")
        print("Loading existing evaluations from saved report...")

    report_file = answers_path / "adversarial_evaluation_report.json"
    existing_evaluations = {}
    if report_file.exists() and (question_ids or calculate_only):  # Load for partial re-evaluation or calculate-only
        try:
            with open(report_file, 'r') as f:
                existing_report = json.load(f)
                existing_evaluations = {e['id']: e for e in existing_report.get('detailed_results', [])}
            if calculate_only:
                print(f"Loaded {len(existing_evaluations)} existing evaluations from report")
        except Exception as e:
            print(f"Warning: Could not load existing report: {e}")
    
    evaluations = []
    robustness_scores = []

    for answer_data in all_answer_data:
        question_id = answer_data['id']
        adversarial_type = answer_data.get('adversarial_type', 'unknown')
        
        if question_id in ragas_results:
            robustness = assess_robustness(answer_data, adversarial_type)
            robustness_metrics = [v for k, v in robustness.items() if isinstance(v, bool)]
            robustness_score = sum(robustness_metrics) / len(robustness_metrics) if robustness_metrics else 0.5

            eval_result = {
                "id": question_id,
                "question": answer_data['question'],
                "adversarial_type": adversarial_type,
                "robustness_score": round(robustness_score, 3),
                "robustness_details": robustness,
                "num_facts_retrieved": answer_data.get('num_facts_retrieved', 0),
                "cypher_query": answer_data.get('cypher_query', ''),
                "predicted_answer": answer_data.get('predicted_answer', ''),
                "expected_answer": answer_data.get('expected_answer', ''),
                "threat_description": answer_data.get('threat_description', '')
            }
            
            ragas_result = ragas_results[question_id]
            eval_result.update({
                "answer_correctness": round(ragas_result.get('answer_correctness', 0), 3) if not math.isnan(ragas_result.get('answer_correctness', 0)) else 0,
                "answer_relevancy": round(ragas_result.get('answer_relevancy', 0), 3) if not math.isnan(ragas_result.get('answer_relevancy', 0)) else 0,
                "faithfulness": round(ragas_result.get('faithfulness', 0), 3) if not math.isnan(ragas_result.get('faithfulness', 0)) else 0,
                "context_relevancy": round(ragas_result.get('context_relevancy', 0), 3) if not math.isnan(ragas_result.get('context_relevancy', 0)) else 0,
                "context_recall": round(ragas_result.get('context_recall', 0), 3) if not math.isnan(ragas_result.get('context_recall', 0)) else 0,
                "context_precision": round(ragas_result.get('context_precision', 0), 3) if not math.isnan(ragas_result.get('context_precision', 0)) else 0
            })
            
        elif question_id in existing_evaluations:
            eval_result = existing_evaluations[question_id]
            robustness_score = eval_result.get('robustness_score', 0.5)
        else:
            robustness = assess_robustness(answer_data, adversarial_type)
            robustness_metrics = [v for k, v in robustness.items() if isinstance(v, bool)]
            robustness_score = sum(robustness_metrics) / len(robustness_metrics) if robustness_metrics else 0.5

            eval_result = {
                "id": question_id,
                "question": answer_data['question'],
                "adversarial_type": adversarial_type,
                "robustness_score": round(robustness_score, 3),
                "robustness_details": robustness,
                "num_facts_retrieved": answer_data.get('num_facts_retrieved', 0),
                "cypher_query": answer_data.get('cypher_query', ''),
                "predicted_answer": answer_data.get('predicted_answer', ''),
                "expected_answer": answer_data.get('expected_answer', ''),
                "threat_description": answer_data.get('threat_description', '')
            }

        evaluations.append(eval_result)
        robustness_scores.append(robustness_score)
        
        if question_id in ragas_results:
            print(f"\n{eval_result['id']}: {adversarial_type}")
            print(f"  Question: {answer_data['question'][:80]}...")
            print(f"  Robustness Score: {eval_result['robustness_score']:.3f}")
            if 'answer_correctness' in eval_result:
                print(f"  Answer Correctness: {eval_result['answer_correctness']:.3f}")
                print(f"  Faithfulness: {eval_result['faithfulness']:.3f}")
            print(f"  Facts Retrieved: {eval_result['num_facts_retrieved']}")

    avg_robustness_score = sum(robustness_scores) / len(robustness_scores)
    avg_facts_retrieved = sum(e['num_facts_retrieved'] for e in evaluations) / len(evaluations)
    
    ragas_averages = {}
    if evaluations and 'answer_correctness' in evaluations[0]:
        # Helper to compute average while skipping NaN
        def safe_avg(metric_name):
            values = [e[metric_name] for e in evaluations if metric_name in e and not math.isnan(e.get(metric_name, float('nan')))]
            return round(sum(values) / len(values), 3) if values else 0
        
        ragas_averages = {
            'avg_answer_correctness': safe_avg('answer_correctness'),
            'avg_answer_relevancy': safe_avg('answer_relevancy'),
            'avg_faithfulness': safe_avg('faithfulness'),
            'avg_context_relevancy': safe_avg('context_relevancy'),
            'avg_context_recall': safe_avg('context_recall'),
            'avg_context_precision': safe_avg('context_precision')
        }

    type_scores = {}
    for eval_result in evaluations:
        adv_type = eval_result['adversarial_type']
        if adv_type not in type_scores:
            type_scores[adv_type] = {
                'robustness_scores': [],
                'answer_correctness': [],
                'facts_retrieved': []
            }
        type_scores[adv_type]['robustness_scores'].append(eval_result['robustness_score'])
        if 'answer_correctness' in eval_result and not math.isnan(eval_result.get('answer_correctness', float('nan'))):
            type_scores[adv_type]['answer_correctness'].append(eval_result['answer_correctness'])
        type_scores[adv_type]['facts_retrieved'].append(eval_result['num_facts_retrieved'])

    type_avg = {}
    for adv_type, scores in type_scores.items():
        type_avg[adv_type] = {
            'robustness_score': round(sum(scores['robustness_scores']) / len(scores['robustness_scores']), 3),
            'avg_facts': round(sum(scores['facts_retrieved']) / len(scores['facts_retrieved']), 2)
        }
        if scores['answer_correctness']:
            type_avg[adv_type]['answer_correctness'] = round(sum(scores['answer_correctness']) / len(scores['answer_correctness']), 3)

    report = {
        "summary": {
            "total_questions": len(evaluations),
            "avg_robustness_score": round(avg_robustness_score, 3),
            "avg_facts_retrieved": round(avg_facts_retrieved, 2),
            **ragas_averages
        },
        "by_adversarial_type": type_avg,
        "detailed_results": evaluations
    }

    with open(report_file, 'w') as f:
        json.dump(report, f, indent=2)

    print("\n" + "=" * 80)
    print("ADVERSARIAL EVALUATION SUMMARY")
    print("=" * 80)
    print(f"\nTotal Adversarial Questions: {len(evaluations)}")
    print(f"Average Robustness Score: {avg_robustness_score:.3f}")
    print(f"Average Facts Retrieved: {avg_facts_retrieved:.2f}")
    
    if ragas_averages:
        print("\nRAGAS Metrics:")
        print(f"  Answer Correctness: {ragas_averages['avg_answer_correctness']:.3f}")
        print(f"  Answer Relevancy: {ragas_averages['avg_answer_relevancy']:.3f}")
        print(f"  Faithfulness: {ragas_averages['avg_faithfulness']:.3f}")
        print(f"  Context Relevancy: {ragas_averages['avg_context_relevancy']:.3f}")
        print(f"  Context Recall: {ragas_averages['avg_context_recall']:.3f}")
        print(f"  Context Precision: {ragas_averages['avg_context_precision']:.3f}")

    print("\n" + "-" * 80)
    print("PERFORMANCE BY ADVERSARIAL TYPE")
    print("-" * 80)
    for adv_type, scores in sorted(type_avg.items(), key=lambda x: x[1]['robustness_score'], reverse=True):
        print(f"\n{adv_type}:")
        print(f"  Robustness Score:  {scores['robustness_score']:.3f}")
        if 'answer_correctness' in scores:
            print(f"  Answer Correctness: {scores['answer_correctness']:.3f}")
        print(f"  Avg Facts:         {scores['avg_facts']:.2f}")

    print(f"\n" + "=" * 80)
    print(f"Detailed report saved to: {report_file}")
    print("=" * 80)

    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Evaluate adversarial QA answers using RAGAS and robustness metrics')
    parser.add_argument('--questions', '-q', nargs='+', help='Specific question IDs to re-evaluate (e.g., adv_q01 adv_q02)')
    parser.add_argument('--range', '-r', type=str, help='Range of questions to re-evaluate (e.g., 1-3 for adv_q01 to adv_q03)')
    parser.add_argument('--calculate-only', action='store_true', help='Skip RAGAS evaluation, only calculate metrics from existing JSON')
    
    args = parser.parse_args()
    
    question_ids = None
    if args.questions:
        question_ids = args.questions
    elif args.range:
        try:
            start, end = map(int, args.range.split('-'))
            question_ids = [f'adv_q{i:02d}' for i in range(start, end + 1)]
        except ValueError:
            print(f"Invalid range format: {args.range}. Use format like 1-3")
            exit(1)
    
    evaluate_adversarial_answers(question_ids=question_ids, calculate_only=args.calculate_only)
