"""
Setup Vector Indexes and Populate Data for RAG Patterns 2 and 3
This script should be run once to set up the Neo4j database for the enhanced RAG system.

Run this script from the Assignment_4 directory:
    python setup_vector_indexes.py

Prerequisites:
1. Neo4j database should already be populated with the product graph
2. Ollama should be running with the embedding model available
3. Environment variables should be set (NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD)
"""

import os
import sys
import json
from pathlib import Path


from dotenv import load_dotenv
from neo4j import GraphDatabase

from qa_app.managers.embedding_manager import EmbeddingManager

load_dotenv("qa_app/.env")

# Configuration
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "nomic-embed-text")
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")


def get_driver():
    """Get Neo4j driver"""
    return GraphDatabase.driver(
        os.getenv("NEO4J_URI"),
        auth=(os.getenv("NEO4J_USER"), os.getenv("NEO4J_PASSWORD"))
    )


def get_embedding_dimension():
    """Get embedding dimension from the model"""
    
    em = EmbeddingManager(model=EMBEDDING_MODEL, ollama_url=OLLAMA_URL)
    dim = em.get_embedding_dimension()
    print(f"Detected embedding dimension: {dim}")
    return dim


def create_vector_indexes(driver, embedding_dim: int):
    """Create vector indexes in Neo4j for Pattern 2 and Pattern 3"""
    
    with driver.session() as session:
        # Create index for Pattern 2: Question-Query pairs
        print("\nCreating vector index for Pattern 2 (Question-Query pairs)...")
        try:
            session.run("""
                CREATE VECTOR INDEX question_query_embeddings IF NOT EXISTS
                FOR (qq:QuestionQuery)
                ON (qq.embedding)
                OPTIONS {indexConfig: {
                    `vector.dimensions`: $dim,
                    `vector.similarity_function`: 'cosine'
                }}
            """, {"dim": embedding_dim})
            print("Created question_query_embeddings index")
        except Exception as e:
            if "already exists" in str(e).lower():
                print("question_query_embeddings index already exists")
            else:
                print(f"Error creating index: {e}")

        # Create index for Pattern 3: KG Facts
        print("\nCreating vector index for Pattern 3 (KG Facts)...")
        try:
            session.run("""
                CREATE VECTOR INDEX fact_embeddings IF NOT EXISTS
                FOR (f:Fact)
                ON (f.embedding)
                OPTIONS {indexConfig: {
                    `vector.dimensions`: $dim,
                    `vector.similarity_function`: 'cosine'
                }}
            """, {"dim": embedding_dim})
            print("Created fact_embeddings index")
        except Exception as e:
            if "already exists" in str(e).lower():
                print("fact_embeddings index already exists")
            else:
                print(f"Error creating index: {e}")


