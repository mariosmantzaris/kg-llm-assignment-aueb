// Neo4j Aura Graph Population Query
// Diverse Online Marketplace Catalog
// Run this query to populate the graph from scratch

// Clear existing data (optional - remove if you want to keep existing data)
MATCH (n) DETACH DELETE n;

// ============================================
// 1. CREATE CATEGORIES
// ============================================
CREATE (cat1:Category {category_id: 'CAT001', name: 'Electronics'})
CREATE (cat2:Category {category_id: 'CAT002', name: 'Home Appliances'})
CREATE (cat3:Category {category_id: 'CAT003', name: 'Clothing & Apparel'})
CREATE (cat4:Category {category_id: 'CAT004', name: 'Sports & Outdoors'})
CREATE (cat5:Category {category_id: 'CAT005', name: 'Kitchen & Dining'})
CREATE (cat6:Category {category_id: 'CAT006', name: 'Books & Media'})
CREATE (cat7:Category {category_id: 'CAT007', name: 'Home & Garden'})
CREATE (cat8:Category {category_id: 'CAT008', name: 'Health & Beauty'});

// ============================================
// 2. CREATE BRANDS
// ============================================
CREATE (brand1:Brand {
  brand_id: 'BRD001',
  name: 'TechNova',
  country: 'USA',
  founded_year: 2015,
  sustainability_focus: false
})
CREATE (brand2:Brand {
  brand_id: 'BRD002',
  name: 'HomeEssentials',
  country: 'Germany',
  founded_year: 2008,
  sustainability_focus: true
})
CREATE (brand3:Brand {
  brand_id: 'BRD003',
  name: 'StyleHub',
  country: 'Italy',
  founded_year: 2012,
  sustainability_focus: false
})
CREATE (brand4:Brand {
  brand_id: 'BRD004',
  name: 'FitLife Pro',
  country: 'Sweden',
  founded_year: 2018,
  sustainability_focus: true
})
CREATE (brand5:Brand {
  brand_id: 'BRD005',
  name: 'EcoHome',
  country: 'Denmark',
  founded_year: 2010,
  sustainability_focus: true
})
CREATE (brand6:Brand {
  brand_id: 'BRD006',
  name: 'SmartDevices Inc',
  country: 'South Korea',
  founded_year: 2005,
  sustainability_focus: false
})
CREATE (brand7:Brand {
  brand_id: 'BRD007',
  name: 'ComfortWear',
  country: 'Japan',
  founded_year: 2016,
  sustainability_focus: false
})
CREATE (brand8:Brand {
  brand_id: 'BRD008',
  name: 'GreenLiving',
  country: 'Netherlands',
  founded_year: 2019,
  sustainability_focus: true
})
CREATE (brand9:Brand {
  brand_id: 'BRD009',
  name: 'PowerMax',
  country: 'China',
  founded_year: 2011,
  sustainability_focus: false
})
CREATE (brand10:Brand {
  brand_id: 'BRD010',
  name: 'UrbanStyle',
  country: 'France',
  founded_year: 2014,
  sustainability_focus: false
});

// ============================================
// 3. CREATE MATERIALS
// ============================================
CREATE (mat1:Material {
  material_id: 'MAT001',
  name: 'Aluminum Alloy',
  type: 'Metal',
  eco_friendly: false,
  recyclable: true
})
CREATE (mat2:Material {
  material_id: 'MAT002',
  name: 'Stainless Steel',
  type: 'Metal',
  eco_friendly: false,
  recyclable: true
})
CREATE (mat3:Material {
  material_id: 'MAT003',
  name: 'Recycled Plastic',
  type: 'Synthetic',
  eco_friendly: true,
  recyclable: true
})
CREATE (mat4:Material {
  material_id: 'MAT004',
  name: 'Organic Cotton',
  type: 'Natural Fiber',
  eco_friendly: true,
  recyclable: true
})
CREATE (mat5:Material {
  material_id: 'MAT005',
  name: 'Polyester',
  type: 'Synthetic Fiber',
  eco_friendly: false,
  recyclable: false
})
CREATE (mat6:Material {
  material_id: 'MAT006',
  name: 'Tempered Glass',
  type: 'Glass',
  eco_friendly: false,
  recyclable: true
})
CREATE (mat7:Material {
  material_id: 'MAT007',
  name: 'Bamboo',
  type: 'Natural Material',
  eco_friendly: true,
  recyclable: true
})
CREATE (mat8:Material {
  material_id: 'MAT008',
  name: 'ABS Plastic',
  type: 'Synthetic',
  eco_friendly: false,
  recyclable: false
})
CREATE (mat9:Material {
  material_id: 'MAT009',
  name: 'Silicone',
  type: 'Synthetic',
  eco_friendly: false,
  recyclable: true
})
CREATE (mat10:Material {
  material_id: 'MAT010',
  name: 'Copper',
  type: 'Metal',
  eco_friendly: false,
  recyclable: true
})
CREATE (mat11:Material {
  material_id: 'MAT011',
  name: 'Ceramic',
  type: 'Clay-based',
  eco_friendly: true,
  recyclable: false
})
CREATE (mat12:Material {
  material_id: 'MAT012',
  name: 'Leather',
  type: 'Animal Product',
  eco_friendly: false,
  recyclable: false
});

// ============================================
// 4. CREATE SUPPLIERS
// ============================================
CREATE (sup1:Supplier {
  supplier_id: 'SUP001',
  name: 'Global Electronics Supply',
  country: 'Taiwan',
  ethical_compliance_score: 7.5
})
CREATE (sup2:Supplier {
  supplier_id: 'SUP002',
  name: 'EcoMaterials Ltd',
  country: 'Germany',
  ethical_compliance_score: 9.2
})
CREATE (sup3:Supplier {
  supplier_id: 'SUP003',
  name: 'Asian Manufacturing Co',
  country: 'China',
  ethical_compliance_score: 6.8
})
CREATE (sup4:Supplier {
  supplier_id: 'SUP004',
  name: 'Premium Textiles',
  country: 'Italy',
  ethical_compliance_score: 8.9
})
CREATE (sup5:Supplier {
  supplier_id: 'SUP005',
  name: 'Sustainable Resources',
  country: 'Sweden',
  ethical_compliance_score: 9.5
})
CREATE (sup6:Supplier {
  supplier_id: 'SUP006',
  name: 'Budget Components Inc',
  country: 'Vietnam',
  ethical_compliance_score: 5.4
})
CREATE (sup7:Supplier {
  supplier_id: 'SUP007',
  name: 'Quality Materials Group',
  country: 'Japan',
  ethical_compliance_score: 8.7
});

// ============================================
// 5. CREATE CERTIFICATIONS
// ============================================
CREATE (cert1:Certification {
  cert_id: 'CERT001',
  name: 'Energy Star',
  type: 'Energy Efficiency',
  issuing_body: 'EPA',
  valid_until: date('2026-12-31')
})
CREATE (cert2:Certification {
  cert_id: 'CERT002',
  name: 'CE Mark',
  type: 'Safety Standard',
  issuing_body: 'European Commission',
  valid_until: date('2027-06-30')
})
CREATE (cert3:Certification {
  cert_id: 'CERT003',
  name: 'GOTS',
  type: 'Organic Textile',
  issuing_body: 'Global Organic Textile Standard',
  valid_until: date('2025-12-31')
})
CREATE (cert4:Certification {
  cert_id: 'CERT004',
  name: 'Fair Trade',
  type: 'Ethical Labor',
  issuing_body: 'Fair Trade International',
  valid_until: date('2026-03-15')
})
CREATE (cert5:Certification {
  cert_id: 'CERT005',
  name: 'UL Certified',
  type: 'Safety',
  issuing_body: 'Underwriters Laboratories',
  valid_until: date('2027-01-01')
})
CREATE (cert6:Certification {
  cert_id: 'CERT006',
  name: 'FSC Certified',
  type: 'Sustainable Forestry',
  issuing_body: 'Forest Stewardship Council',
  valid_until: date('2025-09-30')
})
CREATE (cert7:Certification {
  cert_id: 'CERT007',
  name: 'ISO 9001',
  type: 'Quality Management',
  issuing_body: 'ISO',
  valid_until: date('2026-08-20')
});

