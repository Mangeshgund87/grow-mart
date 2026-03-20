"""
Flowering Plants Database
Complete collection of flowering plants for Grow Mart
"""

flowering_plants = [
    {
        "id": 1,
        "name": "Rose",
        "botanical_name": "Rosa spp.",
        "description": "Classic flowering plant known for its beauty and fragrance. Available in multiple colors including red, white, pink, and yellow. Perfect for gardens and romantic settings.",
        "price": 150,
        "original_price": 200,
        "image": "rose.jpg",
        "category": "Flowering Plants",
        "plant_type": "Shrub",
        "mature_height": "1-6 feet",
        "flowering_season": "Spring to Fall",
        "light_requirement": "bright",
        "water_requirement": "medium",
        "soil_preference": "well-draining",
        "care_level": "medium",
        "key_features": [
            "Beautiful fragrant flowers",
            "Available in multiple colors",
            "Long blooming season",
            "Attracts butterflies",
            "Cut flower potential"
        ],
        "care_tips": [
            "Water at the base to avoid wet foliage",
            "Prune regularly for better blooming", 
            "Feed with rose fertilizer monthly",
            "Mulch around base to retain moisture",
            "Remove dead heads to encourage new blooms"
        ],
        "stock": 25,
        "is_featured": True
    },
    {
        "id": 2,
        "name": "Marigold",
        "botanical_name": "Tagetes spp.",
        "description": "Bright and cheerful annual flowers that bloom profusely. Excellent for borders, containers, and companion planting. Natural pest deterrent properties.",
        "price": 45,
        "original_price": 60,
        "image": "marigold.jpg",
        "category": "Flowering Plants",
        "plant_type": "Annual",
        "mature_height": "6-36 inches",
        "flowering_season": "Summer to Fall",
        "light_requirement": "bright",
        "water_requirement": "medium",
        "soil_preference": "well-draining",
        "care_level": "easy",
        "key_features": [
            "Bright orange and yellow flowers",
            "Natural pest repellent",
            "Easy to grow from seeds",
            "Long blooming period",
            "Great for beginners"
        ],
        "care_tips": [
            "Deadhead regularly for continuous blooms",
            "Water at soil level to prevent mildew",
            "Can tolerate some drought",
            "Pinch growing tips for bushier plants",
            "Self-seeds readily"
        ],
        "stock": 40,
        "is_featured": True
    },
    {
        "id": 3,
        "name": "Sunflower",
        "botanical_name": "Helianthus annuus",
        "description": "Tall, dramatic annual with large yellow flower heads that follow the sun. Seeds are edible and attract birds. Perfect for creating natural privacy screens.",
        "price": 75,
        "original_price": 100,
        "image": "sunflower.jpg",
        "category": "Flowering Plants",
        "plant_type": "Annual",
        "mature_height": "3-12 feet",
        "flowering_season": "Summer to Early Fall",
        "light_requirement": "direct",
        "water_requirement": "medium",
        "soil_preference": "well-draining",
        "care_level": "easy",
        "key_features": [
            "Iconic large yellow flowers",
            "Edible seeds",
            "Attracts birds and bees",
            "Fast growing",
            "Heat tolerant"
        ],
        "care_tips": [
            "Plant in full sun location",
            "Provide support for tall varieties",
            "Deep watering less frequently",
            "Harvest seeds when heads droop",
            "Save seeds for next season"
        ],
        "stock": 30,
        "is_featured": True
    },
    {
        "id": 4,
        "name": "Hibiscus",
        "botanical_name": "Hibiscus rosa-sinensis",
        "description": "Tropical flowering shrub with large, showy flowers in vibrant colors. Blooms continuously in warm weather. Can be grown in containers or gardens.",
        "price": 185,
        "original_price": 230,
        "image": "hibiscus.jpg",
        "category": "Flowering Plants",
        "plant_type": "Shrub",
        "mature_height": "4-10 feet",
        "flowering_season": "Spring to Fall",
        "light_requirement": "bright",
        "water_requirement": "high",
        "soil_preference": "rich, moist",
        "care_level": "medium",
        "key_features": [
            "Large, showy flowers",
            "Multiple color varieties",
            "Attracts hummingbirds",
            "Evergreen in warm climates",
            "Medicinal properties"
        ],
        "care_tips": [
            "Keep soil consistently moist",
            "Feed with balanced fertilizer monthly",
            "Prune in late winter",
            "Protect from cold winds",
            "Bring indoors in cold climates"
        ],
        "stock": 20,
        "is_featured": True
    },
    {
        "id": 5,
        "name": "Jasmine",
        "botanical_name": "Jasminum spp.",
        "description": "Highly fragrant climbing vine with small white or yellow flowers. Perfect for trellises, arbors, or as ground cover. Evening fragrance is particularly intense.",
        "price": 125,
        "original_price": 160,
        "image": "jasmine.jpg",
        "category": "Flowering Plants",
        "plant_type": "Climbing Vine",
        "mature_height": "6-15 feet",
        "flowering_season": "Spring to Summer",
        "light_requirement": "bright",
        "water_requirement": "medium",
        "soil_preference": "well-draining",
        "care_level": "medium",
        "key_features": [
            "Intensely fragrant flowers",
            "Fast growing climber",
            "Night-blooming varieties available",
            "Attracts beneficial insects",
            "Used in perfume making"
        ],
        "care_tips": [
            "Provide strong support structure",
            "Prune after flowering",
            "Regular feeding during growing season",
            "Mulch roots to keep cool",
            "Train growth direction regularly"
        ],
        "stock": 18,
        "is_featured": False
    },
    {
        "id": 6,
        "name": "Petunia",
        "botanical_name": "Petunia × atkinsiana",
        "description": "Popular annual bedding plant with trumpet-shaped flowers in wide range of colors. Excellent for containers, hanging baskets, and garden beds.",
        "price": 55,
        "original_price": 75,
        "image": "petunia.jpg",
        "category": "Flowering Plants",
        "plant_type": "Annual",
        "mature_height": "6-18 inches",
        "flowering_season": "Spring to Fall",
        "light_requirement": "bright",
        "water_requirement": "medium",
        "soil_preference": "well-draining",
        "care_level": "easy",
        "key_features": [
            "Wide range of colors",
            "Continuous blooming",
            "Perfect for containers",
            "Heat tolerant",
            "Fragrant varieties available"
        ],
        "care_tips": [
            "Deadhead regularly for more blooms",
            "Pinch back leggy growth",
            "Water at soil level",
            "Feed every 2-3 weeks",
            "Protect from heavy rain"
        ],
        "stock": 35,
        "is_featured": False
    },
    {
        "id": 7,
        "name": "Bougainvillea",
        "botanical_name": "Bougainvillea spectabilis",
        "description": "Vibrant tropical vine with colorful bracts that look like flowers. Very drought tolerant once established. Perfect for hot, sunny locations.",
        "price": 165,
        "original_price": 210,
        "image": "bougainvillea.jpg",
        "category": "Flowering Plants",
        "plant_type": "Climbing Vine",
        "mature_height": "6-20 feet",
        "flowering_season": "Year-round in warm climates",
        "light_requirement": "direct",
        "water_requirement": "low",
        "soil_preference": "well-draining",
        "care_level": "easy",
        "key_features": [
            "Vibrant colored bracts",
            "Extremely drought tolerant",
            "Thorny climbing vine",
            "Long blooming season",
            "Low maintenance"
        ],
        "care_tips": [
            "Allow soil to dry between watering",
            "Prune to control size",
            "Minimal fertilization needed",
            "Handle with care due to thorns",
            "Protect from frost"
        ],
        "stock": 22,
        "is_featured": False
    },
    {
        "id": 8,
        "name": "Lavender",
        "botanical_name": "Lavandula angustifolia",
        "description": "Aromatic perennial herb with fragrant purple flower spikes. Used for aromatherapy, cooking, and natural pest control. Drought tolerant and bee-friendly.",
        "price": 95,
        "original_price": 120,
        "image": "lavender.jpg",
        "category": "Flowering Plants",
        "plant_type": "Perennial Herb",
        "mature_height": "1-3 feet",
        "flowering_season": "Summer",
        "light_requirement": "direct",
        "water_requirement": "low",
        "soil_preference": "well-draining, alkaline",
        "care_level": "easy",
        "key_features": [
            "Highly fragrant flowers",
            "Culinary and medicinal uses",
            "Attracts bees and butterflies",
            "Natural pest repellent",
            "Drought tolerant"
        ],
        "care_tips": [
            "Avoid overwatering",
            "Prune after flowering",
            "Harvest flowers before fully open",
            "Provide good drainage",
            "Minimal fertilization required"
        ],
        "stock": 28,
        "is_featured": False
    },
    {
        "id": 9,
        "name": "Geranium",
        "botanical_name": "Pelargonium spp.",
        "description": "Popular bedding plant with clusters of colorful flowers and aromatic foliage. Excellent for containers, window boxes, and garden beds.",
        "price": 65,
        "original_price": 85,
        "image": "geranium.jpg",
        "category": "Flowering Plants",
        "plant_type": "Perennial (treated as annual)",
        "mature_height": "8-24 inches",
        "flowering_season": "Spring to Fall",
        "light_requirement": "bright",
        "water_requirement": "medium",
        "soil_preference": "well-draining",
        "care_level": "easy",
        "key_features": [
            "Clusters of colorful flowers",
            "Aromatic foliage",
            "Perfect for containers",
            "Heat tolerant",
            "Can overwinter indoors"
        ],
        "care_tips": [
            "Allow soil to dry slightly between watering",
            "Deadhead spent flowers",
            "Pinch growing tips for bushier growth",
            "Bring indoors before frost",
            "Reduce watering in winter"
        ],
        "stock": 32,
        "is_featured": False
    },
    {
        "id": 10,
        "name": "Zinnia",
        "botanical_name": "Zinnia elegans",
        "description": "Colorful annual flowers that are easy to grow and attract butterflies. Available in many colors and sizes. Excellent cut flowers with long vase life.",
        "price": 40,
        "original_price": 55,
        "image": "zinnia.jpg",
        "category": "Flowering Plants",
        "plant_type": "Annual",
        "mature_height": "6-36 inches",
        "flowering_season": "Summer to Fall",
        "light_requirement": "direct",
        "water_requirement": "medium",
        "soil_preference": "well-draining",
        "care_level": "easy",
        "key_features": [
            "Wide range of colors",
            "Attracts butterflies",
            "Excellent cut flowers",
            "Heat tolerant",
            "Easy from seed"
        ],
        "care_tips": [
            "Water at soil level to prevent mildew",
            "Deadhead for continuous blooms",
            "Plant after last frost",
            "Space plants for good air circulation",
            "Harvest flowers in morning"
        ],
        "stock": 45,
        "is_featured": False
    },
    {
        "id": 11,
        "name": "Cosmos",
        "botanical_name": "Cosmos bipinnatus",
        "description": "Delicate annual with feathery foliage and daisy-like flowers. Very easy to grow and self-seeds readily. Attracts beneficial insects and butterflies.",
        "price": 35,
        "original_price": 50,
        "image": "cosmos.jpg",
        "category": "Flowering Plants",
        "plant_type": "Annual",
        "mature_height": "1-6 feet",
        "flowering_season": "Summer to Fall",
        "light_requirement": "bright",
        "water_requirement": "low",
        "soil_preference": "poor to average",
        "care_level": "easy",
        "key_features": [
            "Feathery, delicate foliage",
            "Attracts beneficial insects",
            "Self-seeds readily",
            "Thrives in poor soil",
            "Excellent cut flowers"
        ],
        "care_tips": [
            "Avoid rich soil for best flowering",
            "Deadhead to prevent excessive self-seeding",
            "Stake tall varieties",
            "Drought tolerant once established",
            "Direct sow in garden"
        ],
        "stock": 38,
        "is_featured": False
    },
    {
        "id": 12,
        "name": "Dahlia",
        "botanical_name": "Dahlia spp.",
        "description": "Showy perennial with large, colorful blooms in various forms. Tuberous roots can be lifted and stored for winter. Excellent for cutting gardens.",
        "price": 135,
        "original_price": 175,
        "image": "dahlia.jpg",
        "category": "Flowering Plants",
        "plant_type": "Perennial Tuber",
        "mature_height": "1-8 feet",
        "flowering_season": "Summer to Fall",
        "light_requirement": "bright",
        "water_requirement": "medium",
        "soil_preference": "rich, well-draining",
        "care_level": "medium",
        "key_features": [
            "Large, showy flowers",
            "Multiple flower forms",
            "Excellent cut flowers",
            "Wide range of colors",
            "Tubers can be stored"
        ],
        "care_tips": [
            "Plant tubers after soil warms",
            "Stake tall varieties",
            "Deadhead regularly",
            "Dig tubers after first frost",
            "Divide tubers for propagation"
        ],
        "stock": 24,
        "is_featured": False
    }
]

def get_all_products():
    """Return all flowering plants"""
    return flowering_plants

def get_featured_products(limit=4):
    """Return featured flowering plants"""
    featured = [plant for plant in flowering_plants if plant.get('is_featured', False)]
    return featured[:limit]

def get_product_by_id(product_id):
    """Get a specific product by ID"""
    try:
        return flowering_plants[int(product_id)]
    except (IndexError, ValueError):
        return None

def get_products_by_category(category):
    """Get products by category"""
    return [plant for plant in flowering_plants if plant['category'].lower() == category.lower()]

def search_products(query):
    """Search products by name or description"""
    query = query.lower()
    return [
        plant for plant in flowering_plants 
        if query in plant['name'].lower() or query in plant['description'].lower()
    ]
