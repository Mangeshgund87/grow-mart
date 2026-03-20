-- Grow Mart Database Schema
-- Smart Nursery & Agri Store Database Design

-- Create database
CREATE DATABASE IF NOT EXISTS growmart_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE growmart_db;

-- Users table
CREATE TABLE users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(80) UNIQUE NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    phone VARCHAR(15),
    address TEXT,
    city VARCHAR(50),
    state VARCHAR(50),
    pincode VARCHAR(10),
    membership_type VARCHAR(20) DEFAULT 'basic',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    
    INDEX idx_email (email),
    INDEX idx_username (username),
    INDEX idx_phone (phone)
);

-- Categories table
CREATE TABLE categories (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    slug VARCHAR(100) UNIQUE NOT NULL,
    description TEXT,
    image VARCHAR(200),
    parent_id INT,
    is_active BOOLEAN DEFAULT TRUE,
    sort_order INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    FOREIGN KEY (parent_id) REFERENCES categories(id) ON DELETE SET NULL,
    INDEX idx_slug (slug),
    INDEX idx_parent (parent_id),
    INDEX idx_active (is_active)
);

-- Products table
CREATE TABLE products (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(200) NOT NULL,
    slug VARCHAR(200) UNIQUE NOT NULL,
    sku VARCHAR(50) UNIQUE NOT NULL,
    description TEXT,
    short_description TEXT,
    price DECIMAL(10,2) NOT NULL,
    original_price DECIMAL(10,2),
    cost_price DECIMAL(10,2),
    
    -- Plant-specific attributes
    botanical_name VARCHAR(200),
    light_requirement ENUM('low', 'medium', 'bright', 'direct'),
    water_requirement ENUM('low', 'medium', 'high'),
    care_level ENUM('easy', 'medium', 'advanced'),
    plant_type ENUM('indoor', 'outdoor', 'flowering', 'foliage', 'succulent', 'herb', 'fruit'),
    pet_friendly BOOLEAN DEFAULT FALSE,
    air_purifying BOOLEAN DEFAULT FALSE,
    flowering_season VARCHAR(50),
    mature_height VARCHAR(50),
    mature_width VARCHAR(50),
    growth_rate ENUM('slow', 'medium', 'fast'),
    
    -- Inventory
    stock_quantity INT DEFAULT 0,
    min_stock_level INT DEFAULT 5,
    track_inventory BOOLEAN DEFAULT TRUE,
    
    -- SEO and meta
    meta_title VARCHAR(200),
    meta_description TEXT,
    meta_keywords TEXT,
    
    -- Status and dates
    status ENUM('active', 'inactive', 'draft') DEFAULT 'active',
    featured BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    -- Foreign keys
    category_id INT NOT NULL,
    
    FOREIGN KEY (category_id) REFERENCES categories(id),
    INDEX idx_slug (slug),
    INDEX idx_sku (sku),
    INDEX idx_category (category_id),
    INDEX idx_status (status),
    INDEX idx_featured (featured),
    INDEX idx_price (price),
    INDEX idx_plant_type (plant_type),
    INDEX idx_light_req (light_requirement),
    INDEX idx_care_level (care_level),
    FULLTEXT KEY idx_search (name, description, botanical_name)
);

-- Product images table
CREATE TABLE product_images (
    id INT PRIMARY KEY AUTO_INCREMENT,
    product_id INT NOT NULL,
    image_url VARCHAR(300) NOT NULL,
    alt_text VARCHAR(200),
    sort_order INT DEFAULT 0,
    is_primary BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
    INDEX idx_product (product_id),
    INDEX idx_primary (is_primary)
);

