# Assignment 1 — QA System and Knowledge Graph Specifications

This assignment was the planning phase for the entire project — defining the domain, the
system's purpose, the competency questions it must answer, and the structure of the
knowledge graph. These specifications were then implemented across Assignments 2–4.

---

## Task 1 — Domain and Scenario

**Domain**: Products and Retail

**Scenario**: *Smart Product Catalog Assistant* — a QA system that answers questions about
products, features, and brands using a knowledge graph.

---

## Task 2 — System Description

**What the system does**

The QA system is an intelligent assistant that allows users to ask natural-language questions
about products in a company's catalog. It provides information on product features,
specifications, brands, categories, pricing, compatibility, and sustainability attributes.

**Who the users are**

Product managers, sales and marketing teams, customer support agents, and executives who
need quick access to detailed product information.

**Why it is useful**

Reduces the time and effort required to search through large, heterogeneous product data,
eliminates inconsistencies in manual lookups, and provides actionable insights in real time.
By enabling intelligent reasoning over product relationships, the system helps improve
operational efficiency, enhance customer support, and support data-driven decisions.

---

## Task 3 — Competency Questions

The knowledge graph must be able to answer the following 20 questions:

1. What is the price of Product X?
2. Who manufactures Product Y?
3. What materials is Product Z made from?
4. Which brand produces Product A?
5. What are the main ingredients or components of Product B?
6. Which products are compatible with Product X?
7. What accessories work with Product Y?
8. Which products are made by the same manufacturer as Product Z?
9. Which eco-friendly products belong to the Home Cleaning category?
10. Which brands offer both vegan and gluten-free product options?
11. Which brands have the largest number of sustainable products?
12. What are the most common materials used in Category X?
13. Which categories include products with an average rating above 4.5 stars?
14. Which products under Price X offer the most features?
15. Which products have recyclable packaging and are locally produced?
16. What are some popular features mentioned about Product X?
17. Which new products are trending in Category Y this month?
18. What are the best-rated eco-friendly products in Category Z?
19. What differences exist between the latest version and the previous version of Product A?
20. Which brands focus on sustainability, according to their product descriptions and certifications?

---

## Task 4 — Knowledge Graph Requirements

The graph integrates both structured data (specifications, prices) and descriptive/textual
data (reviews, feature summaries) to support different levels of query complexity.

### Nodes

| Node | Key Properties |
|------|---------------|
| **Product** | name, description, product_code, price, features, specifications, average_rating, availability |
| **Brand / Manufacturer** | brand_name, country_of_origin, related_products |
| **Category** | name, description |
| **Material / Ingredient** | name, type, recyclable, eco_friendly |
| **Certification / Label** | name, issuing_body, type (sustainability / quality) |
| **Compatibility** | (relationship-level, between products) |
| **Customer Feedback** | aggregate or summarised reviews and ratings |

### Relationships

| Relationship | Description |
|-------------|-------------|
| `belongs_to` | Links a product to its category |
| `made_by` | Links a product to a brand or manufacturer |
| `contains` | Links a product to its materials or ingredients |
| `compatible_with` | Connects related or complementary products |
| `certified_by` | Connects products to sustainability or quality certifications |
| `has_feature` | Links products to functional or descriptive attributes |
| `is_variant_of` | Links products that are versions or models of one another |
| `has_review` | Links products to textual reviews or summarised feedback |

---

