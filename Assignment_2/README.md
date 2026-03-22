# Assignment 2 — Knowledge Graph Schema Design

This assignment translated the specifications from Assignment 1 into a concrete graph schema
using Neo4j, along with sample data and Cypher queries to validate the design against the
competency questions.

---

## Task 1 — Schema Design

**Tool**: Neo4j — chosen for its simple, intuitive graph representation.

### Design Approach

1. Identified key entities from the Assignment 1 requirements: Product, Brand, Category, Material, etc.
2. Identified key relationships: `MADE_BY`, `BELONGS_TO`, `CONTAINS`, etc.

### Modeling Choices

- **Products are central nodes** connected to all supporting entities.
- **Certifications** are separate nodes to support sustainability queries.
- **Materials and Features** modeled as individual nodes (not lists) for reusability across products.
- **Customer feedback** modeled via Review nodes to allow semantic linkage to Feature entities.
- **Compatibility** modeled as a symmetric `:COMPATIBLE_WITH` relationship between Product nodes.

---

## Full Schema

### Nodes

| Node Label | Description | Key Properties |
|------------|-------------|----------------|
| **Product** | Individual product in the catalog | product_id, name, description, price, average_rating, availability, release_date, version, country_of_origin |
| **Brand** | Brand or manufacturer | brand_id, name, country, founded_year, sustainability_focus (bool), website |
| **Category** | Product grouping | category_id, name, description, average_price, trend_score |
| **Material** | Materials or ingredients used | material_id, name, type (organic/synthetic/chemical), recyclable (bool), eco_friendly (bool) |
| **Certification** | Sustainability or quality certifications | cert_id, name, issuing_body, valid_until, type (sustainability/quality/safety) |
| **Feature** | Product features or functional attributes | feature_id, name, description, popularity_score |
| **Review** | Aggregated or summarised customer feedback | review_id, sentiment_score, summary, source, timestamp |
| **Accessory** | Compatible add-ons for a product | accessory_id, name, type, price |

### Relationships

| Relationship | Direction | Description |
|-------------|-----------|-------------|
| `(:Product)-[:MADE_BY]->(:Brand)` | → | Product is manufactured by a Brand |
| `(:Product)-[:BELONGS_TO]->(:Category)` | → | Product belongs to a category |
| `(:Product)-[:CONTAINS]->(:Material)` | → | Product contains a material or ingredient |
| `(:Product)-[:CERTIFIED_BY]->(:Certification)` | → | Product holds a certification |
| `(:Product)-[:HAS_FEATURE]->(:Feature)` | → | Product has a specific feature |
| `(:Product)-[:HAS_REVIEW]->(:Review)` | → | Product has summarised customer feedback |
| `(:Product)-[:COMPATIBLE_WITH]->(:Product)` | ↔ | Two products are compatible |
| `(:Product)-[:IS_VARIANT_OF]->(:Product)` | ↔ | Product is a variant of another |
| `(:Product)-[:HAS_ACCESSORY]->(:Accessory)` | → | Product has related accessories |
| `(:Material)-[:SUPPLIED_BY]->(:Supplier)` | → | Material is sourced from a supplier |
| `(:Brand)-[:OFFERS]->(:Category)` | → | Brand offers products in this category |
| `(:Brand)-[:HAS_CERTIFICATION]->(:Certification)` | → | Brand holds a certification |
| `(:Category)-[:INCLUDES]->(:Product)` | → | Category contains products |
| `(:Review)-[:MENTIONS_FEATURE]->(:Feature)` | → | Review comments on a feature |

---

## Task 2 — Sample Data and Cypher Queries

Dummy data was created to validate the schema against the competency questions from Assignment 1.

### Example Queries

**What is the price of a product?**
```cypher
MATCH (p:Product {name: 'EcoClean Spray'})
RETURN p.name AS Product, p.price AS Price;
-- "EcoClean Spray"  5.99
```

**Who manufactures a product?**
```cypher
MATCH (p:Product {name: 'SmartVac 3000'})-[:MADE_BY]->(b:Brand)
RETURN p.name AS Product, b.name AS Manufacturer;
-- "SmartVac 3000"  "TechNova"
```

**Which products are compatible with a given product?**
```cypher
MATCH (p:Product {name: 'EcoClean Spray'})-[:COMPATIBLE_WITH]->(other:Product)
RETURN p.name AS Product, collect(other.name) AS CompatibleProducts;
-- "EcoClean Spray"  ["EcoClean Refill"]
```

**What materials is a product made from?**
```cypher
MATCH (p:Product {name: 'EcoClean Spray'})-[:CONTAINS]->(m:Material)
RETURN p.name AS Product, collect(m.name) AS Materials;
-- "EcoClean Spray"  ["Bamboo"]
```

**Which brands have the most sustainable products?**
```cypher
MATCH (b:Brand)<-[:MADE_BY]-(p:Product)
WHERE p.sustainable = true
RETURN b.name AS Brand, count(p) AS SustainableProductCount
ORDER BY SustainableProductCount DESC;
-- "EcoClean"  2
```

---

## LLM Usage

LLM prompts were used to assist with schema design and data creation:

1. Provided Assignment 1 as context, then asked: *"Create the graph schema with the entities and relationships from the context. Provide queries that will be used with Neo4j."*
2. After schema creation: *"Provide a query that will create dummy data for the created schema."*
3. Validated with competency questions: *"Provide the Cypher queries that will answer the following questions: [competency questions from A1]."*

All suggestions were reviewed and adapted as needed.

---

## Files

| File | Description |
|------|-------------|
| `movies_graph_rdf_owl.owl` | RDF/OWL ontology file (open with [Protégé](https://protege.stanford.edu/)) |

> **Note**: To restore the Neo4j database from a backup: Neo4j Aura → Instances → Snapshots → Restore from backup file.