-- Orders table
CREATE TABLE orders (
    id INT PRIMARY KEY AUTO_INCREMENT,
    order_number VARCHAR(50) UNIQUE NOT NULL,
    user_id INT NOT NULL,
    
    -- Order details
    status ENUM('pending', 'confirmed', 'processing', 'shipped', 'delivered', 'cancelled') DEFAULT 'pending',
    payment_status ENUM('pending', 'paid', 'failed', 'refunded') DEFAULT 'pending',
    payment_method VARCHAR(50),
    
    -- Amounts
    subtotal DECIMAL(10,2) NOT NULL,
    tax_amount DECIMAL(10,2) DEFAULT 0,
    shipping_amount DECIMAL(10,2) DEFAULT 0,
    discount_amount DECIMAL(10,2) DEFAULT 0,
    total_amount DECIMAL(10,2) NOT NULL,
    
    -- Addresses (stored as JSON for flexibility)
    billing_address JSON,
    shipping_address JSON,
    
    -- Tracking
    tracking_number VARCHAR(100),
    shipped_at TIMESTAMP NULL,
    delivered_at TIMESTAMP NULL,
    
    -- Notes
    customer_notes TEXT,
    admin_notes TEXT,
    
    -- Dates
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    FOREIGN KEY (user_id) REFERENCES users(id),
    INDEX idx_order_number (order_number),
    INDEX idx_user (user_id),
    INDEX idx_status (status),
    INDEX idx_created (created_at)
);

-- Order items table
CREATE TABLE order_items (
    id INT PRIMARY KEY AUTO_INCREMENT,
    order_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT NOT NULL,
    unit_price DECIMAL(10,2) NOT NULL,
    total_price DECIMAL(10,2) NOT NULL,
    
    -- Product details at time of order
    product_name VARCHAR(200) NOT NULL,
    product_sku VARCHAR(50) NOT NULL,
    
    FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id),
    INDEX idx_order (order_id),
    INDEX idx_product (product_id)
);

-- Cart items table
CREATE TABLE cart_items (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT NOT NULL DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
    UNIQUE KEY unique_user_product (user_id, product_id),
    INDEX idx_user (user_id)
);

-- Wishlist items table
CREATE TABLE wishlist_items (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    product_id INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
    UNIQUE KEY unique_user_product (user_id, product_id),
    INDEX idx_user (user_id)
);

-- Reviews table
CREATE TABLE reviews (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    product_id INT NOT NULL,
    rating INT NOT NULL CHECK (rating >= 1 AND rating <= 5),
    title VARCHAR(200),
    content TEXT,
    verified_purchase BOOLEAN DEFAULT FALSE,
    helpful_votes INT DEFAULT 0,
    status ENUM('pending', 'approved', 'rejected') DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (product_id) REFERENCES products(id),
    INDEX idx_product (product_id),
    INDEX idx_user (user_id),
    INDEX idx_status (status),
    INDEX idx_rating (rating)
);

-- Services table
CREATE TABLE services (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(200) NOT NULL,
    slug VARCHAR(200) UNIQUE NOT NULL,
    description TEXT,
    short_description TEXT,
    price DECIMAL(10,2),
    price_type ENUM('fixed', 'per_hour', 'per_sqft', 'quote') DEFAULT 'fixed',
    duration VARCHAR(50),
    service_type ENUM('landscaping', 'maintenance', 'consultation', 'design', 'installation') NOT NULL,
    features JSON,
    image VARCHAR(200),
    is_active BOOLEAN DEFAULT TRUE,
    featured BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    INDEX idx_slug (slug),
    INDEX idx_type (service_type),
    INDEX idx_active (is_active)
);

-- Service bookings table
CREATE TABLE service_bookings (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    service_id INT NOT NULL,
    
    -- Booking details
    preferred_date DATE NOT NULL,
    preferred_time TIME NOT NULL,
    actual_date DATE,
    actual_time TIME,
    
    -- Contact info
    contact_name VARCHAR(100) NOT NULL,
    contact_phone VARCHAR(15) NOT NULL,
    contact_email VARCHAR(120) NOT NULL,
    
    -- Location
    address TEXT NOT NULL,
    city VARCHAR(50) NOT NULL,
    state VARCHAR(50) NOT NULL,
    pincode VARCHAR(10) NOT NULL,
    
    -- Service details
    description TEXT,
    requirements TEXT,
    area_size VARCHAR(50),
    
    -- Status and pricing
    status ENUM('pending', 'confirmed', 'in_progress', 'completed', 'cancelled') DEFAULT 'pending',
    estimated_price DECIMAL(10,2),
    final_price DECIMAL(10,2),
    
    -- Notes
    customer_notes TEXT,
    admin_notes TEXT,
    
    -- Dates
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (service_id) REFERENCES services(id),
    INDEX idx_user (user_id),
    INDEX idx_service (service_id),
    INDEX idx_status (status),
    INDEX idx_date (preferred_date)
);

