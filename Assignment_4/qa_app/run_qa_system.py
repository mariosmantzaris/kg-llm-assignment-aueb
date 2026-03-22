"""
QA System Runner
Run custom questions through the Knowledge Graph QA system
Supports multiple RAG patterns and strategies
"""

import os
import sys
import argparse
from pathlib import Path

# Ensure qa_app root is in path
sys.path.insert(0, str(Path(__file__).parent))

from dotenv import load_dotenv
from qa_system import KnowledgeGraphQA, RetrievalStrategy

load_dotenv()


def run_question(question: str, strategy: RetrievalStrategy = RetrievalStrategy.ALL_PATTERNS_FALLBACK):
    """Run a custom question through the QA system
    
    Args:
        question: The question to ask
        strategy: The retrieval strategy to use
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
    
    try:
        result = qa_system.answer_question(question)
        
        print(f"\nANSWER:")
        print(result['answer'])
        
        print(f"\n" + "-" * 80)
        print("METADATA:")
        print(f"  Facts Retrieved: {result['num_facts_retrieved']}")
        print(f"  Patterns Used: {', '.join(result.get('patterns_used', ['pattern_1']))}")
        print(f"  Retrieval Method: {result.get('retrieval_method', 'N/A')}")
        
        if result.get('similar_examples_used'):
            print(f"  Similar Examples: {result['similar_examples_used']}")
        
        print(f"\n" + "-" * 80)
        print("CYPHER QUERY:")
        print(result.get('cypher_query', 'N/A'))
        
        if result.get('context'):
            print(f"\n" + "-" * 80)
            print("RETRIEVED CONTEXT:")
            context = result['context']
            if len(context) > 500:
                print(context[:500] + "...")
            else:
                print(context)
        
    except Exception as e:
        print(f"\nERROR: {str(e)}")
    
    finally:
        qa_system.close()
        print("\n" + "=" * 80)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Run custom questions through the QA system')
    parser.add_argument('question', type=str, help='The question to ask (wrap in quotes)')
    parser.add_argument('--strategy', '-s', type=str, 
                       choices=['pattern1', 'pattern1_2', 'pattern1_3', 'parallel', 'fallback'],
                       default='fallback',
                       help='Retrieval strategy (default: fallback)')
    
    args = parser.parse_args()
    
    strategy_map = {
        'pattern1': RetrievalStrategy.PATTERN_1_ONLY,
        'pattern1_2': RetrievalStrategy.PATTERN_1_AND_2,
        'pattern1_3': RetrievalStrategy.PATTERN_1_AND_3,
        'parallel': RetrievalStrategy.ALL_PATTERNS_PARALLEL,
        'fallback': RetrievalStrategy.ALL_PATTERNS_FALLBACK
    }
    
    strategy = strategy_map[args.strategy]
    run_question(args.question, strategy)