def populate_question_query_pairs(driver):
    """Populate Pattern 2: Question-Query pairs with embeddings"""
    print("\n" + "=" * 60)
    print("Populating Pattern 2: Question-Query Pairs")
    print("=" * 60)
    
    em = EmbeddingManager(model=EMBEDDING_MODEL, ollama_url=OLLAMA_URL)
    
    # Curated question-query pairs covering various query patterns
    question_query_pairs = [
        # Rating-based queries
        ("What are the lowest rated products?",
         "MATCH (p:Product) RETURN p.name, p.average_rating ORDER BY p.average_rating ASC"),
        ("What are the highest rated products?",
         "MATCH (p:Product) RETURN p.name, p.average_rating ORDER BY p.average_rating DESC"),
        ("Which products have ratings above 4.5?",
         "MATCH (p:Product) WHERE p.average_rating > 4.5 RETURN p.name, p.average_rating ORDER BY p.average_rating DESC"),
        ("Show me products with poor ratings",
         "MATCH (p:Product) WHERE p.average_rating < 3.5 RETURN p.name, p.average_rating ORDER BY p.average_rating ASC"),
        
        # Price-based queries
        ("Which products cost less than $50?",
         "MATCH (p:Product) WHERE p.price < 50 RETURN p.name, p.price ORDER BY p.price ASC"),
        ("What are the most expensive products?",
         "MATCH (p:Product) RETURN p.name, p.price ORDER BY p.price DESC"),
        ("Show me products under $100",
         "MATCH (p:Product) WHERE p.price < 100 RETURN p.name, p.price ORDER BY p.price ASC"),
        ("What are the cheapest products available?",
         "MATCH (p:Product) RETURN p.name, p.price ORDER BY p.price ASC"),
        
        # Category-based queries
        ("What electronics are available?",
         "MATCH (p:Product)-[:BELONGS_TO]->(c:Category) WHERE c.name = 'Electronics' RETURN p.name, p.price, p.average_rating"),
        ("Show me home appliances",
         "MATCH (p:Product)-[:BELONGS_TO]->(c:Category) WHERE c.name = 'Home Appliances' RETURN p.name, p.price, p.average_rating"),
        ("What clothing products do you have?",
         "MATCH (p:Product)-[:BELONGS_TO]->(c:Category) WHERE c.name = 'Clothing & Apparel' RETURN p.name, p.price, p.average_rating"),
        ("List products in Sports & Outdoors category",
         "MATCH (p:Product)-[:BELONGS_TO]->(c:Category) WHERE c.name = 'Sports & Outdoors' RETURN p.name, p.price, p.average_rating"),
        ("What kitchen products are there?",
         "MATCH (p:Product)-[:BELONGS_TO]->(c:Category) WHERE c.name = 'Kitchen & Dining' RETURN p.name, p.price, p.average_rating"),
        ("Show me health and beauty products",
         "MATCH (p:Product)-[:BELONGS_TO]->(c:Category) WHERE c.name = 'Health & Beauty' RETURN p.name, p.price, p.average_rating"),
        ("What home and garden products exist?",
         "MATCH (p:Product)-[:BELONGS_TO]->(c:Category) WHERE c.name = 'Home & Garden' RETURN p.name, p.price, p.average_rating"),
        
        # Brand-based queries
        ("Show me products from TechNova",
         "MATCH (p:Product)-[:MADE_BY]->(b:Brand) WHERE b.name = 'TechNova' RETURN p.name, p.price, p.average_rating"),
        ("What products does HomeEssentials make?",
         "MATCH (p:Product)-[:MADE_BY]->(b:Brand) WHERE b.name = 'HomeEssentials' RETURN p.name, p.price, p.average_rating"),
        ("List FitLife Pro products",
         "MATCH (p:Product)-[:MADE_BY]->(b:Brand) WHERE b.name = 'FitLife Pro' RETURN p.name, p.price, p.average_rating"),
        ("Show me EcoHome brand products",
         "MATCH (p:Product)-[:MADE_BY]->(b:Brand) WHERE b.name = 'EcoHome' RETURN p.name, p.price, p.average_rating"),
        ("What does GreenLiving manufacture?",
         "MATCH (p:Product)-[:MADE_BY]->(b:Brand) WHERE b.name = 'GreenLiving' RETURN p.name, p.price, p.average_rating"),
        
        # Availability queries
        ("Which products are out of stock?",
         "MATCH (p:Product) WHERE p.availability = 'Out of Stock' RETURN p.name, p.availability"),
        ("What products have low stock?",
         "MATCH (p:Product) WHERE p.availability = 'Low Stock' RETURN p.name, p.availability"),
        ("Show me products that are in stock",
         "MATCH (p:Product) WHERE p.availability = 'In Stock' RETURN p.name, p.price, p.availability"),
        
        # Sustainability queries
        ("Which products are sustainable?",
         "MATCH (p:Product) WHERE p.sustainable = true RETURN p.name, p.price, p.average_rating"),
        ("Show me eco-friendly products",
         "MATCH (p:Product) WHERE p.sustainable = true RETURN p.name, p.price, p.average_rating"),
        ("What sustainable products cost less than $100?",
         "MATCH (p:Product) WHERE p.sustainable = true AND p.price < 100 RETURN p.name, p.price"),
        
        # Feature-based queries
        ("Which products have wireless connectivity?",
         "MATCH (p:Product)-[:HAS_FEATURE]->(f:Feature) WHERE f.name = 'Wireless Connectivity' RETURN p.name, p.price"),
        ("Show me water resistant products",
         "MATCH (p:Product)-[:HAS_FEATURE]->(f:Feature) WHERE f.name = 'Water Resistant' RETURN p.name, p.price"),
        ("What products are dishwasher safe?",
         "MATCH (p:Product)-[:HAS_FEATURE]->(f:Feature) WHERE f.name = 'Dishwasher Safe' RETURN p.name, p.price"),
        ("List products with smart home compatibility",
         "MATCH (p:Product)-[:HAS_FEATURE]->(f:Feature) WHERE f.name = 'Smart Home Compatible' RETURN p.name, p.price"),
        ("Which products are energy efficient?",
         "MATCH (p:Product)-[:HAS_FEATURE]->(f:Feature) WHERE f.name = 'Energy Efficient' RETURN p.name, p.price"),
        ("Show me portable products",
         "MATCH (p:Product)-[:HAS_FEATURE]->(f:Feature) WHERE f.name = 'Portable' RETURN p.name, p.price"),
        
        # Material-based queries
        ("Which products contain bamboo?",
         "MATCH (p:Product)-[:CONTAINS]->(m:Material) WHERE m.name = 'Bamboo' RETURN p.name, p.price"),
        ("Show me products made with organic cotton",
         "MATCH (p:Product)-[:CONTAINS]->(m:Material) WHERE m.name = 'Organic Cotton' RETURN p.name, p.price"),
        ("What products use recycled materials?",
         "MATCH (p:Product)-[:CONTAINS]->(m:Material) WHERE m.name = 'Recycled Plastic' RETURN p.name, p.price"),
        ("List stainless steel products",
         "MATCH (p:Product)-[:CONTAINS]->(m:Material) WHERE m.name = 'Stainless Steel' RETURN p.name, p.price"),
        
        # Certification-based queries
        ("Which products have Energy Star certification?",
         "MATCH (p:Product)-[:CERTIFIED_BY]->(c:Certification) WHERE c.name = 'Energy Star' RETURN p.name, p.price"),
        ("Show me Fair Trade certified products",
         "MATCH (p:Product)-[:CERTIFIED_BY]->(c:Certification) WHERE c.name = 'Fair Trade' RETURN p.name, p.price"),
        
        # Country-based queries
        ("What products are made in Germany?",
         "MATCH (p:Product) WHERE p.country_of_origin = 'Germany' RETURN p.name, p.price, p.country_of_origin"),
        ("Show me products from Japan",
         "MATCH (p:Product) WHERE p.country_of_origin = 'Japan' RETURN p.name, p.price"),
        ("Which products come from Italy?",
         "MATCH (p:Product) WHERE p.country_of_origin = 'Italy' RETURN p.name, p.price"),
        
        # Complex queries
        ("Show me sustainable electronics",
         "MATCH (p:Product)-[:BELONGS_TO]->(c:Category) WHERE c.name = 'Electronics' AND p.sustainable = true RETURN p.name, p.price"),
        ("What are the best rated home appliances?",
         "MATCH (p:Product)-[:BELONGS_TO]->(c:Category) WHERE c.name = 'Home Appliances' RETURN p.name, p.average_rating ORDER BY p.average_rating DESC"),
        ("List all product categories",
         "MATCH (c:Category) RETURN c.name"),
        ("What brands are available?",
         "MATCH (b:Brand) RETURN b.name, b.country"),
    ]
    
    with driver.session() as session:
        print("Clearing existing QuestionQuery nodes...")
        session.run("MATCH (qq:QuestionQuery) DETACH DELETE qq")
        
        success_count = 0
        for question, cypher_query in question_query_pairs:
            print(f"  Adding: {question[:50]}...")
            
            embedding = em.get_embedding(question)
            if not embedding:
                print(f"Failed to generate embedding")
                continue
            
            try:
                session.run("""
                    CREATE (qq:QuestionQuery {
                        question: $question,
                        cypher_query: $cypher_query,
                        embedding: $embedding
                    })
                """, {
                    "question": question,
                    "cypher_query": cypher_query,
                    "embedding": embedding
                })
                success_count += 1
            except Exception as e:
                print(f"Error: {e}")
        
        print(f"\nAdded {success_count}/{len(question_query_pairs)} question-query pairs")