-- Newsletter subscribers table
CREATE TABLE newsletter (
    id INT PRIMARY KEY AUTO_INCREMENT,
    email VARCHAR(120) UNIQUE NOT NULL,
    subscribed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    preferences JSON,
    
    INDEX idx_email (email),
    INDEX idx_active (is_active)
);

-- Plant care reminders table
CREATE TABLE plant_care_reminders (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT,
    name VARCHAR(100) NOT NULL,
    phone VARCHAR(15) NOT NULL,
    plant_type VARCHAR(50) NOT NULL,
    reminder_type ENUM('watering', 'fertilizing', 'pruning', 'general') NOT NULL,
    frequency_days INT NOT NULL,
    next_reminder DATETIME NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
    INDEX idx_user (user_id),
    INDEX idx_next_reminder (next_reminder),
    INDEX idx_active (is_active)
);

-- Blog posts table
CREATE TABLE blogs (
    id INT PRIMARY KEY AUTO_INCREMENT,
    title VARCHAR(200) NOT NULL,
    slug VARCHAR(200) UNIQUE NOT NULL,
    excerpt TEXT,
    content TEXT NOT NULL,
    featured_image VARCHAR(200),
    author VARCHAR(100),
    tags TEXT,
    category VARCHAR(50),
    status ENUM('draft', 'published') DEFAULT 'draft',
    featured BOOLEAN DEFAULT FALSE,
    views INT DEFAULT 0,
    meta_title VARCHAR(200),
    meta_description TEXT,
    published_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    INDEX idx_slug (slug),
    INDEX idx_status (status),
    INDEX idx_category (category),
    INDEX idx_featured (featured),
    FULLTEXT KEY idx_content (title, content, excerpt)
);

-- Smart device/IoT sensor data table
CREATE TABLE iot_sensor_data (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    device_id VARCHAR(100) NOT NULL,
    device_type ENUM('soil_moisture', 'temperature', 'humidity', 'ph', 'light') NOT NULL,
    location VARCHAR(100),
    sensor_value DECIMAL(10,2) NOT NULL,
    unit VARCHAR(10),
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (user_id) REFERENCES users(id),
    INDEX idx_user (user_id),
    INDEX idx_device (device_id),
    INDEX idx_timestamp (timestamp)
);

-- Plant diagnosis history table
CREATE TABLE plant_diagnosis (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT,
    image_url VARCHAR(300),
    diagnosis_result JSON,
    confidence_score DECIMAL(3,2),
    treatment_recommendation TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
    INDEX idx_user (user_id),
    INDEX idx_created (created_at)
);

-- Insert sample data

-- Categories
INSERT INTO categories (name, slug, description, sort_order) VALUES
('Indoor Plants', 'indoor-plants', 'Perfect plants for indoor decoration and air purification', 1),
('Outdoor Plants', 'outdoor-plants', 'Hardy plants for gardens and outdoor spaces', 2),
('Seeds', 'seeds', 'High quality seeds for vegetables, flowers, and herbs', 3),
('Garden Tools', 'garden-tools', 'Professional gardening tools and equipment', 4),
('Fertilizers', 'fertilizers', 'Organic and chemical fertilizers for healthy plant growth', 5),
('Smart Devices', 'smart-devices', 'IoT sensors and smart gardening solutions', 6),
('Hydroponics', 'hydroponics', 'Complete hydroponic systems and supplies', 7),
('Pots & Planters', 'pots-planters', 'Beautiful pots and planters for all plant types', 8);