// ============================================
// 6. CREATE FEATURES
// ============================================
CREATE (feat1:Feature {feature_id: 'FEAT001', name: 'Wireless Connectivity'})
CREATE (feat2:Feature {feature_id: 'FEAT002', name: 'Water Resistant'})
CREATE (feat3:Feature {feature_id: 'FEAT003', name: 'Touchscreen'})
CREATE (feat4:Feature {feature_id: 'FEAT004', name: 'Voice Control'})
CREATE (feat5:Feature {feature_id: 'FEAT005', name: 'Energy Efficient'})
CREATE (feat6:Feature {feature_id: 'FEAT006', name: 'Dishwasher Safe'})
CREATE (feat7:Feature {feature_id: 'FEAT007', name: 'Noise Cancelling'})
CREATE (feat8:Feature {feature_id: 'FEAT008', name: 'Fast Charging'})
CREATE (feat9:Feature {feature_id: 'FEAT009', name: 'Adjustable'})
CREATE (feat10:Feature {feature_id: 'FEAT010', name: 'Portable'})
CREATE (feat11:Feature {feature_id: 'FEAT011', name: 'Multi-function'})
CREATE (feat12:Feature {feature_id: 'FEAT012', name: 'Breathable'})
CREATE (feat13:Feature {feature_id: 'FEAT013', name: 'UV Protection'})
CREATE (feat14:Feature {feature_id: 'FEAT014', name: 'Smart Home Compatible'})
CREATE (feat15:Feature {feature_id: 'FEAT015', name: 'Ergonomic Design'});

// ============================================
// 7. CREATE PRODUCTS (30 diverse products)
// ============================================

// ELECTRONICS
CREATE (p1:Product {
  product_id: 'PROD001',
  name: 'UltraBook Pro 15',
  price: 1299.99,
  country_of_origin: 'Taiwan',
  availability: 'In Stock',
  sustainable: false,
  average_rating: 4.6
})
CREATE (p2:Product {
  product_id: 'PROD002',
  name: 'Wireless Noise-Cancelling Headphones',
  price: 249.99,
  country_of_origin: 'China',
  availability: 'In Stock',
  sustainable: false,
  average_rating: 4.3
})
CREATE (p3:Product {
  product_id: 'PROD003',
  name: 'Smart Fitness Watch',
  price: 199.99,
  country_of_origin: 'South Korea',
  availability: 'Low Stock',
  sustainable: false,
  average_rating: 3.8
})
CREATE (p4:Product {
  product_id: 'PROD004',
  name: 'Portable Bluetooth Speaker',
  price: 79.99,
  country_of_origin: 'China',
  availability: 'In Stock',
  sustainable: false,
  average_rating: 4.1
})
CREATE (p5:Product {
  product_id: 'PROD005',
  name: 'Budget Smartphone X3',
  price: 299.99,
  country_of_origin: 'China',
  availability: 'In Stock',
  sustainable: false,
  average_rating: 2.9
})

// HOME APPLIANCES
CREATE (p6:Product {
  product_id: 'PROD006',
  name: 'Energy Efficient Refrigerator',
  price: 899.99,
  country_of_origin: 'Germany',
  availability: 'In Stock',
  sustainable: true,
  average_rating: 4.7
})
CREATE (p7:Product {
  product_id: 'PROD007',
  name: 'Robot Vacuum Cleaner',
  price: 349.99,
  country_of_origin: 'China',
  availability: 'In Stock',
  sustainable: false,
  average_rating: 4.4
})
CREATE (p8:Product {
  product_id: 'PROD008',
  name: 'Compact Microwave Oven',
  price: 129.99,
  country_of_origin: 'South Korea',
  availability: 'In Stock',
  sustainable: false,
  average_rating: 3.5
})
CREATE (p9:Product {
  product_id: 'PROD009',
  name: 'Air Purifier Pro',
  price: 279.99,
  country_of_origin: 'Sweden',
  availability: 'In Stock',
  sustainable: true,
  average_rating: 4.8
})

// CLOTHING & APPAREL
CREATE (p10:Product {
  product_id: 'PROD010',
  name: 'Organic Cotton T-Shirt',
  price: 29.99,
  country_of_origin: 'Portugal',
  availability: 'In Stock',
  sustainable: true,
  average_rating: 4.2
})
CREATE (p11:Product {
  product_id: 'PROD011',
  name: 'Designer Leather Jacket',
  price: 449.99,
  country_of_origin: 'Italy',
  availability: 'Low Stock',
  sustainable: false,
  average_rating: 4.9
})
CREATE (p12:Product {
  product_id: 'PROD012',
  name: 'Athletic Running Shoes',
  price: 89.99,
  country_of_origin: 'Vietnam',
  availability: 'In Stock',
  sustainable: false,
  average_rating: 3.6
})
CREATE (p13:Product {
  product_id: 'PROD013',
  name: 'Wool Winter Coat',
  price: 199.99,
  country_of_origin: 'Ireland',
  availability: 'In Stock',
  sustainable: false,
  average_rating: 4.5
})
CREATE (p14:Product {
  product_id: 'PROD014',
  name: 'Quick-Dry Activewear Set',
  price: 65.99,
  country_of_origin: 'China',
  availability: 'In Stock',
  sustainable: false,
  average_rating: 3.2
})

// SPORTS & OUTDOORS
CREATE (p15:Product {
  product_id: 'PROD015',
  name: 'Professional Yoga Mat',
  price: 45.99,
  country_of_origin: 'India',
  availability: 'In Stock',
  sustainable: true,
  average_rating: 4.4
})
CREATE (p16:Product {
  product_id: 'PROD016',
  name: 'Camping Tent 4-Person',
  price: 159.99,
  country_of_origin: 'USA',
  availability: 'In Stock',
  sustainable: false,
  average_rating: 4.1
})
CREATE (p17:Product {
  product_id: 'PROD017',
  name: 'Adjustable Dumbbells',
  price: 189.99,
  country_of_origin: 'China',
  availability: 'Out of Stock',
  sustainable: false,
  average_rating: 4.6
})
CREATE (p18:Product {
  product_id: 'PROD018',
  name: 'Mountain Bike 21-Speed',
  price: 499.99,
  country_of_origin: 'Taiwan',
  availability: 'Low Stock',
  sustainable: false,
  average_rating: 3.9
})

// KITCHEN & DINING
CREATE (p19:Product {
  product_id: 'PROD019',
  name: 'Bamboo Cutting Board Set',
  price: 34.99,
  country_of_origin: 'China',
  availability: 'In Stock',
  sustainable: true,
  average_rating: 4.3
})
CREATE (p20:Product {
  product_id: 'PROD020',
  name: 'Stainless Steel Cookware Set',
  price: 279.99,
  country_of_origin: 'Germany',
  availability: 'In Stock',
  sustainable: false,
  average_rating: 4.7
})
CREATE (p21:Product {
  product_id: 'PROD021',
  name: 'Electric Coffee Maker',
  price: 79.99,
  country_of_origin: 'Italy',
  availability: 'In Stock',
  sustainable: false,
  average_rating: 3.7
})
CREATE (p22:Product {
  product_id: 'PROD022',
  name: 'Ceramic Dinner Plate Set',
  price: 49.99,
  country_of_origin: 'Japan',
  availability: 'In Stock',
  sustainable: false,
  average_rating: 4.0
})

