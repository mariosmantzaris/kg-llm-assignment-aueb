"""
Neo4j Knowledge Graph Manager
Handles all Neo4j database operations
"""

from neo4j import GraphDatabase
from typing import List, Dict, Any


class Neo4jManager:
    """Manages Neo4j knowledge graph operations"""

    def __init__(self, uri: str, user: str, password: str):
        """
        Initialize Neo4j connection

        Args:
            uri: Neo4j connection URI
            user: Neo4j username
            password: Neo4j password
        """
        self.driver = GraphDatabase.driver(uri, auth=(user, password))

    def get_schema(self) -> str:
        """
        Retrieve the knowledge graph schema

        Returns:
            Formatted schema string with node types, properties, and relationships
        """
        with self.driver.session() as session:
            schema_query = """
            MATCH (n)
            WITH labels(n)[0] as label, keys(n) as props
            RETURN DISTINCT label, props
            LIMIT 100
            """

            result = session.run(schema_query)

            schema_dict = {}
            for record in result:
                label = record['label']
                props = record['props']
                if label not in schema_dict:
                    schema_dict[label] = set()
                schema_dict[label].update(props)

            rel_query = """
            MATCH (a)-[r]->(b)
            RETURN DISTINCT type(r) as rel_type,
                   labels(a)[0] as from_label,
                   labels(b)[0] as to_label
            LIMIT 100
            """

            rel_result = session.run(rel_query)
            relationships = []
            for record in rel_result:
                relationships.append(
                    f"({record['from_label']})-[{record['rel_type']}]->({record['to_label']})"
                )

            schema_text = "KNOWLEDGE GRAPH SCHEMA:\n\n"
            schema_text += "Node Types and Properties:\n"
            for label, props in schema_dict.items():
                schema_text += f"- {label}: {', '.join(sorted(props))}\n"

            schema_text += "\nRelationships:\n"
            for rel in sorted(set(relationships)):
                schema_text += f"- {rel}\n"

            return schema_text

    def execute_query(self, cypher_query: str) -> List[Dict[str, Any]]:
        """
        Execute a Cypher query and return results

        Args:
            cypher_query: Cypher query string

        Returns:
            List of result records as dictionaries
        """
        with self.driver.session() as session:
            try:
                result = session.run(cypher_query)
                records = [dict(record) for record in result]
                return records
            except Exception as e:
                print(f"Query execution error: {e}")
                return []

    def format_context(self, query_results: List[Dict[str, Any]]) -> str:
        """
        Format query results as context for answer generation

        Args:
            query_results: List of query result records

        Returns:
            Formatted context string
        """
        if not query_results:
            return "No relevant information found in the knowledge graph."

        context = "RETRIEVED FACTS FROM KNOWLEDGE GRAPH:\n\n"

        for idx, record in enumerate(query_results, 1):
            context += f"Fact {idx}:\n"
            for key, value in record.items():
                if hasattr(value, 'items'):
                    context += f"  {key}: {dict(value)}\n"
                else:
                    context += f"  {key}: {value}\n"
            context += "\n"

        return context

    def close(self):
        """Close Neo4j driver connection"""
        self.driver.close()