def populate_kg_facts(driver):
    """Populate Pattern 3: KG Facts with embeddings"""    
    print("\n" + "=" * 60)
    print("Populating Pattern 3: KG Facts")
    print("=" * 60)
    
    em = EmbeddingManager(model=EMBEDDING_MODEL, ollama_url=OLLAMA_URL)
    
    fact_queries = [
        # Product basic facts
        {
            "query": """
                MATCH (p:Product)
                RETURN 'Product ' + p.name + ' costs $' + toString(p.price) + 
                       ' and has an average rating of ' + toString(p.average_rating) AS fact_text,
                       p.name AS source,
                       'product_info' AS fact_type
            """,
            "description": "Product price and rating facts"
        },
        # Product availability
        {
            "query": """
                MATCH (p:Product)
                RETURN 'Product ' + p.name + ' has availability status: ' + p.availability AS fact_text,
                       p.name AS source,
                       'availability' AS fact_type
            """,
            "description": "Product availability facts"
        },
        # Product sustainability
        {
            "query": """
                MATCH (p:Product)
                RETURN 'Product ' + p.name + ' is ' + 
                       CASE WHEN p.sustainable THEN 'sustainable/eco-friendly' ELSE 'not marked as sustainable' END AS fact_text,
                       p.name AS source,
                       'sustainability' AS fact_type
            """,
            "description": "Product sustainability facts"
        },
        # Product origin
        {
            "query": """
                MATCH (p:Product)
                RETURN 'Product ' + p.name + ' is made in ' + p.country_of_origin AS fact_text,
                       p.name AS source,
                       'origin' AS fact_type
            """,
            "description": "Product origin facts"
        },
        # Category relationships
        {
            "query": """
                MATCH (p:Product)-[:BELONGS_TO]->(c:Category)
                RETURN 'Product ' + p.name + ' belongs to the ' + c.name + ' category' AS fact_text,
                       p.name AS source,
                       'category' AS fact_type
            """,
            "description": "Product-Category relationships"
        },
        # Brand relationships
        {
            "query": """
                MATCH (p:Product)-[:MADE_BY]->(b:Brand)
                RETURN 'Product ' + p.name + ' is manufactured by ' + b.name + 
                       ' (from ' + b.country + ')' AS fact_text,
                       p.name AS source,
                       'brand' AS fact_type
            """,
            "description": "Product-Brand relationships"
        },
        # Feature relationships
        {
            "query": """
                MATCH (p:Product)-[:HAS_FEATURE]->(f:Feature)
                RETURN 'Product ' + p.name + ' has the feature: ' + f.name AS fact_text,
                       p.name AS source,
                       'feature' AS fact_type
            """,
            "description": "Product-Feature relationships"
        },
        # Material relationships
        {
            "query": """
                MATCH (p:Product)-[:CONTAINS]->(m:Material)
                RETURN 'Product ' + p.name + ' is made with ' + m.name + 
                       ' (' + m.type + ', ' + 
                       CASE WHEN m.eco_friendly THEN 'eco-friendly' ELSE 'not eco-friendly' END + ')' AS fact_text,
                       p.name AS source,
                       'material' AS fact_type
            """,
            "description": "Product-Material relationships"
        },
        # Certification relationships
        {
            "query": """
                MATCH (p:Product)-[:CERTIFIED_BY]->(cert:Certification)
                RETURN 'Product ' + p.name + ' is certified by ' + cert.name + 
                       ' (' + cert.type + ')' AS fact_text,
                       p.name AS source,
                       'certification' AS fact_type
            """,
            "description": "Product-Certification relationships"
        },
        # Review summaries
        {
            "query": """
                MATCH (p:Product)-[:HAS_REVIEW]->(r:Review)
                RETURN 'Product ' + p.name + ' review: ' + r.summary + 
                       ' (sentiment score: ' + toString(r.sentiment_score) + ')' AS fact_text,
                       p.name AS source,
                       'review' AS fact_type
            """,
            "description": "Product reviews"
        },
        # Brand sustainability info
        {
            "query": """
                MATCH (b:Brand)
                RETURN 'Brand ' + b.name + ' is from ' + b.country + 
                       ', founded in ' + toString(b.founded_year) + 
                       CASE WHEN b.sustainability_focus THEN ', focuses on sustainability' ELSE '' END AS fact_text,
                       b.name AS source,
                       'brand_info' AS fact_type
            """,
            "description": "Brand information"
        },
        # Product compatibility
        {
            "query": """
                MATCH (p1:Product)-[:COMPATIBLE_WITH]->(p2:Product)
                RETURN 'Product ' + p1.name + ' is compatible with ' + p2.name AS fact_text,
                       p1.name AS source,
                       'compatibility' AS fact_type
            """,
            "description": "Product compatibility"
        },
        # Product accessories
        {
            "query": """
                MATCH (p:Product)-[:HAS_ACCESSORY]->(a:Accessory)
                RETURN 'Product ' + p.name + ' has accessory: ' + a.name + 
                       ' ($' + toString(a.price) + ')' AS fact_text,
                       p.name AS source,
                       'accessory' AS fact_type
            """,
            "description": "Product accessories"
        },
    ]
    
    with driver.session() as session:
        print("Clearing existing Fact nodes...")
        session.run("MATCH (f:Fact) DETACH DELETE f")
        
        total_facts = 0
        
        for fact_config in fact_queries:
            print(f"\nExtracting: {fact_config['description']}...")
            
            try:
                result = session.run(fact_config["query"])
                records = list(result)
                
                for record in records:
                    fact_text = record["fact_text"]
                    source = record["source"]
                    fact_type = record["fact_type"]
                    
                    embedding = em.get_embedding(fact_text)
                    if not embedding:
                        continue
                    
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
                    total_facts += 1
                
                print(f"Added {len(records)} facts")
                
            except Exception as e:
                print(f"Error: {e}")
        
        print(f"\nTotal facts added: {total_facts}")