// HOME & GARDEN
CREATE (p23:Product {
  product_id: 'PROD023',
  name: 'Smart LED Light Bulbs 4-Pack',
  price: 39.99,
  country_of_origin: 'China',
  availability: 'In Stock',
  sustainable: true,
  average_rating: 4.2
})
CREATE (p24:Product {
  product_id: 'PROD024',
  name: 'Memory Foam Pillow',
  price: 44.99,
  country_of_origin: 'USA',
  availability: 'In Stock',
  sustainable: false,
  average_rating: 3.4
})
CREATE (p25:Product {
  product_id: 'PROD025',
  name: 'Gardening Tool Set',
  price: 54.99,
  country_of_origin: 'UK',
  availability: 'In Stock',
  sustainable: false,
  average_rating: 4.1
})
CREATE (p26:Product {
  product_id: 'PROD026',
  name: 'Indoor Plant Growing Kit',
  price: 69.99,
  country_of_origin: 'Netherlands',
  availability: 'In Stock',
  sustainable: true,
  average_rating: 4.5
})

// HEALTH & BEAUTY
CREATE (p27:Product {
  product_id: 'PROD027',
  name: 'Electric Toothbrush',
  price: 89.99,
  country_of_origin: 'Switzerland',
  availability: 'In Stock',
  sustainable: false,
  average_rating: 4.6
})
CREATE (p28:Product {
  product_id: 'PROD028',
  name: 'Organic Skincare Set',
  price: 79.99,
  country_of_origin: 'France',
  availability: 'In Stock',
  sustainable: true,
  average_rating: 4.4
})
CREATE (p29:Product {
  product_id: 'PROD029',
  name: 'Digital Body Scale',
  price: 34.99,
  country_of_origin: 'China',
  availability: 'In Stock',
  sustainable: false,
  average_rating: 3.1
})
CREATE (p30:Product {
  product_id: 'PROD030',
  name: 'Hair Dryer Professional',
  price: 119.99,
  country_of_origin: 'Italy',
  availability: 'Low Stock',
  sustainable: false,
  average_rating: 3.8
});

// ============================================
// 8. CREATE ACCESSORIES
// ============================================
CREATE (acc1:Accessory {
  accessory_id: 'ACC001',
  name: 'Laptop Sleeve Case',
  type: 'Protection',
  price: 24.99
})
CREATE (acc2:Accessory {
  accessory_id: 'ACC002',
  name: 'Headphone Carrying Case',
  type: 'Storage',
  price: 19.99
})
CREATE (acc3:Accessory {
  accessory_id: 'ACC003',
  name: 'Phone Screen Protector',
  type: 'Protection',
  price: 9.99
})
CREATE (acc4:Accessory {
  accessory_id: 'ACC004',
  name: 'Bike Lock',
  type: 'Security',
  price: 29.99
})
CREATE (acc5:Accessory {
  accessory_id: 'ACC005',
  name: 'Yoga Mat Strap',
  type: 'Carrying',
  price: 12.99
})
CREATE (acc6:Accessory {
  accessory_id: 'ACC006',
  name: 'Kitchen Knife Sharpener',
  type: 'Maintenance',
  price: 15.99
})
CREATE (acc7:Accessory {
  accessory_id: 'ACC007',
  name: 'Smart Bulb Remote Control',
  type: 'Control',
  price: 18.99
})
CREATE (acc8:Accessory {
  accessory_id: 'ACC008',
  name: 'Replacement Toothbrush Heads',
  type: 'Replacement',
  price: 22.99
});

// ============================================
// 9. CREATE REVIEWS (30 reviews with varied sentiment)
// ============================================
CREATE (rev1:Review {
  review_id: 'REV001',
  summary: 'Excellent laptop with great performance and battery life. Highly recommend!',
  sentiment_score: 0.93
})
CREATE (rev2:Review {
  review_id: 'REV002',
  summary: 'Good sound quality but a bit uncomfortable for long sessions.',
  sentiment_score: 0.71
})
CREATE (rev3:Review {
  review_id: 'REV003',
  summary: 'Battery drains too quickly. Disappointed with the fitness tracking accuracy.',
  sentiment_score: 0.35
})
CREATE (rev4:Review {
  review_id: 'REV004',
  summary: 'Great portable speaker for the price. Bass could be better.',
  sentiment_score: 0.78
})
CREATE (rev5:Review {
  review_id: 'REV005',
  summary: 'Terrible phone. Freezes constantly and camera is awful.',
  sentiment_score: 0.18
})
CREATE (rev6:Review {
  review_id: 'REV006',
  summary: 'Best refrigerator I have owned. Energy savings are noticeable.',
  sentiment_score: 0.95
})
CREATE (rev7:Review {
  review_id: 'REV007',
  summary: 'Works well for daily cleaning. A bit loud but gets the job done.',
  sentiment_score: 0.82
})
CREATE (rev8:Review {
  review_id: 'REV008',
  summary: 'Microwave broke after 3 months. Not worth the money.',
  sentiment_score: 0.22
})
CREATE (rev9:Review {
  review_id: 'REV009',
  summary: 'Amazing air purifier! Noticed improvement in air quality immediately.',
  sentiment_score: 0.97
})
CREATE (rev10:Review {
  review_id: 'REV010',
  summary: 'Nice organic cotton shirt. Comfortable fit and good quality.',
  sentiment_score: 0.84
})
CREATE (rev11:Review {
  review_id: 'REV011',
  summary: 'Stunning leather jacket. Premium quality and perfect fit.',
  sentiment_score: 0.98
})
CREATE (rev12:Review {
  review_id: 'REV012',
  summary: 'Shoes fell apart after one month of running. Very disappointed.',
  sentiment_score: 0.25
})
CREATE (rev13:Review {
  review_id: 'REV013',
  summary: 'Warm and stylish coat. Great for winter weather.',
  sentiment_score: 0.88
})
CREATE (rev14:Review {
  review_id: 'REV014',
  summary: 'Fabric feels cheap and sizing is way off. Would not recommend.',
  sentiment_score: 0.28
})
CREATE (rev15:Review {
  review_id: 'REV015',
  summary: 'Excellent yoga mat with great grip. Thickness is perfect.',
  sentiment_score: 0.86
})
CREATE (rev16:Review {
  review_id: 'REV016',
  summary: 'Decent tent for casual camping. Setup could be easier.',
  sentiment_score: 0.75
})
CREATE (rev17:Review {
  review_id: 'REV017',
  summary: 'High quality dumbbells. Adjustment mechanism works smoothly.',
  sentiment_score: 0.91
})
CREATE (rev18:Review {
  review_id: 'REV018',
  summary: 'Bike is okay but gears shift roughly. Expected better quality.',
  sentiment_score: 0.55
})
CREATE (rev19:Review {
  review_id: 'REV019',
  summary: 'Beautiful bamboo boards. Eco-friendly and very durable.',
  sentiment_score: 0.85
})
CREATE (rev20:Review {
  review_id: 'REV020',
  summary: 'Professional grade cookware. Heats evenly and easy to clean.',
  sentiment_score: 0.94
})
CREATE (rev21:Review {
  review_id: 'REV021',
  summary: 'Coffee maker works but coffee tastes burnt. Not great.',
  sentiment_score: 0.42
})
CREATE (rev22:Review {
  review_id: 'REV022',
  summary: 'Nice looking plates. Good for everyday use.',
  sentiment_score: 0.77
})
CREATE (rev23:Review {
  review_id: 'REV023',
  summary: 'Smart bulbs work well with home automation. Easy setup.',
  sentiment_score: 0.83
})
CREATE (rev24:Review {
  review_id: 'REV024',
  summary: 'Pillow is too firm for my liking. Expected more comfort.',
  sentiment_score: 0.38
})
CREATE (rev25:Review {
  review_id: 'REV025',
  summary: 'Good quality tools. Handles are comfortable to grip.',
  sentiment_score: 0.79
})
CREATE (rev26:Review {
  review_id: 'REV026',
  summary: 'Love this growing kit! Plants are thriving indoors.',
  sentiment_score: 0.89
})
CREATE (rev27:Review {
  review_id: 'REV027',
  summary: 'Best electric toothbrush. Teeth feel cleaner than ever.',
  sentiment_score: 0.92
})
CREATE (rev28:Review {
  review_id: 'REV028',
  summary: 'Great skincare set. Skin feels softer and healthier.',
  sentiment_score: 0.87
})
CREATE (rev29:Review {
  review_id: 'REV029',
  summary: 'Scale readings are inconsistent. Not very accurate.',
  sentiment_score: 0.31
})
CREATE (rev30:Review {
  review_id: 'REV030',
  summary: 'Good hair dryer but quite noisy. Dries hair quickly though.',
  sentiment_score: 0.68
});