-- Sample products
INSERT INTO products (name, slug, sku, description, short_description, price, original_price, botanical_name, light_requirement, water_requirement, care_level, plant_type, pet_friendly, air_purifying, category_id, featured, stock_quantity) VALUES
('Snake Plant', 'snake-plant', 'SP001', 'The Snake Plant (Sansevieria trifasciata) is one of the most popular houseplants. It is known for its upright, sword-like leaves with green and yellow variegation. This plant is extremely low-maintenance and can tolerate low light conditions.', 'Low-maintenance air purifying plant perfect for beginners', 299.00, 399.00, 'Sansevieria trifasciata', 'low', 'low', 'easy', 'indoor', TRUE, TRUE, 1, TRUE, 50),

('Monstera Deliciosa', 'monstera-deliciosa', 'MD001', 'The Monstera Deliciosa, also known as the Swiss Cheese Plant, is famous for its distinctive split leaves. It is a climbing plant that can grow quite large and makes a stunning statement piece in any room.', 'Instagram-famous split-leaf plant for bright indoor spaces', 599.00, 799.00, 'Monstera deliciosa', 'bright', 'medium', 'medium', 'indoor', FALSE, TRUE, 1, TRUE, 25),

('Peace Lily', 'peace-lily', 'PL001', 'The Peace Lily (Spathiphyllum) is an elegant flowering houseplant known for its beautiful white blooms and glossy green leaves. It is excellent for air purification and can bloom indoors with proper care.', 'Elegant flowering plant that purifies air naturally', 399.00, 499.00, 'Spathiphyllum wallisii', 'medium', 'high', 'easy', 'indoor', FALSE, TRUE, 1, TRUE, 35),

('Fiddle Leaf Fig', 'fiddle-leaf-fig', 'FLF001', 'The Fiddle Leaf Fig (Ficus lyrata) is a trendy houseplant with large, violin-shaped leaves. It can grow into an impressive tree-like specimen and is perfect for making a bold statement in modern interiors.', 'Trendy statement plant with large violin-shaped leaves', 899.00, 1199.00, 'Ficus lyrata', 'bright', 'medium', 'advanced', 'indoor', FALSE, FALSE, 1, TRUE, 15),

('Rose Plant', 'rose-plant', 'RP001', 'Beautiful flowering rose plant available in multiple colors. Perfect for outdoor gardens and patios. Regular blooming variety that produces fragrant flowers throughout the growing season.', 'Classic flowering plant for outdoor gardens', 249.00, 299.00, 'Rosa sp.', 'direct', 'medium', 'medium', 'outdoor', FALSE, FALSE, 2, TRUE, 40),

('Smart Soil Sensor', 'smart-soil-sensor', 'SSS001', 'WiFi-enabled soil moisture sensor that monitors your plants and sends alerts to your smartphone. Works with our mobile app to provide real-time monitoring and care recommendations.', 'IoT soil sensor with smartphone alerts', 1299.00, 1599.00, NULL, NULL, NULL, NULL, NULL, NULL, NULL, 6, TRUE, 20),

('Organic Plant Food', 'organic-plant-food', 'OPF001', 'All-natural organic fertilizer suitable for all types of plants. Slow-release formula provides balanced nutrition for healthy growth. Safe for pets and children.', 'Slow-release organic fertilizer for all plants', 199.00, 249.00, NULL, NULL, NULL, NULL, NULL, NULL, NULL, 5, FALSE, 100);

-- Sample services
INSERT INTO services (name, slug, description, short_description, price, price_type, service_type, is_active, featured) VALUES
('Landscaping Design', 'landscaping-design', 'Complete landscape design and installation service for residential and commercial properties. Our expert team will transform your outdoor space into a beautiful garden.', 'Professional landscape design and installation', 5000.00, 'quote', 'landscaping', TRUE, TRUE),

