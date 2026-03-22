"""
Evaluation Dataset for Entity Extraction
Contains 11 texts with ground truth labels for Brand and Product entities.
"""

EVALUATION_DATA = [
    {
        "id": 1,
        "text": "Apple launched a new series of iPhones that included a new titanium shell, a faster chip and improved video game playing abilities.",
        "brands": ["Apple"],
        "products": ["iPhone", "iPhones"],
        "source": "https://www.reuters.com/technology/apples-iphone-15-launch-clouded-by-china-problems-2023-09-12/"
    },
    {
        "id": 2,
        "text": "Enter your destination and your Model S will manage your drive, from start to finish. Full Self-Driving (Supervised) provides advanced features that offer more active guidance and assisted driving under your active supervision.",
        "brands": ["Tesla"],
        "products": ["Model S"],
        "source": "https://www.tesla.com/models"
    },
    {
        "id": 3,
        "text": "The Air Jordan 1s are an integral part of Nike's brand identity",
        "brands": ["Nike"],
        "products": ["Air Jordan 1s"],
        "source": "https://news.designrush.com/nike-goes-back-in-time-with-an-origin-story-of-its-air-jordan-sneaker"
    },
    {
        "id": 4,
        "text": "Sony's PlayStation 5 gaming consoles in the US will jump by around $50 (£37.16) from Thursday as the Japanese technology giant grapples with rising costs and a slowing video game market.",
        "brands": ["Sony"],
        "products": ["PlayStation 5"],
        "source": "https://www.bbc.com/news/articles/cy081prg9jjo"
    },
    {
        "id": 5,
        "text": "The history of the LEGO® Star Wars™ Death Star™ sets: from the galaxy's deadliest battle station to a LEGO Star Wars legacy",
        "brands": ["LEGO"],
        "products": ["LEGO Star Wars Death Star sets", "LEGO Star Wars Death Star"],
        "source": "https://www.lego.com/en-gr/themes/star-wars/article/history-of-the-lego-star-wars-death-star"
    },
    {
        "id": 6,
        "text": "Adidas sneakers have become bonafide street style staples. The Taekwondo, Tokyo, and Japan styles are the latest to take rise",
        "brands": ["Adidas"],
        "products": ["Taekwondo", "Tokyo", "Japan"],
        "source": "https://www.vogue.com/article/best-adidas-sneakers"
    },
    {
        "id": 7,
        "text": "Yaris Hatchback is the fourth generation of Toyota's familiar supermini, on sale since 2020",
        "brands": ["Toyota"],
        "products": ["Yaris Hatchback"],
        "source": "https://www.topgear.com/car-reviews/toyota/yaris"
    },
    {
        "id": 8,
        "text": "McDonald's has succeeded because they have brilliantly incorporated local flavours and ingredients – from the McRaclette in Switzerland",
        "brands": ["McDonald's"],
        "products": ["McRaclette"],
        "source": "https://www.bbc.com/travel/article/20250904-inside-the-worlds-local-mcdonalds"
    },
    {
        "id": 9,
        "text": "Nivea Creme launched in 1911 and revolutionized skin care as the first stable oil-and-water-based cream in the world.",
        "brands": ["Nivea"],
        "products": ["Nivea Creme"],
        "source": "https://www.forbes.com/companies/nivea/"
    },
    {
        "id": 10,
        "text": "It's an aphorism that, in retrospect, Dell's team would have done well to frame and put on the wall. Since its inception in 2012, several generations of the XPS 13 have come and gone.",
        "brands": ["Dell"],
        "products": ["XPS 13"],
        "source": "https://www.itpro.com/hardware/laptops/dell-xps-13-9350-review-too-little-too-late"
    },
    {
        "id": 11,
        "text": "Ha, like you need ask. It's the Ford Mustang, of which more than 10 million have been sold since it galloped onto the scene in 1964.",
        "brands": ["Ford"],
        "products": ["Mustang"],
        "source": "https://www.topgear.com/car-reviews/ford/mustang"
    }
]


def get_evaluation_texts():
    """Return list of texts for evaluation."""
    return [item["text"] for item in EVALUATION_DATA]


def get_ground_truth():
    """Return ground truth labels for evaluation."""
    ground_truth = []
    for item in EVALUATION_DATA:
        # Normalize ground truth: create entity dicts similar to extractor output
        entities = []

        # Add brands
        for brand in item["brands"]:
            entities.append({
                "term": brand,
                "class": "Brand",
                "text_id": item["id"]
            })

        # Add products
        for product in item["products"]:
            entities.append({
                "term": product,
                "class": "Product",
                "text_id": item["id"]
            })

        ground_truth.append({
            "text_id": item["id"],
            "text": item["text"],
            "entities": entities
        })

    return ground_truth


def get_all_ground_truth_entities():
    """Return flat list of all ground truth entities."""
    all_entities = []
    for item in EVALUATION_DATA:
        for brand in item["brands"]:
            all_entities.append({
                "term": brand,
                "class": "Brand",
                "text_id": item["id"]
            })
        for product in item["products"]:
            all_entities.append({
                "term": product,
                "class": "Product",
                "text_id": item["id"]
            })
    return all_entities