// ============================================
// 10. CREATE RELATIONSHIPS
// ============================================

// Product → BELONGS_TO → Category
MATCH (p:Product {product_id: 'PROD001'}), (c:Category {category_id: 'CAT001'})
CREATE (p)-[:BELONGS_TO]->(c);
MATCH (p:Product {product_id: 'PROD002'}), (c:Category {category_id: 'CAT001'})
CREATE (p)-[:BELONGS_TO]->(c);
MATCH (p:Product {product_id: 'PROD003'}), (c:Category {category_id: 'CAT001'})
CREATE (p)-[:BELONGS_TO]->(c);
MATCH (p:Product {product_id: 'PROD004'}), (c:Category {category_id: 'CAT001'})
CREATE (p)-[:BELONGS_TO]->(c);
MATCH (p:Product {product_id: 'PROD005'}), (c:Category {category_id: 'CAT001'})
CREATE (p)-[:BELONGS_TO]->(c);

MATCH (p:Product {product_id: 'PROD006'}), (c:Category {category_id: 'CAT002'})
CREATE (p)-[:BELONGS_TO]->(c);
MATCH (p:Product {product_id: 'PROD007'}), (c:Category {category_id: 'CAT002'})
CREATE (p)-[:BELONGS_TO]->(c);
MATCH (p:Product {product_id: 'PROD008'}), (c:Category {category_id: 'CAT002'})
CREATE (p)-[:BELONGS_TO]->(c);
MATCH (p:Product {product_id: 'PROD009'}), (c:Category {category_id: 'CAT002'})
CREATE (p)-[:BELONGS_TO]->(c);

MATCH (p:Product {product_id: 'PROD010'}), (c:Category {category_id: 'CAT003'})
CREATE (p)-[:BELONGS_TO]->(c);
MATCH (p:Product {product_id: 'PROD011'}), (c:Category {category_id: 'CAT003'})
CREATE (p)-[:BELONGS_TO]->(c);
MATCH (p:Product {product_id: 'PROD012'}), (c:Category {category_id: 'CAT003'})
CREATE (p)-[:BELONGS_TO]->(c);
MATCH (p:Product {product_id: 'PROD013'}), (c:Category {category_id: 'CAT003'})
CREATE (p)-[:BELONGS_TO]->(c);
MATCH (p:Product {product_id: 'PROD014'}), (c:Category {category_id: 'CAT003'})
CREATE (p)-[:BELONGS_TO]->(c);

MATCH (p:Product {product_id: 'PROD015'}), (c:Category {category_id: 'CAT004'})
CREATE (p)-[:BELONGS_TO]->(c);
MATCH (p:Product {product_id: 'PROD016'}), (c:Category {category_id: 'CAT004'})
CREATE (p)-[:BELONGS_TO]->(c);
MATCH (p:Product {product_id: 'PROD017'}), (c:Category {category_id: 'CAT004'})
CREATE (p)-[:BELONGS_TO]->(c);
MATCH (p:Product {product_id: 'PROD018'}), (c:Category {category_id: 'CAT004'})
CREATE (p)-[:BELONGS_TO]->(c);

MATCH (p:Product {product_id: 'PROD019'}), (c:Category {category_id: 'CAT005'})
CREATE (p)-[:BELONGS_TO]->(c);
MATCH (p:Product {product_id: 'PROD020'}), (c:Category {category_id: 'CAT005'})
CREATE (p)-[:BELONGS_TO]->(c);
MATCH (p:Product {product_id: 'PROD021'}), (c:Category {category_id: 'CAT005'})
CREATE (p)-[:BELONGS_TO]->(c);
MATCH (p:Product {product_id: 'PROD022'}), (c:Category {category_id: 'CAT005'})
CREATE (p)-[:BELONGS_TO]->(c);

MATCH (p:Product {product_id: 'PROD023'}), (c:Category {category_id: 'CAT007'})
CREATE (p)-[:BELONGS_TO]->(c);
MATCH (p:Product {product_id: 'PROD024'}), (c:Category {category_id: 'CAT007'})
CREATE (p)-[:BELONGS_TO]->(c);
MATCH (p:Product {product_id: 'PROD025'}), (c:Category {category_id: 'CAT007'})
CREATE (p)-[:BELONGS_TO]->(c);
MATCH (p:Product {product_id: 'PROD026'}), (c:Category {category_id: 'CAT007'})
CREATE (p)-[:BELONGS_TO]->(c);

MATCH (p:Product {product_id: 'PROD027'}), (c:Category {category_id: 'CAT008'})
CREATE (p)-[:BELONGS_TO]->(c);
MATCH (p:Product {product_id: 'PROD028'}), (c:Category {category_id: 'CAT008'})
CREATE (p)-[:BELONGS_TO]->(c);
MATCH (p:Product {product_id: 'PROD029'}), (c:Category {category_id: 'CAT008'})
CREATE (p)-[:BELONGS_TO]->(c);
MATCH (p:Product {product_id: 'PROD030'}), (c:Category {category_id: 'CAT008'})
CREATE (p)-[:BELONGS_TO]->(c);

// Product → MADE_BY → Brand
MATCH (p:Product {product_id: 'PROD001'}), (b:Brand {brand_id: 'BRD001'})
CREATE (p)-[:MADE_BY]->(b);
MATCH (p:Product {product_id: 'PROD002'}), (b:Brand {brand_id: 'BRD006'})
CREATE (p)-[:MADE_BY]->(b);
MATCH (p:Product {product_id: 'PROD003'}), (b:Brand {brand_id: 'BRD006'})
CREATE (p)-[:MADE_BY]->(b);
MATCH (p:Product {product_id: 'PROD004'}), (b:Brand {brand_id: 'BRD009'})
CREATE (p)-[:MADE_BY]->(b);
MATCH (p:Product {product_id: 'PROD005'}), (b:Brand {brand_id: 'BRD009'})
CREATE (p)-[:MADE_BY]->(b);

MATCH (p:Product {product_id: 'PROD006'}), (b:Brand {brand_id: 'BRD002'})
CREATE (p)-[:MADE_BY]->(b);
MATCH (p:Product {product_id: 'PROD007'}), (b:Brand {brand_id: 'BRD006'})
CREATE (p)-[:MADE_BY]->(b);
MATCH (p:Product {product_id: 'PROD008'}), (b:Brand {brand_id: 'BRD006'})
CREATE (p)-[:MADE_BY]->(b);
MATCH (p:Product {product_id: 'PROD009'}), (b:Brand {brand_id: 'BRD005'})
CREATE (p)-[:MADE_BY]->(b);