def verify_setup(driver):
    """Verify the setup was successful"""
    print("\n" + "=" * 60)
    print("Verifying Setup")
    print("=" * 60)
    
    with driver.session() as session:
        # Check indexes
        print("\nVector Indexes:")
        result = session.run("SHOW INDEXES YIELD name, type WHERE type = 'VECTOR'")
        indexes = list(result)
        for idx in indexes:
            print(f"{idx['name']}")
        
        if not indexes:
            print("No vector indexes found")
        
        # Check QuestionQuery count
        result = session.run("MATCH (qq:QuestionQuery) RETURN count(qq) as count")
        qq_count = result.single()["count"]
        print(f"\nPattern 2 - Question-Query pairs: {qq_count}")
        
        # Check Fact count
        result = session.run("MATCH (f:Fact) RETURN count(f) as count")
        fact_count = result.single()["count"]
        print(f"Pattern 3 - KG Facts: {fact_count}")
        
        # Sample some facts
        if fact_count > 0:
            print("\nSample Facts:")
            result = session.run("MATCH (f:Fact) RETURN f.text AS text LIMIT 3")
            for record in result:
                print(f"  - {record['text'][:80]}...")


def main():
    """Main setup function"""
    print("=" * 60)
    print("RAG Vector Index Setup for Neo4j")
    print("=" * 60)
    
    # Check environment
    required_vars = ["NEO4J_URI", "NEO4J_USER", "NEO4J_PASSWORD"]
    missing = [v for v in required_vars if not os.getenv(v)]
    if missing:
        print(f"Error: Missing environment variables: {missing}")
        print("Please set these in your .env file")
        return
    
    driver = get_driver()
    
    try:
        print("\nChecking embedding model...")
        embedding_dim = get_embedding_dimension()
        
        create_vector_indexes(driver, embedding_dim)
        
        # Populate Pattern 2 data
        populate_question_query_pairs(driver)
        
        # Populate Pattern 3 data
        populate_kg_facts(driver)
        
        verify_setup(driver)
        
        print("\n" + "=" * 60)
        print("Setup Complete!")
        print("=" * 60)
        print("\nYou can now use the QA system with all three patterns:")
        print("  - Pattern 1: Schema-based (always available)")
        print("  - Pattern 2: Similarity-based (question-query pairs)")
        print("  - Pattern 3: Semantic facts retrieval")
        
    finally:
        driver.close()


if __name__ == "__main__":
    main()
