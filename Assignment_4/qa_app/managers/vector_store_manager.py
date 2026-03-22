"""
Vector Store Manager
Handles Neo4j vector index operations for Pattern 2 (Question-Query pairs)
and Pattern 3 (KG Facts)
"""

from typing import List, Dict, Any, Optional
from neo4j import GraphDatabase
from .embedding_manager import EmbeddingManager


class VectorStoreManager:
    """Manages Neo4j vector indexes for RAG patterns"""

    QUESTION_QUERY_INDEX = "question_query_embeddings"
    FACT_INDEX = "fact_embeddings"

    def __init__(
        self,
        uri: str,
        user: str,
        password: str,
        embedding_manager: EmbeddingManager
    ):
        """
        Initialize vector store manager

        Args:
            uri: Neo4j connection URI
            user: Neo4j username
            password: Neo4j password
            embedding_manager: EmbeddingManager instance for generating embeddings
        """
        self.driver = GraphDatabase.driver(uri, auth=(user, password))
        self.embedding_manager = embedding_manager

    def add_question_query_pair(self, question: str, cypher_query: str) -> bool:
        """
        Add a question-query pair with its embedding to Neo4j

        Args:
            question: Natural language question
            cypher_query: Corresponding Cypher query

        Returns:
            True if successful, False otherwise
        """
        embedding = self.embedding_manager.get_embedding(question)
        if not embedding:
            print(f"Failed to generate embedding for question: {question[:50]}...")
            return False

        with self.driver.session() as session:
            try:
                session.run("""
                    MERGE (qq:QuestionQuery {question: $question})
                    SET qq.cypher_query = $cypher_query,
                        qq.embedding = $embedding
                """, {
                    "question": question,
                    "cypher_query": cypher_query,
                    "embedding": embedding
                })
                return True
            except Exception as e:
                print(f"Error adding question-query pair: {e}")
                return False

    def get_similar_questions(
        self,
        question: str,
        top_k: int = 3
    ) -> List[Dict[str, Any]]:
        """
        Find similar questions using vector similarity search (Pattern 2)

        Args:
            question: User's question
            top_k: Number of similar questions to retrieve

        Returns:
            List of dicts with question, cypher_query, and score
        """
        embedding = self.embedding_manager.get_embedding(question)
        if not embedding:
            return []

        with self.driver.session() as session:
            try:
                result = session.run("""
                    CALL db.index.vector.queryNodes($index_name, $top_k, $embedding)
                    YIELD node, score
                    RETURN node.question AS question, 
                           node.cypher_query AS cypher_query, 
                           score
                    ORDER BY score DESC
                """, {
                    "index_name": self.QUESTION_QUERY_INDEX,
                    "top_k": top_k,
                    "embedding": embedding
                })
                
                return [
                    {
                        "question": record["question"],
                        "cypher_query": record["cypher_query"],
                        "score": record["score"]
                    }
                    for record in result
                ]
            except Exception as e:
                print(f"Error searching similar questions: {e}")
                return []

    def add_fact(self, fact_text: str, source: str, fact_type: str) -> bool:
        """
        Add a fact with its embedding to Neo4j

        Args:
            fact_text: Textual representation of the fact
            source: Source entity (e.g., product name)
            fact_type: Type of fact (e.g., 'product_info', 'relationship')

        Returns:
            True if successful, False otherwise
        """
        embedding = self.embedding_manager.get_embedding(fact_text)
        if not embedding:
            print(f"Failed to generate embedding for fact: {fact_text[:50]}...")
            return False

        with self.driver.session() as session:
            try:
                session.run("""
                    CREATE (f:Fact {
                        text: $text,
                        source: $source,
                        fact_type: $fact_type,
                        embedding: $embedding
                    })
                """, {
                    "text": fact_text,
                    "source": source,
                    "fact_type": fact_type,
                    "embedding": embedding
                })
                return True
            except Exception as e:
                print(f"Error adding fact: {e}")
                return False

    def get_relevant_facts(
        self,
        question: str,
        top_k: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Find relevant facts using vector similarity search (Pattern 3)

        Args:
            question: User's question
            top_k: Number of facts to retrieve

        Returns:
            List of dicts with fact text, source, type, and score
        """
        embedding = self.embedding_manager.get_embedding(question)
        if not embedding:
            return []

        with self.driver.session() as session:
            try:
                result = session.run("""
                    CALL db.index.vector.queryNodes($index_name, $top_k, $embedding)
                    YIELD node, score
                    RETURN node.text AS fact_text,
                           node.source AS source,
                           node.fact_type AS fact_type,
                           score
                    ORDER BY score DESC
                """, {
                    "index_name": self.FACT_INDEX,
                    "top_k": top_k,
                    "embedding": embedding
                })
                
                return [
                    {
                        "fact_text": record["fact_text"],
                        "source": record["source"],
                        "fact_type": record["fact_type"],
                        "score": record["score"]
                    }
                    for record in result
                ]
            except Exception as e:
                print(f"Error searching relevant facts: {e}")
                return []

    def check_index_exists(self, index_name: str) -> bool:
        """Check if a vector index exists"""
        with self.driver.session() as session:
            try:
                result = session.run("""
                    SHOW INDEXES
                    YIELD name
                    WHERE name = $index_name
                    RETURN count(*) as count
                """, {"index_name": index_name})
                record = result.single()
                return record["count"] > 0 if record else False
            except Exception as e:
                print(f"Error checking index: {e}")
                return False

    def get_question_query_count(self) -> int:
        """Get the number of stored question-query pairs"""
        with self.driver.session() as session:
            try:
                result = session.run("MATCH (qq:QuestionQuery) RETURN count(qq) as count")
                record = result.single()
                return record["count"] if record else 0
            except Exception:
                return 0

    def get_fact_count(self) -> int:
        """Get the number of stored facts"""
        with self.driver.session() as session:
            try:
                result = session.run("MATCH (f:Fact) RETURN count(f) as count")
                record = result.single()
                return record["count"] if record else 0
            except Exception:
                return 0

    def is_pattern2_available(self) -> bool:
        """Check if Pattern 2 (Question-Query) is available and has data"""
        return (
            self.check_index_exists(self.QUESTION_QUERY_INDEX) and
            self.get_question_query_count() > 0
        )

    def is_pattern3_available(self) -> bool:
        """Check if Pattern 3 (Facts) is available and has data"""
        return (
            self.check_index_exists(self.FACT_INDEX) and
            self.get_fact_count() > 0
        )

    def close(self):
        """Close Neo4j driver connection"""
        self.driver.close()