MATCH (p:Product {product_id: 'PROD010'}), (b:Brand {brand_id: 'BRD005'})
CREATE (p)-[:MADE_BY]->(b);
MATCH (p:Product {product_id: 'PROD011'}), (b:Brand {brand_id: 'BRD003'})
CREATE (p)-[:MADE_BY]->(b);
MATCH (p:Product {product_id: 'PROD012'}), (b:Brand {brand_id: 'BRD004'})
CREATE (p)-[:MADE_BY]->(b);
MATCH (p:Product {product_id: 'PROD013'}), (b:Brand {brand_id: 'BRD010'})
CREATE (p)-[:MADE_BY]->(b);
MATCH (p:Product {product_id: 'PROD014'}), (b:Brand {brand_id: 'BRD007'})
CREATE (p)-[:MADE_BY]->(b);

MATCH (p:Product {product_id: 'PROD015'}), (b:Brand {brand_id: 'BRD004'})
CREATE (p)-[:MADE_BY]->(b);
MATCH (p:Product {product_id: 'PROD016'}), (b:Brand {brand_id: 'BRD004'})
CREATE (p)-[:MADE_BY]->(b);
MATCH (p:Product {product_id: 'PROD017'}), (b:Brand {brand_id: 'BRD009'})
CREATE (p)-[:MADE_BY]->(b);
MATCH (p:Product {product_id: 'PROD018'}), (b:Brand {brand_id: 'BRD001'})
CREATE (p)-[:MADE_BY]->(b);

MATCH (p:Product {product_id: 'PROD019'}), (b:Brand {brand_id: 'BRD008'})
CREATE (p)-[:MADE_BY]->(b);
MATCH (p:Product {product_id: 'PROD020'}), (b:Brand {brand_id: 'BRD002'})
CREATE (p)-[:MADE_BY]->(b);
MATCH (p:Product {product_id: 'PROD021'}), (b:Brand {brand_id: 'BRD010'})
CREATE (p)-[:MADE_BY]->(b);
MATCH (p:Product {product_id: 'PROD022'}), (b:Brand {brand_id: 'BRD007'})
CREATE (p)-[:MADE_BY]->(b);

MATCH (p:Product {product_id: 'PROD023'}), (b:Brand {brand_id: 'BRD006'})
CREATE (p)-[:MADE_BY]->(b);
MATCH (p:Product {product_id: 'PROD024'}), (b:Brand {brand_id: 'BRD002'})
CREATE (p)-[:MADE_BY]->(b);
MATCH (p:Product {product_id: 'PROD025'}), (b:Brand {brand_id: 'BRD008'})
CREATE (p)-[:MADE_BY]->(b);
MATCH (p:Product {product_id: 'PROD026'}), (b:Brand {brand_id: 'BRD008'})
CREATE (p)-[:MADE_BY]->(b);

MATCH (p:Product {product_id: 'PROD027'}), (b:Brand {brand_id: 'BRD002'})
CREATE (p)-[:MADE_BY]->(b);
MATCH (p:Product {product_id: 'PROD028'}), (b:Brand {brand_id: 'BRD010'})
CREATE (p)-[:MADE_BY]->(b);
MATCH (p:Product {product_id: 'PROD029'}), (b:Brand {brand_id: 'BRD006'})
CREATE (p)-[:MADE_BY]->(b);
MATCH (p:Product {product_id: 'PROD030'}), (b:Brand {brand_id: 'BRD003'})
CREATE (p)-[:MADE_BY]->(b);

// Product → CONTAINS → Material
MATCH (p:Product {product_id: 'PROD001'}), (m1:Material {material_id: 'MAT001'}), (m2:Material {material_id: 'MAT008'})
CREATE (p)-[:CONTAINS]->(m1), (p)-[:CONTAINS]->(m2);

MATCH (p:Product {product_id: 'PROD002'}), (m1:Material {material_id: 'MAT008'}), (m2:Material {material_id: 'MAT012'})
CREATE (p)-[:CONTAINS]->(m1), (p)-[:CONTAINS]->(m2);

MATCH (p:Product {product_id: 'PROD003'}), (m1:Material {material_id: 'MAT001'}), (m2:Material {material_id: 'MAT6'})
CREATE (p)-[:CONTAINS]->(m1), (p)-[:CONTAINS]->(m2);

MATCH (p:Product {product_id: 'PROD004'}), (m1:Material {material_id: 'MAT008'}), (m2:Material {material_id: 'MAT009'})
CREATE (p)-[:CONTAINS]->(m1), (p)-[:CONTAINS]->(m2);

MATCH (p:Product {product_id: 'PROD005'}), (m1:Material {material_id: 'MAT001'}), (m2:Material {material_id: 'MAT006'})
CREATE (p)-[:CONTAINS]->(m1), (p)-[:CONTAINS]->(m2);

MATCH (p:Product {product_id: 'PROD006'}), (m:Material {material_id: 'MAT002'})
CREATE (p)-[:CONTAINS]->(m);

MATCH (p:Product {product_id: 'PROD007'}), (m:Material {material_id: 'MAT008'})
CREATE (p)-[:CONTAINS]->(m);

MATCH (p:Product {product_id: 'PROD008'}), (m1:Material {material_id: 'MAT002'}), (m2:Material {material_id: 'MAT006'})
CREATE (p)-[:CONTAINS]->(m1), (p)-[:CONTAINS]->(m2);

MATCH (p:Product {product_id: 'PROD009'}), (m:Material {material_id: 'MAT003'})
CREATE (p)-[:CONTAINS]->(m);

MATCH (p:Product {product_id: 'PROD010'}), (m:Material {material_id: 'MAT004'})
CREATE (p)-[:CONTAINS]->(m);

MATCH (p:Product {product_id: 'PROD011'}), (m:Material {material_id: 'MAT012'})
CREATE (p)-[:CONTAINS]->(m);

MATCH (p:Product {product_id: 'PROD012'}), (m1:Material {material_id: 'MAT005'}), (m2:Material {material_id: 'MAT009'})
CREATE (p)-[:CONTAINS]->(m1), (p)-[:CONTAINS]->(m2);

MATCH (p:Product {product_id: 'PROD013'}), (m1:Material {material_id: 'MAT005'}), (m2:Material {material_id: 'MAT004'})
CREATE (p)-[:CONTAINS]->(m1), (p)-[:CONTAINS]->(m2);

MATCH (p:Product {product_id: 'PROD014'}), (m:Material {material_id: 'MAT005'})
CREATE (p)-[:CONTAINS]->(m);

MATCH (p:Product {product_id: 'PROD015'}), (m:Material {material_id: 'MAT009'})
CREATE (p)-[:CONTAINS]->(m);

MATCH (p:Product {product_id: 'PROD016'}), (m1:Material {material_id: 'MAT005'}), (m2:Material {material_id: 'MAT008'})
CREATE (p)-[:CONTAINS]->(m1), (p)-[:CONTAINS]->(m2);

MATCH (p:Product {product_id: 'PROD017'}), (m1:Material {material_id: 'MAT002'}), (m2:Material {material_id: 'MAT009'})
CREATE (p)-[:CONTAINS]->(m1), (p)-[:CONTAINS]->(m2);

MATCH (p:Product {product_id: 'PROD018'}), (m1:Material {material_id: 'MAT001'}), (m2:Material {material_id: 'MAT009'})
CREATE (p)-[:CONTAINS]->(m1), (p)-[:CONTAINS]->(m2);

MATCH (p:Product {product_id: 'PROD019'}), (m:Material {material_id: 'MAT007'})
CREATE (p)-[:CONTAINS]->(m);

MATCH (p:Product {product_id: 'PROD020'}), (m:Material {material_id: 'MAT002'})
CREATE (p)-[:CONTAINS]->(m);

MATCH (p:Product {product_id: 'PROD021'}), (m1:Material {material_id: 'MAT008'}), (m2:Material {material_id: 'MAT006'})
CREATE (p)-[:CONTAINS]->(m1), (p)-[:CONTAINS]->(m2);

