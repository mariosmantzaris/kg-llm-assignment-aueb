"""
Prompt Manager
Handles all LLM prompt templates and Ollama API calls
Supports Pattern 1 (Schema-based), Pattern 2 (Similarity-based), and Pattern 3 (KG Facts)
"""

import re
import requests
from typing import List, Dict, Any, Optional


class PromptManager:
    """Manages prompts and LLM interactions"""

    def __init__(self, model: str = "phi3:medium", ollama_url: str = "http://localhost:11434"):
        """
        Initialize prompt manager

        Args:
            model: Ollama model name
            ollama_url: Ollama API URL
        """
        self.model = model
        self.ollama_url = ollama_url

    def call_llm(self, prompt: str, system_prompt: str = None, temperature: float = 0.0) -> str:
        """
        Call Ollama LLM with a prompt

        Args:
            prompt: Main prompt text
            system_prompt: Optional system prompt
            temperature: Temperature for generation

        Returns:
            LLM response string
        """
        url = f"{self.ollama_url}/api/generate"

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "temperature": temperature
        }

        if system_prompt:
            payload["system"] = system_prompt

        try:
            response = requests.post(url, json=payload)
            response.raise_for_status()
            result = response.json()
            return result.get("response", "").strip()
        except Exception as e:
            print(f"Error calling Ollama: {e}")
            return ""

    def generate_cypher_query_prompt(self, question: str, schema: str) -> tuple[str, str]:
        """
        Generate prompt for Text2Query conversion

        Args:
            question: Natural language question
            schema: Knowledge graph schema

        Returns:
            Tuple of (prompt, system_prompt)
        """
        system_prompt = "You are a Cypher query expert. Generate simple, valid Cypher queries only."

        prompt = f"""Convert this question to a simple Cypher query using the schema below.

{schema}

CRITICAL RULES - FOLLOW EXACTLY:
1. Use ONLY basic MATCH patterns: MATCH (variable:Label)
2. Use simple WHERE clauses for filtering
3. Return node properties directly: RETURN p.name, p.price, p.average_rating
4. For sorting: ORDER BY p.property_name ASC or DESC
5. Do NOT use: COLLECT, ALL, complex patterns, subqueries, or nested relationships
6. Keep it simple - one MATCH, optional WHERE, simple RETURN

EXAMPLES:
Question: "What are the lowest rated products?"
Query: MATCH (p:Product) RETURN p.name, p.average_rating ORDER BY p.average_rating ASC

Question: "Which products cost less than $50?"
Query: MATCH (p:Product) WHERE p.price < 50 RETURN p.name, p.price ORDER BY p.price ASC

Question: "What electronics are available?"
Query: MATCH (p:Product)-[:BELONGS_TO]->(c:Category) WHERE c.name = 'Electronics' RETURN p.name, p.price, p.average_rating

Now generate a query for this question (ONLY the Cypher query, no explanations):

Question: {question}

Cypher Query:"""

        return prompt, system_prompt

    def generate_cypher_query_prompt_with_examples(
        self,
        question: str,
        schema: str,
        similar_examples: List[Dict[str, Any]]
    ) -> tuple[str, str]:
        """
        Generate prompt for Text2Query with dynamically retrieved similar examples (Pattern 1 + 2)

        Args:
            question: Natural language question
            schema: Knowledge graph schema
            similar_examples: List of similar question-query pairs from vector search

        Returns:
            Tuple of (prompt, system_prompt)
        """
        system_prompt = "You are a Cypher query expert. Generate simple, valid Cypher queries only."

        examples_text = ""
        if similar_examples:
            for i, ex in enumerate(similar_examples, 1):
                examples_text += f"""Example {i} (similarity: {ex.get('score', 0):.3f}):
Question: "{ex['question']}"
Query: {ex['cypher_query']}

"""
        else:
            # Fallback to hardcoded examples if no similar examples found
            examples_text = """Example 1:
Question: "What are the lowest rated products?"
Query: MATCH (p:Product) RETURN p.name, p.average_rating ORDER BY p.average_rating ASC

Example 2:
Question: "Which products cost less than $50?"
Query: MATCH (p:Product) WHERE p.price < 50 RETURN p.name, p.price ORDER BY p.price ASC

Example 3:
Question: "What electronics are available?"
Query: MATCH (p:Product)-[:BELONGS_TO]->(c:Category) WHERE c.name = 'Electronics' RETURN p.name, p.price, p.average_rating

"""

        prompt = f"""Convert this question to a simple Cypher query using the schema below.

{schema}

CRITICAL RULES - FOLLOW EXACTLY:
1. Use ONLY basic MATCH patterns: MATCH (variable:Label)
2. Use simple WHERE clauses for filtering
3. Return node properties directly: RETURN p.name, p.price, p.average_rating
4. For sorting: ORDER BY p.property_name ASC or DESC
5. Do NOT use: COLLECT, ALL, complex patterns, subqueries, or nested relationships
6. Keep it simple - one MATCH, optional WHERE, simple RETURN

SIMILAR EXAMPLES FROM DATABASE (use these as reference for query patterns):
{examples_text}
Now generate a query for this question (ONLY the Cypher query, no explanations):

Question: {question}

Cypher Query:"""

        return prompt, system_prompt

    def generate_answer_prompt(self, question: str, context: str) -> tuple[str, str]:
        """
        Generate prompt for answer generation

        Args:
            question: Natural language question
            context: Retrieved context from knowledge graph

        Returns:
            Tuple of (prompt, system_prompt)
        """
        has_context = "No relevant information found" not in context

        if has_context:
            system_prompt = "You are a helpful assistant that answers questions based only on provided context."

            prompt = f"""You are a helpful assistant answering questions about products using a knowledge graph.

Use ONLY the information provided in the context below to answer the question.
If the context doesn't contain enough information, say so clearly.
Provide a direct, concise answer.

CONTEXT:
{context}

QUESTION: {question}

ANSWER:"""
        else:
            # Fallback to general knowledge when no graph data
            system_prompt = "You are a helpful assistant that provides informative answers."

            prompt = f"""You are a helpful assistant answering questions about products.

The knowledge graph did not contain specific information to answer this question.

First, acknowledge that no specific information was found in the database.
Then, provide a general answer based on your knowledge about this topic.

QUESTION: {question}

ANSWER:"""

        return prompt, system_prompt

    def generate_answer_prompt_with_semantic_facts(
        self,
        question: str,
        structured_context: str,
        semantic_facts: List[Dict[str, Any]]
    ) -> tuple[str, str]:
        """
        Generate prompt for answer generation with combined contexts (Pattern 1+2+3)

        Args:
            question: Natural language question
            structured_context: Context from Cypher query results
            semantic_facts: List of semantically retrieved facts

        Returns:
            Tuple of (prompt, system_prompt)
        """
        has_structured = "No relevant information found" not in structured_context
        has_semantic = len(semantic_facts) > 0

        if has_structured or has_semantic:
            system_prompt = "You are a helpful assistant that answers questions based only on provided context."

            combined_context = ""
            
            if has_structured:
                combined_context += "=== STRUCTURED QUERY RESULTS ===\n"
                combined_context += structured_context + "\n\n"
            
            if has_semantic:
                combined_context += "=== SEMANTICALLY RELATED FACTS ===\n"
                for i, fact in enumerate(semantic_facts, 1):
                    combined_context += f"{i}. {fact['fact_text']}\n"
                combined_context += "\n"

            prompt = f"""You are a helpful assistant answering questions about products using a knowledge graph.

Use ONLY the information provided in the context below to answer the question.
The context contains:
1. Structured query results from the database (if available)
2. Semantically related facts from the knowledge graph (if available)

If the context doesn't contain enough information, say so clearly.
Provide a direct, concise answer.

CONTEXT:
{combined_context}

QUESTION: {question}

ANSWER:"""
        else:
            system_prompt = "You are a helpful assistant that provides informative answers."

            prompt = f"""You are a helpful assistant answering questions about products.

The knowledge graph did not contain specific information to answer this question.

First, acknowledge that no specific information was found in the database.
Then, provide a general answer based on your knowledge about this topic.

QUESTION: {question}

ANSWER:"""

        return prompt, system_prompt

    def clean_cypher_query(self, raw_query: str) -> str:
        """
        Clean up generated Cypher query by removing markdown blocks, explanations, and artifacts

        Args:
            raw_query: Raw query from LLM

        Returns:
            Cleaned Cypher query
        """
        cypher_query = raw_query.strip()

        if "```" in cypher_query:
            lines = cypher_query.split("\n")
            query_lines = []
            in_code_block = False

            for line in lines:
                if line.strip().startswith("```"):
                    in_code_block = not in_code_block
                    continue
                if in_code_block:
                    query_lines.append(line)

            if query_lines:
                cypher_query = "\n".join(query_lines).strip()

        cypher_query = re.sub(r'<[^>]+>([^<]*)</[^>]+>', r'\1', cypher_query)
        cypher_query = re.sub(r'<[^>]+>', '', cypher_query)

        lines = cypher_query.split('\n')
        query_lines = []
        
        for line in lines:
            stripped = line.strip()
            # Stop if we hit explanatory text (sentences that don't look like Cypher)
            if stripped and not any(keyword in stripped.upper() for keyword in 
                ['MATCH', 'WHERE', 'RETURN', 'ORDER', 'LIMIT', 'WITH', 'OPTIONAL', 
                 'CREATE', 'MERGE', 'DELETE', 'SET', 'REMOVE', 'CALL', 'YIELD',
                 '(', ')', '[', ']', '->', '<-', '.', ':']):
                # This line doesn't look like Cypher, might be explanation
                if query_lines:  # Only break if we already have some query
                    break
            elif stripped:
                query_lines.append(line)
        
        cypher_query = '\n'.join(query_lines).strip()

        # If query still has explanation after RETURN clause, try to extract just the query
        # Look for common patterns that indicate end of query
        match = re.match(
            r'(MATCH\s+.*?RETURN\s+[^\n]+(?:\s+ORDER\s+BY\s+[^\n]+)?(?:\s+LIMIT\s+\d+)?)',
            cypher_query,
            re.IGNORECASE | re.DOTALL
        )
        if match:
            cypher_query = match.group(1).strip()

        return cypher_query

    def clean_answer(self, raw_answer: str) -> str:
        """
        Clean up generated answer by removing prompt leakage and artifacts

        Args:
            raw_answer: Raw answer from LLM

        Returns:
            Cleaned answer
        """
        answer = raw_answer.strip()

        leakage_patterns = [
            r'<\|end\|>.*',  # Phi model end tokens and everything after
            r'<\|assistant\|>.*',
            r'<\|user\|>.*',
            r'<\|system\|>.*',
            r'\[INST\].*',
            r'\[/INST\].*',
            r'You are a helpful assistant.*',
            r'CONTEXT:.*',
            r'QUESTION:.*',
            r'ANSWER:.*',
            r'<<SYS>>.*',
            r'<</SYS>>.*',
        ]

        for pattern in leakage_patterns:
            answer = re.sub(pattern, '', answer, flags=re.IGNORECASE | re.DOTALL)

        answer = re.sub(r'<[^>]+>', '', answer)

        answer = re.sub(r'\n{3,}', '\n\n', answer)
        answer = re.sub(r' {2,}', ' ', answer)

        return answer.strip()
