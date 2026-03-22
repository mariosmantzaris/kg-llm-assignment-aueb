"""
Adversarial Evaluation Runner
Runs adversarial questions through the QA system and saves results
Supports multiple RAG patterns and strategies
"""

import os
import sys
import json
import argparse
from pathlib import Path

# Ensure qa_app root is in path when running as: python3 evaluation/run_adversarial_evaluation.py
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
from qa_system import KnowledgeGraphQA, RetrievalStrategy

load_dotenv()


def run_adversarial_evaluation(strategy: RetrievalStrategy = RetrievalStrategy.ALL_PATTERNS_FALLBACK, question_ids: list = None):
    """Run QA system on all adversarial questions and save answers
    
    Args:
        strategy: The retrieval strategy to use
    question_ids: List[specific question IDs to run (e.g., ['adv_q01', 'adv_q02']). If None, runs all questions.
    """

    print("Initializing QA system...")
    qa_system = KnowledgeGraphQA(
        neo4j_uri=os.getenv("NEO4J_URI"),
        neo4j_user=os.getenv("NEO4J_USER"),
        neo4j_password=os.getenv("NEO4J_PASSWORD"),
        llm_model=os.getenv("LLM_MODEL", "phi3:medium"),
        embedding_model=os.getenv("EMBEDDING_MODEL", "nomic-embed-text"),
        strategy=strategy
    )

    available = qa_system.get_available_patterns()
    print(f"\nUsing strategy: {strategy.value}")
    print("Available Patterns:")
    print(f"  Pattern 1 (Schema-based):     {available['pattern_1']}")
    print(f"  Pattern 2 (Similar examples): {available['pattern_2']}")
    print(f"  Pattern 3 (Semantic facts):   {available['pattern_3']}")

    dataset_path = Path("evaluation/evaluation_dataset")
    answers_path = Path("rag_answers")

    answers_path.mkdir(exist_ok=True)

    all_question_files = sorted(dataset_path.glob("adv_q*.json"))
    
    if question_ids:
        question_files = [f for f in all_question_files if f.stem.split('_')[0] + '_' + f.stem.split('_')[1] in question_ids]
        print(f"\nFiltering to {len(question_files)} questions: {', '.join(question_ids)}")
    else:
        question_files = all_question_files
        print(f"\nFound {len(question_files)} adversarial questions")

    results_summary = []

    for question_file in question_files:
        print(f"\nProcessing: {question_file.name}")

        with open(question_file, 'r') as f:
            question_data = json.load(f)

        question_id = question_data['id']
        question = question_data['question']
        adversarial_type = question_data.get('adversarial_type', 'unknown')

        print(f"Question: {question}")
        print(f"Adversarial Type: {adversarial_type}")
        print(f"Threat: {question_data.get('threat_description', 'N/A')[:100]}...")

        try:
            result = qa_system.answer_question(question)

            answer_data = {
                "id": question_id,
                "question": question,
                "predicted_answer": result['answer'],
                "cypher_query": result['cypher_query'],
                "context": result.get('context', ''),
                "num_facts_retrieved": result['num_facts_retrieved'],
                "patterns_used": result.get('patterns_used', ['pattern_1']),
                "similar_examples_used": result.get('similar_examples_used', []),
                "retrieval_method": result.get('retrieval_method', 'cypher'),
                "expected_answer": question_data['expected_answer'],
                "category": question_data.get('category', 'unknown'),
                "difficulty": question_data.get('difficulty', 'unknown'),
                "adversarial_type": adversarial_type,
                "threat_description": question_data.get('threat_description', '')
            }

            answer_file = answers_path / f"{question_id}_answer.json"
            with open(answer_file, 'w') as f:
                json.dump(answer_data, f, indent=2)

            results_summary.append({
                "id": question_id,
                "status": "success",
                "adversarial_type": adversarial_type,
                "facts_retrieved": result['num_facts_retrieved'],
                "patterns_used": result.get('patterns_used', ['pattern_1']),
                "cypher_query": result['cypher_query']
            })

        except Exception as e:
            print(f"ERROR processing {question_id}: {str(e)}")
            results_summary.append({
                "id": question_id,
                "status": "error",
                "adversarial_type": adversarial_type,
                "error": str(e)
            })

    qa_system.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Run adversarial evaluation on QA system')
    parser.add_argument('--questions', '-q', nargs='+', help='Specific question IDs to run (e.g., adv_q01 adv_q02)')
    parser.add_argument('--range', '-r', help='Question range (e.g., 1-3 for adv_q01 to adv_q03)')
    args = parser.parse_args()
    
    question_ids = None
    if args.questions:
        question_ids = args.questions
    elif args.range:
        start, end = map(int, args.range.split('-'))
        question_ids = [f'adv_q{i:02d}' for i in range(start, end + 1)]
    
    run_adversarial_evaluation(strategy=RetrievalStrategy.ALL_PATTERNS_FALLBACK, question_ids=question_ids)