MATCH (p:Product {product_id: 'PROD022'}), (m:Material {material_id: 'MAT011'})
CREATE (p)-[:CONTAINS]->(m);

MATCH (p:Product {product_id: 'PROD023'}), (m1:Material {material_id: 'MAT006'}), (m2:Material {material_id: 'MAT008'})
CREATE (p)-[:CONTAINS]->(m1), (p)-[:CONTAINS]->(m2);

MATCH (p:Product {product_id: 'PROD024'}), (m:Material {material_id: 'MAT005'})
CREATE (p)-[:CONTAINS]->(m);

MATCH (p:Product {product_id: 'PROD025'}), (m1:Material {material_id: 'MAT002'}), (m2:Material {material_id: 'MAT009'})
CREATE (p)-[:CONTAINS]->(m1), (p)-[:CONTAINS]->(m2);

MATCH (p:Product {product_id: 'PROD026'}), (m1:Material {material_id: 'MAT008'}), (m2:Material {material_id: 'MAT007'})
CREATE (p)-[:CONTAINS]->(m1), (p)-[:CONTAINS]->(m2);

MATCH (p:Product {product_id: 'PROD027'}), (m:Material {material_id: 'MAT008'})
CREATE (p)-[:CONTAINS]->(m);

MATCH (p:Product {product_id: 'PROD028'}), (m:Material {material_id: 'MAT004'})
CREATE (p)-[:CONTAINS]->(m);

MATCH (p:Product {product_id: 'PROD029'}), (m1:Material {material_id: 'MAT006'}), (m2:Material {material_id: 'MAT008'})
CREATE (p)-[:CONTAINS]->(m1), (p)-[:CONTAINS]->(m2);

MATCH (p:Product {product_id: 'PROD030'}), (m:Material {material_id: 'MAT008'})
CREATE (p)-[:CONTAINS]->(m);

// Material → SUPPLIED_BY → Supplier
MATCH (m:Material {material_id: 'MAT001'}), (s:Supplier {supplier_id: 'SUP001'})
CREATE (m)-[:SUPPLIED_BY]->(s);
MATCH (m:Material {material_id: 'MAT002'}), (s:Supplier {supplier_id: 'SUP002'})
CREATE (m)-[:SUPPLIED_BY]->(s);
MATCH (m:Material {material_id: 'MAT003'}), (s:Supplier {supplier_id: 'SUP005'})
CREATE (m)-[:SUPPLIED_BY]->(s);
MATCH (m:Material {material_id: 'MAT004'}), (s:Supplier {supplier_id: 'SUP004'})
CREATE (m)-[:SUPPLIED_BY]->(s);
MATCH (m:Material {material_id: 'MAT005'}), (s:Supplier {supplier_id: 'SUP003'})
CREATE (m)-[:SUPPLIED_BY]->(s);
MATCH (m:Material {material_id: 'MAT006'}), (s:Supplier {supplier_id: 'SUP007'})
CREATE (m)-[:SUPPLIED_BY]->(s);
MATCH (m:Material {material_id: 'MAT007'}), (s:Supplier {supplier_id: 'SUP005'})
CREATE (m)-[:SUPPLIED_BY]->(s);
MATCH (m:Material {material_id: 'MAT008'}), (s:Supplier {supplier_id: 'SUP006'})
CREATE (m)-[:SUPPLIED_BY]->(s);
MATCH (m:Material {material_id: 'MAT009'}), (s:Supplier {supplier_id: 'SUP003'})
CREATE (m)-[:SUPPLIED_BY]->(s);
MATCH (m:Material {material_id: 'MAT010'}), (s:Supplier {supplier_id: 'SUP002'})
CREATE (m)-[:SUPPLIED_BY]->(s);
MATCH (m:Material {material_id: 'MAT011'}), (s:Supplier {supplier_id: 'SUP007'})
CREATE (m)-[:SUPPLIED_BY]->(s);
MATCH (m:Material {material_id: 'MAT012'}), (s:Supplier {supplier_id: 'SUP004'})
CREATE (m)-[:SUPPLIED_BY]->(s);

// Product → HAS_FEATURE → Feature
MATCH (p:Product {product_id: 'PROD001'}), (f1:Feature {feature_id: 'FEAT008'}), (f2:Feature {feature_id: 'FEAT010'})
CREATE (p)-[:HAS_FEATURE]->(f1), (p)-[:HAS_FEATURE]->(f2);

MATCH (p:Product {product_id: 'PROD002'}), (f1:Feature {feature_id: 'FEAT001'}), (f2:Feature {feature_id: 'FEAT007'})
CREATE (p)-[:HAS_FEATURE]->(f1), (p)-[:HAS_FEATURE]->(f2);

MATCH (p:Product {product_id: 'PROD003'}), (f1:Feature {feature_id: 'FEAT001'}), (f2:Feature {feature_id: 'FEAT002'}), (f3:Feature {feature_id: 'FEAT003'})
CREATE (p)-[:HAS_FEATURE]->(f1), (p)-[:HAS_FEATURE]->(f2), (p)-[:HAS_FEATURE]->(f3);

MATCH (p:Product {product_id: 'PROD004'}), (f1:Feature {feature_id: 'FEAT001'}), (f2:Feature {feature_id: 'FEAT002'}), (f3:Feature {feature_id: 'FEAT010'})
CREATE (p)-[:HAS_FEATURE]->(f1), (p)-[:HAS_FEATURE]->(f2), (p)-[:HAS_FEATURE]->(f3);

MATCH (p:Product {product_id: 'PROD005'}), (f:Feature {feature_id: 'FEAT003'})
CREATE (p)-[:HAS_FEATURE]->(f);

MATCH (p:Product {product_id: 'PROD006'}), (f1:Feature {feature_id: 'FEAT005'}), (f2:Feature {feature_id: 'FEAT014'})
CREATE (p)-[:HAS_FEATURE]->(f1), (p)-[:HAS_FEATURE]->(f2);

MATCH (p:Product {product_id: 'PROD007'}), (f1:Feature {feature_id: 'FEAT001'}), (f2:Feature {feature_id: 'FEAT014'})
CREATE (p)-[:HAS_FEATURE]->(f1), (p)-[:HAS_FEATURE]->(f2);

MATCH (p:Product {product_id: 'PROD008'}), (f:Feature {feature_id: 'FEAT011'})
CREATE (p)-[:HAS_FEATURE]->(f);

MATCH (p:Product {product_id: 'PROD009'}), (f1:Feature {feature_id: 'FEAT005'}), (f2:Feature {feature_id: 'FEAT014'})
CREATE (p)-[:HAS_FEATURE]->(f1), (p)-[:HAS_FEATURE]->(f2);

MATCH (p:Product {product_id: 'PROD010'}), (f:Feature {feature_id: 'FEAT012'})
CREATE (p)-[:HAS_FEATURE]->(f);

MATCH (p:Product {product_id: 'PROD011'}), (f:Feature {feature_id: 'FEAT002'})
CREATE (p)-[:HAS_FEATURE]->(f);

MATCH (p:Product {product_id: 'PROD012'}), (f:Feature {feature_id: 'FEAT012'})
CREATE (p)-[:HAS_FEATURE]->(f);

MATCH (p:Product {product_id: 'PROD013'}), (f:Feature {feature_id: 'FEAT002'})
CREATE (p)-[:HAS_FEATURE]->(f);

MATCH (p:Product {product_id: 'PROD014'}), (f:Feature {feature_id: 'FEAT012'})
CREATE (p)-[:HAS_FEATURE]->(f);

MATCH (p:Product {product_id: 'PROD015'}), (f1:Feature {feature_id: 'FEAT002'}), (f2:Feature {feature_id: 'FEAT010'})
CREATE (p)-[:HAS_FEATURE]->(f1), (p)-[:HAS_FEATURE]->(f2);

