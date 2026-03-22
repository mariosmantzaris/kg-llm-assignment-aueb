"""
Knowledge Graph QA System
Main orchestrator that coordinates Neo4j operations and LLM prompts
Supports three RAG patterns:
- Pattern 1: Text2Query - Schema-based
- Pattern 2: Text2Query - Similarity-based (dynamic few-shot examples)
- Pattern 3: KG facts and assertions as context (semantic fact retrieval)
"""

from typing import Dict, Any, List, Optional
from enum import Enum
from managers import Neo4jManager, PromptManager, EmbeddingManager, VectorStoreManager


class RetrievalStrategy(Enum):
    """Available retrieval strategies combining different patterns"""
    PATTERN_1_ONLY = "pattern_1_only"           # Schema-based only (original)
    PATTERN_1_AND_2 = "pattern_1_and_2"         # Schema + Similar examples
    PATTERN_1_AND_3 = "pattern_1_and_3"         # Schema + Semantic facts as fallback
    ALL_PATTERNS_PARALLEL = "all_parallel"       # All patterns, merge contexts
    ALL_PATTERNS_FALLBACK = "all_fallback"       # Pattern 1+2, with Pattern 3 as fallback


class KnowledgeGraphQA:
    """Main QA system orchestrator supporting multiple RAG patterns"""

    def __init__(
        self,
        neo4j_uri: str,
        neo4j_user: str,
        neo4j_password: str,
        llm_model: str = "phi3:medium",
        embedding_model: str = "nomic-embed-text",
        ollama_url: str = "http://localhost:11434",
        strategy: RetrievalStrategy = RetrievalStrategy.ALL_PATTERNS_FALLBACK
    ):
        """
        Initialize the QA system

        Args:
            neo4j_uri: Neo4j Aura connection URI
            neo4j_user: Neo4j username
            neo4j_password: Neo4j password
            llm_model: Ollama LLM model for text generation
            embedding_model: Ollama model for embeddings
            ollama_url: Ollama API URL
            strategy: Retrieval strategy to use
        """
        self.neo4j_manager = Neo4jManager(neo4j_uri, neo4j_user, neo4j_password)
        self.prompt_manager = PromptManager(model=llm_model, ollama_url=ollama_url)
        self.embedding_manager = EmbeddingManager(model=embedding_model, ollama_url=ollama_url)
        self.vector_store = VectorStoreManager(
            neo4j_uri, neo4j_user, neo4j_password, self.embedding_manager
        )

        self.schema = self.neo4j_manager.get_schema()
        
        self.strategy = strategy
        
        self._pattern2_available = None
        self._pattern3_available = None

    def _check_patterns_availability(self):
        """Check which patterns are available (lazy loading)"""
        if self._pattern2_available is None:
            self._pattern2_available = self.vector_store.is_pattern2_available()
        if self._pattern3_available is None:
            self._pattern3_available = self.vector_store.is_pattern3_available()

    def answer_question(self, question: str) -> Dict[str, Any]:
        """
        Answer a natural language question using the configured strategy

        Args:
            question: Natural language question

        Returns:
            Dictionary with question, cypher_query, context, and answer
        """
        self._check_patterns_availability()
        
        if self.strategy == RetrievalStrategy.PATTERN_1_ONLY:
            return self._answer_pattern_1(question)
        elif self.strategy == RetrievalStrategy.PATTERN_1_AND_2:
            return self._answer_pattern_1_2(question)
        elif self.strategy == RetrievalStrategy.PATTERN_1_AND_3:
            return self._answer_pattern_1_3(question)
        elif self.strategy == RetrievalStrategy.ALL_PATTERNS_PARALLEL:
            return self._answer_all_parallel(question)
        elif self.strategy == RetrievalStrategy.ALL_PATTERNS_FALLBACK:
            return self._answer_all_fallback(question)
        else:
            return self._answer_pattern_1(question)

    def _answer_pattern_1(self, question: str) -> Dict[str, Any]:
        """
        Original Pattern 1 only: Schema-based Text2Query
        """
        print(f"QUESTION: {question}")
        print("Strategy: Pattern 1 (Schema-based only)")

        print("Step 1: Generating Cypher query...")
        prompt, system_prompt = self.prompt_manager.generate_cypher_query_prompt(
            question, self.schema
        )
        raw_query = self.prompt_manager.call_llm(prompt, system_prompt, temperature=0.0)
        cypher_query = self.prompt_manager.clean_cypher_query(raw_query)
        print(f"Generated Query:\n{cypher_query}\n")

        print("Step 2: Executing query to retrieve context...")
        query_results = self.neo4j_manager.execute_query(cypher_query)
        print(f"Retrieved {len(query_results)} results\n")

        print("Step 3: Formatting context from knowledge graph...")
        context = self.neo4j_manager.format_context(query_results)
        print(f"Context:\n{context}\n")

        print("Step 4: Generating answer...")
        prompt, system_prompt = self.prompt_manager.generate_answer_prompt(question, context)
        raw_answer = self.prompt_manager.call_llm(prompt, system_prompt, temperature=0.3)
        answer = self.prompt_manager.clean_answer(raw_answer)
        print(f"ANSWER: {answer}\n\n\n")

        return {
            "question": question,
            "cypher_query": cypher_query,
            "context": context,
            "num_facts_retrieved": len(query_results),
            "patterns_used": ["pattern_1"],
            "answer": answer
        }

    def _answer_pattern_1_2(self, question: str) -> Dict[str, Any]:
        """
        Pattern 1 + 2: Schema-based with similarity-based few-shot examples
        """
        print(f"QUESTION: {question}")
        print("Strategy: Pattern 1 + 2 (Schema + Similar examples)")

        similar_examples = []
        
        if self._pattern2_available:
            print("Step 1: Retrieving similar question-query pairs...")
            similar_examples = self.vector_store.get_similar_questions(question, top_k=3)
            print(f"Found {len(similar_examples)} similar examples")
            for ex in similar_examples:
                print(f"  - {ex['question'][:60]}... (score: {ex['score']:.3f})")
        else:
            print("Step 1: Pattern 2 not available, using hardcoded examples")

        print("\nStep 2: Generating Cypher query with examples...")
        if similar_examples:
            prompt, system_prompt = self.prompt_manager.generate_cypher_query_prompt_with_examples(
                question, self.schema, similar_examples
            )
        else:
            prompt, system_prompt = self.prompt_manager.generate_cypher_query_prompt(
                question, self.schema
            )
        
        raw_query = self.prompt_manager.call_llm(prompt, system_prompt, temperature=0.0)
        cypher_query = self.prompt_manager.clean_cypher_query(raw_query)
        print(f"Generated Query:\n{cypher_query}\n")

        print("Step 3: Executing query to retrieve context...")
        query_results = self.neo4j_manager.execute_query(cypher_query)
        print(f"Retrieved {len(query_results)} results\n")

        context = self.neo4j_manager.format_context(query_results)

        print("Step 4: Generating answer...")
        prompt, system_prompt = self.prompt_manager.generate_answer_prompt(question, context)
        raw_answer = self.prompt_manager.call_llm(prompt, system_prompt, temperature=0.3)
        answer = self.prompt_manager.clean_answer(raw_answer)
        print(f"ANSWER: {answer}\n\n\n")

        patterns_used = ["pattern_1"]
        if similar_examples:
            patterns_used.append("pattern_2")

        return {
            "question": question,
            "cypher_query": cypher_query,
            "context": context,
            "num_facts_retrieved": len(query_results),
            "similar_examples_used": [ex["question"] for ex in similar_examples],
            "patterns_used": patterns_used,
            "answer": answer
        }

    def _answer_pattern_1_3(self, question: str) -> Dict[str, Any]:
        """
        Pattern 1 + 3: Schema-based with semantic facts as fallback
        """
        print(f"QUESTION: {question}")
        print("Strategy: Pattern 1 + 3 (Schema + Semantic facts fallback)")

        print("Step 1: Generating Cypher query...")
        prompt, system_prompt = self.prompt_manager.generate_cypher_query_prompt(
            question, self.schema
        )
        raw_query = self.prompt_manager.call_llm(prompt, system_prompt, temperature=0.0)
        cypher_query = self.prompt_manager.clean_cypher_query(raw_query)
        print(f"Generated Query:\n{cypher_query}\n")

        print("Step 2: Executing query...")
        query_results = self.neo4j_manager.execute_query(cypher_query)
        print(f"Retrieved {len(query_results)} results\n")

        semantic_facts = []
        retrieval_method = "cypher"

        if not query_results and self._pattern3_available:
            print("Step 3: No Cypher results, falling back to semantic fact retrieval (Pattern 3)...")
            semantic_facts = self.vector_store.get_relevant_facts(question, top_k=10)
            retrieval_method = "semantic_fallback"
            print(f"Retrieved {len(semantic_facts)} semantic facts")

        if query_results:
            context = self.neo4j_manager.format_context(query_results)
        elif semantic_facts:
            context = "SEMANTICALLY RETRIEVED FACTS:\n\n"
            for i, fact in enumerate(semantic_facts, 1):
                context += f"{i}. {fact['fact_text']}\n"
        else:
            context = "No relevant information found in the knowledge graph."

        print("Step 4: Generating answer...")
        prompt, system_prompt = self.prompt_manager.generate_answer_prompt(question, context)
        raw_answer = self.prompt_manager.call_llm(prompt, system_prompt, temperature=0.3)
        answer = self.prompt_manager.clean_answer(raw_answer)
        print(f"ANSWER: {answer}\n\n\n")

        patterns_used = ["pattern_1"]
        if semantic_facts:
            patterns_used.append("pattern_3")

        return {
            "question": question,
            "cypher_query": cypher_query,
            "context": context,
            "num_facts_retrieved": len(query_results) if query_results else len(semantic_facts),
            "retrieval_method": retrieval_method,
            "patterns_used": patterns_used,
            "answer": answer
        }

    def _answer_all_parallel(self, question: str) -> Dict[str, Any]:
        """
        All patterns in parallel: Merge Cypher results with semantic facts
        """
        print(f"QUESTION: {question}")
        print("Strategy: All Patterns Parallel (Merge contexts)")

        similar_examples = []
        semantic_facts = []

        if self._pattern2_available:
            print("Step 1a: Retrieving similar question-query pairs (Pattern 2)...")
            similar_examples = self.vector_store.get_similar_questions(question, top_k=3)
            print(f"Found {len(similar_examples)} similar examples")

        if self._pattern3_available:
            print("Step 1b: Retrieving semantic facts (Pattern 3)...")
            semantic_facts = self.vector_store.get_relevant_facts(question, top_k=5)
            print(f"Retrieved {len(semantic_facts)} semantic facts")

        print("\nStep 2: Generating Cypher query...")
        if similar_examples:
            prompt, system_prompt = self.prompt_manager.generate_cypher_query_prompt_with_examples(
                question, self.schema, similar_examples
            )
        else:
            prompt, system_prompt = self.prompt_manager.generate_cypher_query_prompt(
                question, self.schema
            )
        
        raw_query = self.prompt_manager.call_llm(prompt, system_prompt, temperature=0.0)
        cypher_query = self.prompt_manager.clean_cypher_query(raw_query)
        print(f"Generated Query:\n{cypher_query}\n")

        print("Step 3: Executing query...")
        query_results = self.neo4j_manager.execute_query(cypher_query)
        print(f"Retrieved {len(query_results)} Cypher results")

        structured_context = self.neo4j_manager.format_context(query_results)

        print("\nStep 4: Generating answer with combined context...")
        prompt, system_prompt = self.prompt_manager.generate_answer_prompt_with_semantic_facts(
            question, structured_context, semantic_facts
        )
        raw_answer = self.prompt_manager.call_llm(prompt, system_prompt, temperature=0.3)
        answer = self.prompt_manager.clean_answer(raw_answer)
        print(f"ANSWER: {answer}\n\n\n")

        patterns_used = ["pattern_1"]
        if similar_examples:
            patterns_used.append("pattern_2")
        if semantic_facts:
            patterns_used.append("pattern_3")

        if semantic_facts:
            semantic_context = "\n".join([f"- {fact['fact_text']}" for fact in semantic_facts])
            combined_context = f"{structured_context}\n\nAdditional semantic facts:\n{semantic_context}" if structured_context else semantic_context
        else:
            combined_context = structured_context

        return {
            "question": question,
            "cypher_query": cypher_query,
            "context": combined_context,
            "num_cypher_results": len(query_results),
            "num_semantic_facts": len(semantic_facts),
            "num_facts_retrieved": len(query_results) + len(semantic_facts),
            "similar_examples_used": [ex["question"] for ex in similar_examples],
            "patterns_used": patterns_used,
            "answer": answer
        }

    def _answer_all_fallback(self, question: str) -> Dict[str, Any]:
        """
        All patterns with fallback: Use Pattern 1+2, fall back to Pattern 3 if no results
        """
        print(f"QUESTION: {question}")
        print("Strategy: All Patterns with Fallback")

        similar_examples = []
        semantic_facts = []
        retrieval_method = "cypher"

        if self._pattern2_available:
            print("Step 1: Retrieving similar question-query pairs (Pattern 2)...")
            similar_examples = self.vector_store.get_similar_questions(question, top_k=3)
            print(f"Found {len(similar_examples)} similar examples")
            for ex in similar_examples:
                print(f"  - {ex['question'][:60]}... (score: {ex['score']:.3f})")
        else:
            print("Step 1: Pattern 2 not available, using hardcoded examples")

        print("\nStep 2: Generating Cypher query...")
        if similar_examples:
            prompt, system_prompt = self.prompt_manager.generate_cypher_query_prompt_with_examples(
                question, self.schema, similar_examples
            )
        else:
            prompt, system_prompt = self.prompt_manager.generate_cypher_query_prompt(
                question, self.schema
            )
        
        raw_query = self.prompt_manager.call_llm(prompt, system_prompt, temperature=0.0)
        cypher_query = self.prompt_manager.clean_cypher_query(raw_query)
        print(f"Generated Query:\n{cypher_query}\n")

        print("Step 3: Executing query...")
        query_results = self.neo4j_manager.execute_query(cypher_query)
        print(f"Retrieved {len(query_results)} results")

        if not query_results and self._pattern3_available:
            print("\nStep 3b: No Cypher results, falling back to semantic facts (Pattern 3)...")
            semantic_facts = self.vector_store.get_relevant_facts(question, top_k=10)
            retrieval_method = "semantic_fallback"
            print(f"Retrieved {len(semantic_facts)} semantic facts")

        structured_context = self.neo4j_manager.format_context(query_results)
        
        print("\nStep 4: Generating answer...")
        if semantic_facts:
            prompt, system_prompt = self.prompt_manager.generate_answer_prompt_with_semantic_facts(
                question, structured_context, semantic_facts
            )
        else:
            prompt, system_prompt = self.prompt_manager.generate_answer_prompt(
                question, structured_context
            )
        
        raw_answer = self.prompt_manager.call_llm(prompt, system_prompt, temperature=0.3)
        answer = self.prompt_manager.clean_answer(raw_answer)
        print(f"ANSWER: {answer}\n\n\n")

        patterns_used = ["pattern_1"]
        if similar_examples:
            patterns_used.append("pattern_2")
        if semantic_facts:
            patterns_used.append("pattern_3")

        if semantic_facts:
            semantic_context = "\n".join([f"- {fact['fact_text']}" for fact in semantic_facts])
            combined_context = f"{structured_context}\n\nAdditional semantic facts:\n{semantic_context}" if structured_context else semantic_context
        else:
            combined_context = structured_context

        return {
            "question": question,
            "cypher_query": cypher_query,
            "context": combined_context,
            "num_facts_retrieved": len(query_results) if query_results else len(semantic_facts),
            "similar_examples_used": [ex["question"] for ex in similar_examples],
            "retrieval_method": retrieval_method,
            "patterns_used": patterns_used,
            "answer": answer
        }

    def get_available_patterns(self) -> Dict[str, bool]:
        """Get which patterns are currently available"""
        self._check_patterns_availability()
        return {
            "pattern_1": True,  # Always available (schema-based)
            "pattern_2": self._pattern2_available,
            "pattern_3": self._pattern3_available
        }

    def set_strategy(self, strategy: RetrievalStrategy):
        """Change the retrieval strategy"""
        self.strategy = strategy

    def close(self):
        """Close all connections"""
        self.neo4j_manager.close()
        self.vector_store.close()

