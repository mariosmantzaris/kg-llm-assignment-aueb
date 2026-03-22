"""
Answer Evaluation Script
Compares predicted answers to expected answers
Provides metrics and analysis using RAGAS framework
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

from dotenv import load_dotenv
load_dotenv("qa_app/.env")

def evaluate_single_answer(answer_data: Dict, ragas_result: Dict = None) -> Dict:
    """
    Evaluate a single QA pair with RAGAS metrics only

    Returns:
        Dictionary with evaluation metrics
    """
    predicted = answer_data.get('predicted_answer', '')
    expected = answer_data.get('expected_answer', '')

    result = {
        "id": answer_data['id'],
        "question": answer_data['question'],
        "num_facts_retrieved": answer_data.get('num_facts_retrieved', 0),
        "category": answer_data.get('category', 'unknown'),
        "difficulty": answer_data.get('difficulty', 'unknown'),
        "predicted_answer": predicted,
        "expected_answer": expected
    }
    
    if ragas_result:
        result.update({
            "answer_correctness": round(ragas_result.get('answer_correctness', 0), 3) if not math.isnan(ragas_result.get('answer_correctness', 0)) else 0,
            "answer_relevancy": round(ragas_result.get('answer_relevancy', 0), 3) if not math.isnan(ragas_result.get('answer_relevancy', 0)) else 0,
            "faithfulness": round(ragas_result.get('faithfulness', 0), 3) if not math.isnan(ragas_result.get('faithfulness', 0)) else 0,
            "context_relevancy": round(ragas_result.get('context_relevancy', 0), 3) if not math.isnan(ragas_result.get('context_relevancy', 0)) else 0,
            "context_recall": round(ragas_result.get('context_recall', 0), 3) if not math.isnan(ragas_result.get('context_recall', 0)) else 0,
            "context_precision": round(ragas_result.get('context_precision', 0), 3) if not math.isnan(ragas_result.get('context_precision', 0)) else 0
        })
    
    return result


def evaluate_all_answers(answers_path: Path = None, question_ids: List[str] = None, calculate_only: bool = False):
    """Evaluate predicted answers and generate report
    
    Args:
        answers_path: Path to answers directory
        question_ids: List of specific question IDs to re-evaluate (e.g., ['q01', 'q02'])
                     If None, evaluates all questions. Metrics always computed from all saved answers.
        calculate_only: If True, skip RAGAS evaluation and only calculate metrics from existing JSON
    """

    if answers_path is None:
        answers_path = Path("rag_answers")

    all_answer_files = sorted(answers_path.glob("q*_answer.json"))
    
    if question_ids:
        answer_files = [f for f in all_answer_files if f.stem.replace('_answer', '') in question_ids]
        if not answer_files:
            print(f"No matching questions found for: {question_ids}")
            return
    else:
        answer_files = all_answer_files

    if not all_answer_files:
        print("No answer files found in rag_answers/")
        print("Run run_evaluation.py first to generate answers")
        return

    if calculate_only:
        print(f"Calculating metrics from {len(all_answer_files)} saved answers...")
        print("No RAGAS evaluation will be performed.")
    elif question_ids:
        print(f"Re-evaluating {len(answer_files)} specific questions...")
        print(f"Computing aggregate metrics from all {len(all_answer_files)} saved answers...")
    else:
        print(f"Evaluating {len(answer_files)} answers...")
    
    if not calculate_only:
        print("Using RAGAS framework for comprehensive evaluation...")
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

    report_file = answers_path / "evaluation_report.json"
    existing_evaluations = {}
    if report_file.exists() and (question_ids or calculate_only):
        try:
            with open(report_file, 'r') as f:
                existing_report = json.load(f)
                existing_evaluations = {e['id']: e for e in existing_report.get('detailed_results', [])}
            if calculate_only:
                print(f"Loaded {len(existing_evaluations)} existing evaluations from report")
        except Exception as e:
            print(f"Warning: Could not load existing report: {e}")
    
    evaluations = []

    for answer_data in all_answer_data:
        question_id = answer_data['id']
        
        if question_id in ragas_results:
            ragas_result = ragas_results[question_id]
            eval_result = evaluate_single_answer(answer_data, ragas_result)
        elif question_id in existing_evaluations:
            eval_result = existing_evaluations[question_id]
        else:
            eval_result = evaluate_single_answer(answer_data, None)
        
        evaluations.append(eval_result)

        if question_id in ragas_results:
            print(f"\n{eval_result['id']}: {eval_result['question']}")
            if 'answer_correctness' in eval_result:
                print(f"  Answer Correctness: {eval_result['answer_correctness']:.3f}")
                print(f"  Answer Relevancy: {eval_result['answer_relevancy']:.3f}")
                print(f"  Faithfulness: {eval_result['faithfulness']:.3f}")
                print(f"  Context Relevancy: {eval_result['context_relevancy']:.3f}")
                print(f"  Context Recall: {eval_result['context_recall']:.3f}")
                print(f"  Context Precision: {eval_result['context_precision']:.3f}")
            print(f"  Facts Retrieved: {eval_result['num_facts_retrieved']}")

    avg_facts_retrieved = sum(e['num_facts_retrieved'] for e in evaluations) / len(evaluations)
    
    ragas_averages = {}
    if evaluations and 'answer_correctness' in evaluations[0]:
        def safe_avg(metric_name):
            values = [e[metric_name] for e in evaluations if not math.isnan(e.get(metric_name, float('nan')))]
            return round(sum(values) / len(values), 3) if values else 0
        
        ragas_averages = {
            'avg_answer_correctness': safe_avg('answer_correctness'),
            'avg_answer_relevancy': safe_avg('answer_relevancy'),
            'avg_faithfulness': safe_avg('faithfulness'),
            'avg_context_relevancy': safe_avg('context_relevancy'),
            'avg_context_recall': safe_avg('context_recall'),
            'avg_context_precision': safe_avg('context_precision')
        }

    category_scores = {}
    for eval_result in evaluations:
        category = eval_result['category']
        if category not in category_scores:
            category_scores[category] = []
        score = eval_result.get('answer_relevancy', 0) if 'answer_relevancy' in eval_result else 0
        if not math.isnan(score):
            category_scores[category].append(score)

    category_avg = {
        cat: round(sum(scores) / len(scores), 3) if scores else 0
        for cat, scores in category_scores.items()
    }

    difficulty_scores = {}
    for eval_result in evaluations:
        difficulty = eval_result['difficulty']
        if difficulty not in difficulty_scores:
            difficulty_scores[difficulty] = []
        score = eval_result.get('answer_relevancy', 0) if 'answer_relevancy' in eval_result else 0
        if not math.isnan(score):
            difficulty_scores[difficulty].append(score)

    difficulty_avg = {
        diff: round(sum(scores) / len(scores), 3) if scores else 0
        for diff, scores in difficulty_scores.items()
    }

    report = {
        "summary": {
            "total_questions": len(evaluations),
            "avg_facts_retrieved": round(avg_facts_retrieved, 2),
            **ragas_averages
        },
        "by_category": category_avg,
        "by_difficulty": difficulty_avg,
        "detailed_results": evaluations
    }

    with open(report_file, 'w') as f:
        json.dump(report, f, indent=2)

    print("\n" + "=" * 80)
    print("EVALUATION SUMMARY")
    print("=" * 80)
    print(f"\nTotal Questions: {len(evaluations)}")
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
    print("PERFORMANCE BY CATEGORY")
    print("-" * 80)
    for category, score in sorted(category_avg.items(), key=lambda x: x[1], reverse=True):
        count = len(category_scores[category])
        print(f"  {category:25s}: {score:.3f} ({count} questions)")

    print("\n" + "-" * 80)
    print("PERFORMANCE BY DIFFICULTY")
    print("-" * 80)
    for difficulty, score in sorted(difficulty_avg.items(), key=lambda x: x[1], reverse=True):
        count = len(difficulty_scores[difficulty])
        print(f"  {difficulty:25s}: {score:.3f} ({count} questions)")

    print(f"\nDetailed report saved to: {report_file}")
    print("=" * 80)

    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Evaluate QA system answers using RAGAS')
    parser.add_argument('--questions', '-q', nargs='+', help='Specific question IDs to re-evaluate (e.g., q01 q02 q03)')
    parser.add_argument('--range', '-r', type=str, help='Range of questions to re-evaluate (e.g., 1-5 for q01 to q05)')
    parser.add_argument('--calculate-only', action='store_true', help='Skip RAGAS evaluation, only calculate metrics from existing JSON')
    
    args = parser.parse_args()
    
    question_ids = None
    if args.questions:
        question_ids = args.questions
    elif args.range:
        try:
            start, end = map(int, args.range.split('-'))
            question_ids = [f'q{i:02d}' for i in range(start, end + 1)]
        except ValueError:
            print(f"Invalid range format: {args.range}. Use format like 1-5")
            exit(1)
    
    evaluate_all_answers(question_ids=question_ids, calculate_only=args.calculate_only)