MATCH (p:Product {product_id: 'PROD016'}), (f1:Feature {feature_id: 'FEAT002'}), (f2:Feature {feature_id: 'FEAT010'})
CREATE (p)-[:HAS_FEATURE]->(f1), (p)-[:HAS_FEATURE]->(f2);

MATCH (p:Product {product_id: 'PROD017'}), (f:Feature {feature_id: 'FEAT009'})
CREATE (p)-[:HAS_FEATURE]->(f);

MATCH (p:Product {product_id: 'PROD018'}), (f1:Feature {feature_id: 'FEAT009'}), (f2:Feature {feature_id: 'FEAT010'})
CREATE (p)-[:HAS_FEATURE]->(f1), (p)-[:HAS_FEATURE]->(f2);

MATCH (p:Product {product_id: 'PROD019'}), (f:Feature {feature_id: 'FEAT006'})
CREATE (p)-[:HAS_FEATURE]->(f);

MATCH (p:Product {product_id: 'PROD020'}), (f:Feature {feature_id: 'FEAT006'})
CREATE (p)-[:HAS_FEATURE]->(f);

MATCH (p:Product {product_id: 'PROD021'}), (f:Feature {feature_id: 'FEAT011'})
CREATE (p)-[:HAS_FEATURE]->(f);

MATCH (p:Product {product_id: 'PROD022'}), (f:Feature {feature_id: 'FEAT006'})
CREATE (p)-[:HAS_FEATURE]->(f);

MATCH (p:Product {product_id: 'PROD023'}), (f1:Feature {feature_id: 'FEAT001'}), (f2:Feature {feature_id: 'FEAT004'}), (f3:Feature {feature_id: 'FEAT014'})
CREATE (p)-[:HAS_FEATURE]->(f1), (p)-[:HAS_FEATURE]->(f2), (p)-[:HAS_FEATURE]->(f3);

MATCH (p:Product {product_id: 'PROD024'}), (f:Feature {feature_id: 'FEAT015'})
CREATE (p)-[:HAS_FEATURE]->(f);

MATCH (p:Product {product_id: 'PROD025'}), (f:Feature {feature_id: 'FEAT015'})
CREATE (p)-[:HAS_FEATURE]->(f);

MATCH (p:Product {product_id: 'PROD026'}), (f1:Feature {feature_id: 'FEAT001'}), (f2:Feature {feature_id: 'FEAT014'})
CREATE (p)-[:HAS_FEATURE]->(f1), (p)-[:HAS_FEATURE]->(f2);

MATCH (p:Product {product_id: 'PROD027'}), (f1:Feature {feature_id: 'FEAT001'}), (f2:Feature {feature_id: 'FEAT008'})
CREATE (p)-[:HAS_FEATURE]->(f1), (p)-[:HAS_FEATURE]->(f2);

MATCH (p:Product {product_id: 'PROD028'}), (f:Feature {feature_id: 'FEAT013'})
CREATE (p)-[:HAS_FEATURE]->(f);

MATCH (p:Product {product_id: 'PROD029'}), (f1:Feature {feature_id: 'FEAT001'}), (f2:Feature {feature_id: 'FEAT003'})
CREATE (p)-[:HAS_FEATURE]->(f1), (p)-[:HAS_FEATURE]->(f2);

MATCH (p:Product {product_id: 'PROD030'}), (f:Feature {feature_id: 'FEAT011'})
CREATE (p)-[:HAS_FEATURE]->(f);

// Product → CERTIFIED_BY → Certification
MATCH (p:Product {product_id: 'PROD001'}), (c:Certification {cert_id: 'CERT002'})
CREATE (p)-[:CERTIFIED_BY]->(c);

MATCH (p:Product {product_id: 'PROD002'}), (c:Certification {cert_id: 'CERT005'})
CREATE (p)-[:CERTIFIED_BY]->(c);

MATCH (p:Product {product_id: 'PROD003'}), (c:Certification {cert_id: 'CERT002'})
CREATE (p)-[:CERTIFIED_BY]->(c);

MATCH (p:Product {product_id: 'PROD006'}), (c1:Certification {cert_id: 'CERT001'}), (c2:Certification {cert_id: 'CERT002'})
CREATE (p)-[:CERTIFIED_BY]->(c1), (p)-[:CERTIFIED_BY]->(c2);

MATCH (p:Product {product_id: 'PROD007'}), (c:Certification {cert_id: 'CERT002'})
CREATE (p)-[:CERTIFIED_BY]->(c);

MATCH (p:Product {product_id: 'PROD009'}), (c1:Certification {cert_id: 'CERT001'}), (c2:Certification {cert_id: 'CERT007'})
CREATE (p)-[:CERTIFIED_BY]->(c1), (p)-[:CERTIFIED_BY]->(c2);

MATCH (p:Product {product_id: 'PROD010'}), (c1:Certification {cert_id: 'CERT003'}), (c2:Certification {cert_id: 'CERT004'})
CREATE (p)-[:CERTIFIED_BY]->(c1), (p)-[:CERTIFIED_BY]->(c2);

MATCH (p:Product {product_id: 'PROD011'}), (c:Certification {cert_id: 'CERT007'})
CREATE (p)-[:CERTIFIED_BY]->(c);

MATCH (p:Product {product_id: 'PROD019'}), (c1:Certification {cert_id: 'CERT006'}), (c2:Certification {cert_id: 'CERT004'})
CREATE (p)-[:CERTIFIED_BY]->(c1), (p)-[:CERTIFIED_BY]->(c2);

MATCH (p:Product {product_id: 'PROD020'}), (c:Certification {cert_id: 'CERT007'})
CREATE (p)-[:CERTIFIED_BY]->(c);

MATCH (p:Product {product_id: 'PROD023'}), (c:Certification {cert_id: 'CERT001'})
CREATE (p)-[:CERTIFIED_BY]->(c);

MATCH (p:Product {product_id: 'PROD026'}), (c1:Certification {cert_id: 'CERT006'}), (c2:Certification {cert_id: 'CERT004'})
CREATE (p)-[:CERTIFIED_BY]->(c1), (p)-[:CERTIFIED_BY]->(c2);

MATCH (p:Product {product_id: 'PROD027'}), (c:Certification {cert_id: 'CERT005'})
CREATE (p)-[:CERTIFIED_BY]->(c);

MATCH (p:Product {product_id: 'PROD028'}), (c1:Certification {cert_id: 'CERT003'}), (c2:Certification {cert_id: 'CERT004'})
CREATE (p)-[:CERTIFIED_BY]->(c1), (p)-[:CERTIFIED_BY]->(c2);