('Terrace Garden Setup', 'terrace-garden-setup', 'Transform your terrace or balcony into a lush green space. Includes plant selection, container arrangement, irrigation setup, and maintenance guidance.', 'Complete terrace garden setup service', 2500.00, 'fixed', 'installation', TRUE, TRUE),

('Plant Health Consultation', 'plant-health-consultation', 'Expert consultation for plant health issues. Our plant doctors will diagnose problems and provide treatment recommendations.', 'Expert plant health diagnosis and treatment', 500.00, 'per_hour', 'consultation', TRUE, TRUE),

('Garden Maintenance', 'garden-maintenance', 'Regular garden maintenance service including pruning, watering, fertilizing, and pest control. Available on weekly, monthly, or seasonal basis.', 'Regular garden care and maintenance', 800.00, 'quote', 'maintenance', TRUE, FALSE);

-- Sample newsletter subscribers
INSERT INTO newsletter (email) VALUES 
('john.doe@example.com'),
('jane.smith@example.com'),
('garden.lover@email.com');

-- Sample reviews
INSERT INTO reviews (user_id, product_id, rating, title, content, status) VALUES
(1, 1, 5, 'Perfect for beginners!', 'I am a complete beginner to houseplants and this snake plant has been perfect. It requires minimal care and looks great in my living room.', 'approved'),
(1, 2, 4, 'Beautiful plant but needs attention', 'The Monstera is absolutely gorgeous and the leaves are stunning. However, it does need regular care and bright light to thrive.', 'approved'),
(1, 3, 5, 'Blooms regularly!', 'My peace lily has been blooming consistently and the flowers are beautiful. Great air purifier too!', 'approved');

-- Create indexes for better performance
CREATE INDEX idx_products_search ON products(name, description(255));
CREATE INDEX idx_orders_date_status ON orders(created_at, status);
CREATE INDEX idx_reviews_product_rating ON reviews(product_id, rating);

-- Create view for product listings with average ratings
CREATE VIEW product_listings AS
SELECT 
    p.*,
    COALESCE(AVG(r.rating), 0) as average_rating,
    COUNT(r.id) as review_count,
    c.name as category_name,
    (SELECT image_url FROM product_images pi WHERE pi.product_id = p.id AND pi.is_primary = TRUE LIMIT 1) as primary_image
FROM products p
LEFT JOIN reviews r ON p.id = r.product_id AND r.status = 'approved'
LEFT JOIN categories c ON p.category_id = c.id
WHERE p.status = 'active'
GROUP BY p.id;

-- Create triggers for automatic stock updates
DELIMITER //

CREATE TRIGGER update_stock_after_order
AFTER INSERT ON order_items
FOR EACH ROW
BEGIN
    UPDATE products 
    SET stock_quantity = stock_quantity - NEW.quantity
    WHERE id = NEW.product_id AND track_inventory = TRUE;
END//

CREATE TRIGGER update_order_total
BEFORE UPDATE ON orders
FOR EACH ROW
BEGIN
    SET NEW.updated_at = CURRENT_TIMESTAMP;
END//

DELIMITER ;

-- Create stored procedure for plant recommendations
DELIMITER //

CREATE PROCEDURE GetPlantRecommendations(
    IN user_light VARCHAR(50),
    IN user_care_level VARCHAR(20),
    IN user_pet_friendly BOOLEAN,
    IN limit_count INT
)
BEGIN
    SELECT p.*, 
           COALESCE(AVG(r.rating), 0) as avg_rating,
           COUNT(r.id) as review_count
    FROM products p
    LEFT JOIN reviews r ON p.id = r.product_id AND r.status = 'approved'
    WHERE p.status = 'active'
    AND p.plant_type = 'indoor'
    AND (user_light IS NULL OR p.light_requirement = user_light)
    AND (user_care_level IS NULL OR p.care_level = user_care_level)
    AND (user_pet_friendly IS NULL OR p.pet_friendly = user_pet_friendly)
    GROUP BY p.id
    ORDER BY p.featured DESC, avg_rating DESC, p.created_at DESC
    LIMIT limit_count;
END//

DELIMITER ;