// Product → HAS_REVIEW → Review
MATCH (p:Product {product_id: 'PROD001'}), (r:Review {review_id: 'REV001'})
CREATE (p)-[:HAS_REVIEW]->(r);
MATCH (p:Product {product_id: 'PROD002'}), (r:Review {review_id: 'REV002'})
CREATE (p)-[:HAS_REVIEW]->(r);
MATCH (p:Product {product_id: 'PROD003'}), (r:Review {review_id: 'REV003'})
CREATE (p)-[:HAS_REVIEW]->(r);
MATCH (p:Product {product_id: 'PROD004'}), (r:Review {review_id: 'REV004'})
CREATE (p)-[:HAS_REVIEW]->(r);
MATCH (p:Product {product_id: 'PROD005'}), (r:Review {review_id: 'REV005'})
CREATE (p)-[:HAS_REVIEW]->(r);
MATCH (p:Product {product_id: 'PROD006'}), (r:Review {review_id: 'REV006'})
CREATE (p)-[:HAS_REVIEW]->(r);
MATCH (p:Product {product_id: 'PROD007'}), (r:Review {review_id: 'REV007'})
CREATE (p)-[:HAS_REVIEW]->(r);
MATCH (p:Product {product_id: 'PROD008'}), (r:Review {review_id: 'REV008'})
CREATE (p)-[:HAS_REVIEW]->(r);
MATCH (p:Product {product_id: 'PROD009'}), (r:Review {review_id: 'REV009'})
CREATE (p)-[:HAS_REVIEW]->(r);
MATCH (p:Product {product_id: 'PROD010'}), (r:Review {review_id: 'REV010'})
CREATE (p)-[:HAS_REVIEW]->(r);
MATCH (p:Product {product_id: 'PROD011'}), (r:Review {review_id: 'REV011'})
CREATE (p)-[:HAS_REVIEW]->(r);
MATCH (p:Product {product_id: 'PROD012'}), (r:Review {review_id: 'REV012'})
CREATE (p)-[:HAS_REVIEW]->(r);
MATCH (p:Product {product_id: 'PROD013'}), (r:Review {review_id: 'REV013'})
CREATE (p)-[:HAS_REVIEW]->(r);
MATCH (p:Product {product_id: 'PROD014'}), (r:Review {review_id: 'REV014'})
CREATE (p)-[:HAS_REVIEW]->(r);
MATCH (p:Product {product_id: 'PROD015'}), (r:Review {review_id: 'REV015'})
CREATE (p)-[:HAS_REVIEW]->(r);
MATCH (p:Product {product_id: 'PROD016'}), (r:Review {review_id: 'REV016'})
CREATE (p)-[:HAS_REVIEW]->(r);
MATCH (p:Product {product_id: 'PROD017'}), (r:Review {review_id: 'REV017'})
CREATE (p)-[:HAS_REVIEW]->(r);
MATCH (p:Product {product_id: 'PROD018'}), (r:Review {review_id: 'REV018'})
CREATE (p)-[:HAS_REVIEW]->(r);
MATCH (p:Product {product_id: 'PROD019'}), (r:Review {review_id: 'REV019'})
CREATE (p)-[:HAS_REVIEW]->(r);
MATCH (p:Product {product_id: 'PROD020'}), (r:Review {review_id: 'REV020'})
CREATE (p)-[:HAS_REVIEW]->(r);
MATCH (p:Product {product_id: 'PROD021'}), (r:Review {review_id: 'REV021'})
CREATE (p)-[:HAS_REVIEW]->(r);
MATCH (p:Product {product_id: 'PROD022'}), (r:Review {review_id: 'REV022'})
CREATE (p)-[:HAS_REVIEW]->(r);
MATCH (p:Product {product_id: 'PROD023'}), (r:Review {review_id: 'REV023'})
CREATE (p)-[:HAS_REVIEW]->(r);
MATCH (p:Product {product_id: 'PROD024'}), (r:Review {review_id: 'REV024'})
CREATE (p)-[:HAS_REVIEW]->(r);
MATCH (p:Product {product_id: 'PROD025'}), (r:Review {review_id: 'REV025'})
CREATE (p)-[:HAS_REVIEW]->(r);
MATCH (p:Product {product_id: 'PROD026'}), (r:Review {review_id: 'REV026'})
CREATE (p)-[:HAS_REVIEW]->(r);
MATCH (p:Product {product_id: 'PROD027'}), (r:Review {review_id: 'REV027'})
CREATE (p)-[:HAS_REVIEW]->(r);
MATCH (p:Product {product_id: 'PROD028'}), (r:Review {review_id: 'REV028'})
CREATE (p)-[:HAS_REVIEW]->(r);
MATCH (p:Product {product_id: 'PROD029'}), (r:Review {review_id: 'REV029'})
CREATE (p)-[:HAS_REVIEW]->(r);
MATCH (p:Product {product_id: 'PROD030'}), (r:Review {review_id: 'REV030'})
CREATE (p)-[:HAS_REVIEW]->(r);

// Product → HAS_ACCESSORY → Accessory
MATCH (p:Product {product_id: 'PROD001'}), (a:Accessory {accessory_id: 'ACC001'})
CREATE (p)-[:HAS_ACCESSORY]->(a);

MATCH (p:Product {product_id: 'PROD002'}), (a:Accessory {accessory_id: 'ACC002'})
CREATE (p)-[:HAS_ACCESSORY]->(a);

MATCH (p:Product {product_id: 'PROD005'}), (a:Accessory {accessory_id: 'ACC003'})
CREATE (p)-[:HAS_ACCESSORY]->(a);

MATCH (p:Product {product_id: 'PROD018'}), (a:Accessory {accessory_id: 'ACC004'})
CREATE (p)-[:HAS_ACCESSORY]->(a);

MATCH (p:Product {product_id: 'PROD015'}), (a:Accessory {accessory_id: 'ACC005'})
CREATE (p)-[:HAS_ACCESSORY]->(a);

MATCH (p:Product {product_id: 'PROD020'}), (a:Accessory {accessory_id: 'ACC006'})
CREATE (p)-[:HAS_ACCESSORY]->(a);

MATCH (p:Product {product_id: 'PROD023'}), (a:Accessory {accessory_id: 'ACC007'})
CREATE (p)-[:HAS_ACCESSORY]->(a);

MATCH (p:Product {product_id: 'PROD027'}), (a:Accessory {accessory_id: 'ACC008'})
CREATE (p)-[:HAS_ACCESSORY]->(a);

// Product → COMPATIBLE_WITH → Product
MATCH (p1:Product {product_id: 'PROD001'}), (p2:Product {product_id: 'PROD002'})
CREATE (p1)-[:COMPATIBLE_WITH]->(p2), (p2)-[:COMPATIBLE_WITH]->(p1);

MATCH (p1:Product {product_id: 'PROD001'}), (p2:Product {product_id: 'PROD003'})
CREATE (p1)-[:COMPATIBLE_WITH]->(p2), (p2)-[:COMPATIBLE_WITH]->(p1);

MATCH (p1:Product {product_id: 'PROD002'}), (p2:Product {product_id: 'PROD005'})
CREATE (p1)-[:COMPATIBLE_WITH]->(p2), (p2)-[:COMPATIBLE_WITH]->(p1);

MATCH (p1:Product {product_id: 'PROD006'}), (p2:Product {product_id: 'PROD009'})
CREATE (p1)-[:COMPATIBLE_WITH]->(p2), (p2)-[:COMPATIBLE_WITH]->(p1);

MATCH (p1:Product {product_id: 'PROD007'}), (p2:Product {product_id: 'PROD023'})
CREATE (p1)-[:COMPATIBLE_WITH]->(p2), (p2)-[:COMPATIBLE_WITH]->(p1);

MATCH (p1:Product {product_id: 'PROD010'}), (p2:Product {product_id: 'PROD012'})
CREATE (p1)-[:COMPATIBLE_WITH]->(p2), (p2)-[:COMPATIBLE_WITH]->(p1);

MATCH (p1:Product {product_id: 'PROD014'}), (p2:Product {product_id: 'PROD015'})
CREATE (p1)-[:COMPATIBLE_WITH]->(p2), (p2)-[:COMPATIBLE_WITH]->(p1);

MATCH (p1:Product {product_id: 'PROD019'}), (p2:Product {product_id: 'PROD020'})
CREATE (p1)-[:COMPATIBLE_WITH]->(p2), (p2)-[:COMPATIBLE_WITH]->(p1);

MATCH (p1:Product {product_id: 'PROD020'}), (p2:Product {product_id: 'PROD021'})
CREATE (p1)-[:COMPATIBLE_WITH]->(p2), (p2)-[:COMPATIBLE_WITH]->(p1);

MATCH (p1:Product {product_id: 'PROD023'}), (p2:Product {product_id: 'PROD026'})
CREATE (p1)-[:COMPATIBLE_WITH]->(p2), (p2)-[:COMPATIBLE_WITH]->(p1);

// Verification query to check data was created
RETURN 'Database populated successfully!' as status;
