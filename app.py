# Grow Mart - Smart Nursery & Agri Store Flask Application
# 
# 
# 
from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash, send_file
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from flask_mail import Mail, Message
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, IntegerField, FloatField, BooleanField
from wtforms.validators import DataRequired, Email, Length
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import os
import json
import datetime
from PIL import Image
import requests
import pandas as pd
from io import BytesIO
from flowering_products import get_all_products, get_featured_products, get_product_by_id
try:
    import importlib
    mysql_connector = importlib.import_module('mysql.connector')
    Error = getattr(mysql_connector, 'Error', Exception)
    HAS_MYSQL = True
except ImportError:
    mysql_connector = None
    Error = Exception
    HAS_MYSQL = False
import logging

# Initialize Flask app
app = Flask(__name__)
app.config.from_object('config.Config')

# Initialize extensions
db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
mail = Mail(app)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Inject common site settings into all templates
@app.context_processor
def inject_site_settings():
    return {
        'site_name': app.config.get('SITE_NAME', 'Grow Mart'),
        'site_url': app.config.get('SITE_URL', 'http://localhost:5000'),
        'contact_phone': app.config.get('CONTACT_PHONE', '+919876543210')
    }

# Database Models
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    phone = db.Column(db.String(15))
    address = db.Column(db.Text)
    city = db.Column(db.String(50))
    state = db.Column(db.String(50))
    pincode = db.Column(db.String(10))
    membership_type = db.Column(db.String(20), default='basic')
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)

    # Relationships
    orders = db.relationship('Order', backref='user', lazy=True)
    reviews = db.relationship('Review', backref='user', lazy=True)
    wishlist_items = db.relationship('WishlistItem', backref='user', lazy=True)
    cart_items = db.relationship('CartItem', backref='user', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    slug = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text)
    image = db.Column(db.String(200))
    parent_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    sort_order = db.Column(db.Integer, default=0)

    # Relationships
    products = db.relationship('Product', backref='category', lazy=True)
    parent = db.relationship('Category', remote_side=[id], backref='subcategories')

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    slug = db.Column(db.String(200), unique=True, nullable=False)
    sku = db.Column(db.String(50), unique=True, nullable=False)
    description = db.Column(db.Text)
    short_description = db.Column(db.Text)
    price = db.Column(db.Float, nullable=False)
    original_price = db.Column(db.Float)
    cost_price = db.Column(db.Float)
    
    # Plant-specific attributes
    botanical_name = db.Column(db.String(200))
    light_requirement = db.Column(db.String(50))  # low, medium, bright, direct
    water_requirement = db.Column(db.String(50))  # low, medium, high
    care_level = db.Column(db.String(20))  # easy, medium, advanced
    plant_type = db.Column(db.String(50))  # indoor, outdoor, flowering, foliage
    pet_friendly = db.Column(db.Boolean, default=False)
    air_purifying = db.Column(db.Boolean, default=False)
    flowering_season = db.Column(db.String(50))
    mature_height = db.Column(db.String(50))
    mature_width = db.Column(db.String(50))
    growth_rate = db.Column(db.String(20))  # slow, medium, fast
    
    # Inventory
    stock_quantity = db.Column(db.Integer, default=0)
    min_stock_level = db.Column(db.Integer, default=5)
    track_inventory = db.Column(db.Boolean, default=True)
    
    # SEO and meta
    meta_title = db.Column(db.String(200))
    meta_description = db.Column(db.Text)
    meta_keywords = db.Column(db.Text)
    
    # Status and dates
    status = db.Column(db.String(20), default='active')  # active, inactive, draft
    featured = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)
    
    # Foreign keys
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=False)
    
    # Relationships
    images = db.relationship('ProductImage', backref='product', lazy=True)
    reviews = db.relationship('Review', backref='product', lazy=True)
    order_items = db.relationship('OrderItem', backref='product', lazy=True)
    wishlist_items = db.relationship('WishlistItem', backref='product', lazy=True)
    cart_items = db.relationship('CartItem', backref='product', lazy=True)
    
    @property
    def average_rating(self):
        if self.reviews:
            return sum(review.rating for review in self.reviews) / len(self.reviews)
        return 0
    
    @property
    def review_count(self):
        return len(self.reviews)
    
    @property
    def discount_percentage(self):
        if self.original_price and self.original_price > self.price:
            return int(((self.original_price - self.price) / self.original_price) * 100)
        return 0
    
    @property
    def in_stock(self):
        return self.stock_quantity > 0 if self.track_inventory else True

class ProductImage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    image_url = db.Column(db.String(300), nullable=False)
    alt_text = db.Column(db.String(200))
    sort_order = db.Column(db.Integer, default=0)
    is_primary = db.Column(db.Boolean, default=False)

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_number = db.Column(db.String(50), unique=True, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    # Order details
    status = db.Column(db.String(20), default='pending')  # pending, confirmed, processing, shipped, delivered, cancelled
    payment_status = db.Column(db.String(20), default='pending')  # pending, paid, failed, refunded
    payment_method = db.Column(db.String(50))
    
    # Amounts
    subtotal = db.Column(db.Float, nullable=False)
    tax_amount = db.Column(db.Float, default=0)
    shipping_amount = db.Column(db.Float, default=0)
    discount_amount = db.Column(db.Float, default=0)
    total_amount = db.Column(db.Float, nullable=False)
    
    # Addresses
    billing_address = db.Column(db.Text)
    shipping_address = db.Column(db.Text)
    
    # Tracking
    tracking_number = db.Column(db.String(100))
    shipped_at = db.Column(db.DateTime)
    delivered_at = db.Column(db.DateTime)
    
    # Notes
    customer_notes = db.Column(db.Text)
    admin_notes = db.Column(db.Text)
    
    # Dates
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)
    
    # Relationships
    items = db.relationship('OrderItem', backref='order', lazy=True)

class OrderItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    unit_price = db.Column(db.Float, nullable=False)
    total_price = db.Column(db.Float, nullable=False)
    
    # Product details at time of order (for historical accuracy)
    product_name = db.Column(db.String(200), nullable=False)
    product_sku = db.Column(db.String(50), nullable=False)

class CartItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=1)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

class WishlistItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

class Review(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    rating = db.Column(db.Integer, nullable=False)  # 1-5 stars
    title = db.Column(db.String(200))
    content = db.Column(db.Text)
    verified_purchase = db.Column(db.Boolean, default=False)
    helpful_votes = db.Column(db.Integer, default=0)
    status = db.Column(db.String(20), default='pending')  # pending, approved, rejected
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

class Service(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    slug = db.Column(db.String(200), unique=True, nullable=False)
    description = db.Column(db.Text)
    short_description = db.Column(db.Text)
    price = db.Column(db.Float)
    price_type = db.Column(db.String(20))  # fixed, per_hour, per_sqft, quote
    duration = db.Column(db.String(50))
    service_type = db.Column(db.String(50))  # landscaping, maintenance, consultation, design
    features = db.Column(db.Text)  # JSON string
    image = db.Column(db.String(200))
    is_active = db.Column(db.Boolean, default=True)
    featured = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    
    # Relationships
    bookings = db.relationship('ServiceBooking', backref='service', lazy=True)

class ServiceBooking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    service_id = db.Column(db.Integer, db.ForeignKey('service.id'), nullable=False)
    
    # Booking details
    preferred_date = db.Column(db.Date, nullable=False)
    preferred_time = db.Column(db.Time, nullable=False)
    actual_date = db.Column(db.Date)
    actual_time = db.Column(db.Time)
    
    # Contact info
    contact_name = db.Column(db.String(100), nullable=False)
    contact_phone = db.Column(db.String(15), nullable=False)
    contact_email = db.Column(db.String(120), nullable=False)
    
    # Location
    address = db.Column(db.Text, nullable=False)
    city = db.Column(db.String(50), nullable=False)
    state = db.Column(db.String(50), nullable=False)
    pincode = db.Column(db.String(10), nullable=False)
    
    # Service details
    description = db.Column(db.Text)
    requirements = db.Column(db.Text)
    area_size = db.Column(db.String(50))
    
    # Status and pricing
    status = db.Column(db.String(20), default='pending')  # pending, confirmed, in_progress, completed, cancelled
    estimated_price = db.Column(db.Float)
    final_price = db.Column(db.Float)
    
    # Notes
    customer_notes = db.Column(db.Text)
    admin_notes = db.Column(db.Text)
    
    # Dates
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

class Newsletter(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    subscribed_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    preferences = db.Column(db.Text)  # JSON string for preferences

class PlantCareReminder(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(15), nullable=False)
    plant_type = db.Column(db.String(50), nullable=False)
    reminder_type = db.Column(db.String(20), nullable=False)  # watering, fertilizing, pruning
    frequency_days = db.Column(db.Integer, nullable=False)
    next_reminder = db.Column(db.DateTime, nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

class Blog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    slug = db.Column(db.String(200), unique=True, nullable=False)
    excerpt = db.Column(db.Text)
    content = db.Column(db.Text, nullable=False)
    featured_image = db.Column(db.String(200))
    author = db.Column(db.String(100))
    tags = db.Column(db.Text)  # comma-separated
    category = db.Column(db.String(50))
    status = db.Column(db.String(20), default='draft')  # draft, published
    featured = db.Column(db.Boolean, default=False)
    views = db.Column(db.Integer, default=0)
    meta_title = db.Column(db.String(200))
    meta_description = db.Column(db.Text)
    published_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

# Smart Features Models
class PlantDiagnosis(db.Model):
    __tablename__ = 'plant_diagnosis'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    plant_name = db.Column(db.String(100), nullable=False)
    symptoms = db.Column(db.Text)
    diagnosis = db.Column(db.Text)
    treatment = db.Column(db.Text)
    confidence_score = db.Column(db.Float)
    status = db.Column(db.String(50))
    diagnosis_date = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'plant_name': self.plant_name,
            'symptoms': self.symptoms,
            'diagnosis': self.diagnosis,
            'treatment': self.treatment,
            'confidence_score': self.confidence_score,
            'status': self.status,
            'diagnosis_date': self.diagnosis_date.isoformat()
        }

class UserPlant(db.Model):
    __tablename__ = 'user_plants'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    plant_name = db.Column(db.String(100), nullable=False)
    plant_type = db.Column(db.String(100))
    care_schedule = db.Column(db.Text)
    location = db.Column(db.String(100))
    date_added = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    last_watered = db.Column(db.DateTime)
    next_water_date = db.Column(db.DateTime)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'plant_name': self.plant_name,
            'plant_type': self.plant_type,
            'care_schedule': self.care_schedule,
            'location': self.location,
            'date_added': self.date_added.isoformat(),
            'last_watered': self.last_watered.isoformat() if self.last_watered else None,
            'next_water_date': self.next_water_date.isoformat() if self.next_water_date else None
        }

class IoTSensorData(db.Model):
    __tablename__ = 'iot_sensor_data'
    
    id = db.Column(db.Integer, primary_key=True)
    device_id = db.Column(db.String(100), nullable=False)
    sensor_type = db.Column(db.String(50), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    
    # Sensor readings
    soil_moisture = db.Column(db.Float)
    temperature = db.Column(db.Float)
    humidity = db.Column(db.Float)
    light_level = db.Column(db.Float)
    ph_level = db.Column(db.Float)
    nutrient_level = db.Column(db.Float)
    
    def to_dict(self):
        return {
            'id': self.id,
            'device_id': self.device_id,
            'sensor_type': self.sensor_type,
            'timestamp': self.timestamp.isoformat(),
            'soil_moisture': self.soil_moisture,
            'temperature': self.temperature,
            'humidity': self.humidity,
            'light_level': self.light_level,
            'ph_level': self.ph_level,
            'nutrient_level': self.nutrient_level
        }

# User loader for Flask-Login
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Routes
@app.route('/health')
def health_check():
    """Health check endpoint for monitoring"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.datetime.utcnow().isoformat(),
        'version': '1.0.0'
    })

@app.route('/')
def index():
    """Home page with featured products and categories"""
    try:
        # Get featured products
        featured_products = Product.query.filter_by(featured=True, status='active').limit(8).all()
        
        # Get categories
        categories = Category.query.filter_by(is_active=True, parent_id=None).order_by(Category.sort_order).all()
        
        # Get latest blog posts
        latest_blogs = Blog.query.filter_by(status='published').order_by(Blog.created_at.desc()).limit(3).all()
        
        return render_template('index.html', 
                             featured_products=featured_products,
                             categories=categories,
                             latest_blogs=latest_blogs)
    except Exception as e:
        logger.error(f"Error loading homepage: {str(e)}")
        return render_template('index.html', 
                             featured_products=[],
                             categories=[],
                             latest_blogs=[])

@app.route('/shop')
def shop():
    """Shop page with flowering plants"""
    try:
        products = get_all_products()
        featured_products = get_featured_products()
        
        return render_template('shop.html', 
                             products=products,
                             featured_products=featured_products,
                             total_products=len(products))
    except Exception as e:
        logger.error(f"Error loading shop: {str(e)}")
        return render_template('shop.html', 
                             products=[],
                             featured_products=[],
                             total_products=0)

@app.route('/all-products')
def all_products():
    """All products page"""
    try:
        products = get_all_products()
        return render_template('all_products.html', products=products)
    except Exception as e:
        logger.error(f"Error loading all products: {str(e)}")
        return render_template('all_products.html', products=[])

@app.route('/product/<int:product_id>')
def product_detail_new(product_id):
    """Product detail page"""
    try:
        product = get_product_by_id(product_id)
        if not product:
            flash('Product not found', 'error')
            return redirect(url_for('shop'))
        
        products = get_all_products()
        return render_template('product_detail_new.html', 
                             product=product, 
                             product_id=product_id,
                             products=products)
    except Exception as e:
        logger.error(f"Error loading product detail: {str(e)}")
        flash('Error loading product', 'error')
        return redirect(url_for('shop'))

@app.route('/shop/<category_slug>')
def shop_category(category_slug=None):
    """Shop page with category filtering (legacy support)"""
    return redirect(url_for('shop'))

@app.route('/product/<slug>')
def product_detail(slug):
    """Product detail page"""
    product = Product.query.filter_by(slug=slug, status='active').first_or_404()
    
    # Get related products
    related_products = Product.query.filter(
        Product.category_id == product.category_id,
        Product.id != product.id,
        Product.status == 'active'
    ).limit(4).all()
    
    # Get reviews
    reviews = Review.query.filter_by(product_id=product.id, status='approved').order_by(Review.created_at.desc()).all()
    
    return render_template('product_detail.html', 
                         product=product,
                         related_products=related_products,
                         reviews=reviews)

# API Routes for AJAX calls
@app.route('/api/products/featured')
def api_featured_products():
    """API endpoint for featured products"""
    try:
        products = Product.query.filter_by(featured=True, status='active').limit(8).all()
        
        products_data = []
        for product in products:
            products_data.append({
                'id': product.id,
                'name': product.name,
                'description': product.short_description or product.description[:100] + '...',
                'price': product.price,
                'original_price': product.original_price,
                'discount': product.discount_percentage,
                'image': product.images[0].image_url if product.images else '/static/images/placeholder.jpg',
                'rating': product.average_rating,
                'review_count': product.review_count,
                'features': json.loads(product.meta_keywords) if product.meta_keywords else [],
                'in_stock': product.in_stock
            })
        
        return jsonify({
            'success': True,
            'products': products_data
        })
    except Exception as e:
        logger.error(f"API Error - Featured products: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'Failed to load products'
        }), 500

@app.route('/api/plants/smart-search')
def api_smart_search():
    """Smart plant search API"""
    try:
        query = request.args.get('q', '')
        filters = {
            'light': request.args.get('light', ''),
            'type': request.args.get('type', ''),
            'care': request.args.get('care', ''),
            'petSafe': request.args.get('petSafe', '')
        }
        
        # Build database query
        db_query = Product.query.filter_by(status='active')
        
        # Text search
        if query:
            db_query = db_query.filter(
                Product.name.contains(query) |
                Product.description.contains(query) |
                Product.botanical_name.contains(query)
            )
        
        # Apply filters
        if filters['light']:
            db_query = db_query.filter(Product.light_requirement == filters['light'])
        if filters['type']:
            db_query = db_query.filter(Product.plant_type == filters['type'])
        if filters['care']:
            db_query = db_query.filter(Product.care_level == filters['care'])
        if filters['petSafe'] == 'yes':
            db_query = db_query.filter(Product.pet_friendly == True)
        
        plants = db_query.limit(20).all()
        
        plants_data = []
        for plant in plants:
            plants_data.append({
                'id': plant.id,
                'name': plant.name,
                'description': plant.short_description or plant.description[:100] + '...',
                'price': plant.price,
                'image': plant.images[0].image_url if plant.images else '/static/images/placeholder.jpg',
                'light_requirement': plant.light_requirement,
                'care_level': plant.care_level,
                'pet_friendly': plant.pet_friendly
            })
        
        return jsonify({
            'success': True,
            'plants': plants_data
        })
    except Exception as e:
        logger.error(f"API Error - Smart search: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'Search failed'
        }), 500

@app.route('/api/cart/add', methods=['POST'])
@login_required
def api_add_to_cart():
    """Add product to cart"""
    try:
        data = request.get_json()
        product_id = data.get('product_id')
        quantity = data.get('quantity', 1)
        
        if not product_id:
            return jsonify({
                'success': False,
                'message': 'Product ID required'
            }), 400
        
        product = Product.query.get(product_id)
        if not product or product.status != 'active':
            return jsonify({
                'success': False,
                'message': 'Product not found'
            }), 404
        
        # Check if item already in cart
        cart_item = CartItem.query.filter_by(
            user_id=current_user.id,
            product_id=product_id
        ).first()
        
        if cart_item:
            cart_item.quantity += quantity
            cart_item.updated_at = datetime.datetime.utcnow()
        else:
            cart_item = CartItem(
                user_id=current_user.id,
                product_id=product_id,
                quantity=quantity
            )
            db.session.add(cart_item)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Product added to cart'
        })
        
    except Exception as e:
        logger.error(f"API Error - Add to cart: {str(e)}")
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': 'Failed to add to cart'
        }), 500

@app.route('/create-test-user')
def create_test_user():
    """Create a test user for testing cart functionality"""
    try:
        # Check if test user exists
        test_user = User.query.filter_by(username='testuser').first()
        if not test_user:
            test_user = User(
                username='testuser',
                email='test@example.com',
                password_hash=generate_password_hash('password'),
                first_name='Test',
                last_name='User',
                is_active=True
            )
            db.session.add(test_user)
            db.session.commit()
            
        # Auto login the test user
        login_user(test_user, remember=True)
        flash('Test user logged in successfully!', 'success')
        return redirect(url_for('index'))
        
    except Exception as e:
        logger.error(f"Error creating test user: {str(e)}")
        db.session.rollback()
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('index'))

@app.route('/init-sample-data')
def init_sample_data():
    """Initialize sample products for testing"""
    try:
        # Create sample categories if they don't exist
        categories_data = [
            {'name': 'Indoor Plants', 'slug': 'indoor-plants'},
            {'name': 'Outdoor Plants', 'slug': 'outdoor-plants'},
            {'name': 'Seeds', 'slug': 'seeds'},
            {'name': 'Garden Tools', 'slug': 'garden-tools'},
            {'name': 'Fertilizers', 'slug': 'fertilizers'}
        ]
        
        for cat_data in categories_data:
            if not Category.query.filter_by(slug=cat_data['slug']).first():
                category = Category(
                    name=cat_data['name'],
                    slug=cat_data['slug'],
                    description=f"High quality {cat_data['name'].lower()} for your garden",
                    is_active=True
                )
                db.session.add(category)
        
        db.session.commit()
        
        # Create sample products
        indoor_cat = Category.query.filter_by(slug='indoor-plants').first()
        if indoor_cat and Product.query.count() < 10:
            products_data = [
                {'name': 'Snake Plant', 'price': 299, 'category_id': indoor_cat.id},
                {'name': 'Monstera Deliciosa', 'price': 599, 'category_id': indoor_cat.id},
                {'name': 'Peace Lily', 'price': 399, 'category_id': indoor_cat.id},
                {'name': 'Rubber Plant', 'price': 449, 'category_id': indoor_cat.id},
                {'name': 'Spider Plant', 'price': 199, 'category_id': indoor_cat.id},
                {'name': 'Aloe Vera', 'price': 149, 'category_id': indoor_cat.id},
                {'name': 'Pothos', 'price': 179, 'category_id': indoor_cat.id},
                {'name': 'ZZ Plant', 'price': 349, 'category_id': indoor_cat.id}
            ]
            
            for prod_data in products_data:
                product = Product(
                    name=prod_data['name'],
                    slug=prod_data['name'].lower().replace(' ', '-'),
                    description=f"Beautiful {prod_data['name']} perfect for your home",
                    price=prod_data['price'],
                    original_price=prod_data['price'] + 50,
                    category_id=prod_data['category_id'],
                    status='active',
                    stock_quantity=50,
                    is_featured=True,
                    care_level='easy',
                    light_requirement='medium'
                )
                db.session.add(product)
        
        db.session.commit()
        return jsonify({'success': True, 'message': 'Sample data initialized successfully'})
        
    except Exception as e:
        logger.error(f"Error initializing sample data: {str(e)}")
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/init-shop-products')
def init_shop_products():
    """Initialize the 60 shop products from shop.html"""
    try:
        # Check if products already exist
        if Product.query.count() >= 50:
            return "Products already initialized!"
        
        # Create categories
        smart_nursery = Category.query.filter_by(slug='smart-nursery').first()
        if not smart_nursery:
            smart_nursery = Category(
                name='Smart Nursery',
                slug='smart-nursery',
                description='Smart gardening solutions and plants',
                is_active=True
            )
            db.session.add(smart_nursery)
        
        agri_store = Category.query.filter_by(slug='agri-store').first()
        if not agri_store:
            agri_store = Category(
                name='Agri Store',
                slug='agri-store',
                description='Professional agricultural equipment and supplies',
                is_active=True
            )
            db.session.add(agri_store)
        
        db.session.commit()
        
        # Smart Nursery products (30)
        smart_products = [
            {'name': 'Smart Monstera Deliciosa', 'price': 899, 'img': 'https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=400'},
            {'name': 'Air-Purifying Snake Plant', 'price': 599, 'img': 'https://images.unsplash.com/photo-1578662996442-48f60103fc96?w=400'},
            {'name': 'Rubber Plant with Sensors', 'price': 799, 'img': 'https://images.unsplash.com/photo-1581595220892-b0739db3ba8c?w=400'},
            {'name': 'Smart Peace Lily', 'price': 649, 'img': 'https://images.unsplash.com/photo-1607863180900-8d4f7d80c2e5?w=400'},
            {'name': 'Fiddle Leaf Fig Smart Pot', 'price': 1299, 'img': 'https://images.unsplash.com/photo-1520412099551-62b6bafeb28c?w=400'},
            {'name': 'Spider Plant Hanging System', 'price': 449, 'img': 'https://images.unsplash.com/photo-1586093648499-8c92d8f2b4d0?w=400'},
            {'name': 'Smart Pothos with LED', 'price': 549, 'img': 'https://images.unsplash.com/photo-1518531933037-91b2f5f229cc?w=400'},
            {'name': 'ZZ Plant Auto-Watering', 'price': 699, 'img': 'https://images.unsplash.com/photo-1509423350716-97f2360af2e4?w=400'},
            {'name': 'Smart Aloe Vera Kit', 'price': 399, 'img': 'https://images.unsplash.com/photo-1542601098-3adb3b17094e?w=400'},
            {'name': 'Philodendron with IoT Hub', 'price': 749, 'img': 'https://images.unsplash.com/photo-1505664194779-8beaceb93744?w=400'},
            {'name': 'Smart Boston Fern', 'price': 579, 'img': 'https://images.unsplash.com/photo-1523264842119-5c1a4fea6e06?w=400'},
            {'name': 'Bird of Paradise Smart Pot', 'price': 1099, 'img': 'https://images.unsplash.com/photo-1516084926999-d4b6c8a8ded8?w=400'},
            {'name': 'Smart Jade Plant', 'price': 429, 'img': 'https://images.unsplash.com/photo-1518336864490-40c4b27c7b0a?w=400'},
            {'name': 'English Ivy with Sensors', 'price': 369, 'img': 'https://images.unsplash.com/photo-1525908504775-62b8b3312157?w=400'},
            {'name': 'Smart Dracaena', 'price': 649, 'img': 'https://images.unsplash.com/photo-1522444195799-478538b28823?w=400'},
            {'name': 'Bamboo Palm IoT', 'price': 799, 'img': 'https://images.unsplash.com/photo-1602140617040-0c07e5066719?w=400'},
            {'name': 'Smart Calathea', 'price': 689, 'img': 'https://images.unsplash.com/photo-1518669544253-9b8c1073c7b7?w=400'},
            {'name': 'Areca Palm with AI', 'price': 849, 'img': 'https://images.unsplash.com/photo-1610735560706-bc6c20e6ef33?w=400'},
            {'name': 'Smart Christmas Cactus', 'price': 329, 'img': 'https://images.unsplash.com/photo-1587849061332-6ac7e4e2e7d5?w=400'},
            {'name': 'Yucca Plant Smart System', 'price': 729, 'img': 'https://images.unsplash.com/photo-1585756768311-97d1b46b5d4f?w=400'},
            {'name': 'Smart Swiss Cheese Plant', 'price': 899, 'img': 'https://images.unsplash.com/photo-1503023345310-bd7c1de61c7d?w=400'},
            {'name': 'Prayer Plant with Automation', 'price': 549, 'img': 'https://images.unsplash.com/photo-1567225557594-88d73e55f2cb?w=400'},
            {'name': 'Smart Chinese Evergreen', 'price': 479, 'img': 'https://images.unsplash.com/photo-1545163019-5ad1a4b3d38a?w=400'},
            {'name': 'Parlor Palm IoT Kit', 'price': 619, 'img': 'https://images.unsplash.com/photo-1559827260-dc66d52bef19?w=400'},
            {'name': 'Smart Croton Plant', 'price': 589, 'img': 'https://images.unsplash.com/photo-1611147504291-89ed46a8dbc3?w=400'},
            {'name': 'Schefflera with Sensors', 'price': 699, 'img': 'https://images.unsplash.com/photo-1500375592092-40eb2168fd21?w=400'},
            {'name': 'Smart Norfolk Pine', 'price': 829, 'img': 'https://images.unsplash.com/photo-1483213097419-365e22f0f258?w=400'},
            {'name': 'Dieffenbachia Smart Pot', 'price': 529, 'img': 'https://images.unsplash.com/photo-1493090749974-b0c7dc4ac237?w=400'},
            {'name': 'Smart Asparagus Fern', 'price': 389, 'img': 'https://images.unsplash.com/photo-1516543212588-ed045b88d78c?w=400'},
            {'name': 'Ponytail Palm IoT System', 'price': 749, 'img': 'https://images.unsplash.com/photo-1572688484438-313a6e50c333?w=400'}
        ]
        
        # Agri Store products (30)
        agri_products = [
            {'name': 'Smart Irrigation Controller', 'price': 2499, 'img': 'https://images.unsplash.com/photo-1416879595882-3373a0480b5b?w=400'},
            {'name': 'Soil Moisture Sensor Kit', 'price': 899, 'img': 'https://images.unsplash.com/photo-1464226184884-fa280b87c399?w=400'},
            {'name': 'Weather Monitoring Station', 'price': 3499, 'img': 'https://images.unsplash.com/photo-1530587191325-3db32d826c18?w=400'},
            {'name': 'Automated Drip System', 'price': 1899, 'img': 'https://images.unsplash.com/photo-1584464491033-06628f3a6b7b?w=400'},
            {'name': 'pH Level Monitor', 'price': 1299, 'img': 'https://images.unsplash.com/photo-1526045431048-f857369baa09?w=400'},
            {'name': 'Smart Greenhouse Kit', 'price': 4999, 'img': 'https://images.unsplash.com/photo-1416879595882-3373a0480b5b?w=400'},
            {'name': 'Nutrient Solution Auto-Mixer', 'price': 2199, 'img': 'https://images.unsplash.com/photo-1574323347407-f5e1ad6d020b?w=400'},
            {'name': 'Climate Control System', 'price': 3899, 'img': 'https://images.unsplash.com/photo-1543525238-54e3d131c18d?w=400'},
            {'name': 'Smart Fertilizer Dispenser', 'price': 1699, 'img': 'https://images.unsplash.com/photo-1623003963136-a3e302bc2c86?w=400'},
            {'name': 'Hydroponic Growing Tower', 'price': 2799, 'img': 'https://images.unsplash.com/photo-1542601906990-b4d3fb778b09?w=400'},
            {'name': 'LED Grow Light Panel', 'price': 1399, 'img': 'https://images.unsplash.com/photo-1565352285032-2825ec9d0b32?w=400'},
            {'name': 'Smart Composting Unit', 'price': 2299, 'img': 'https://images.unsplash.com/photo-1585438166771-5a6bb18c5a13?w=400'},
            {'name': 'Water Quality Tester', 'price': 799, 'img': 'https://images.unsplash.com/photo-1576086213369-97a306d36557?w=400'},
            {'name': 'Precision Seeding Machine', 'price': 5999, 'img': 'https://images.unsplash.com/photo-1625246333195-78d9c38ad449?w=400'},
            {'name': 'Smart Pruning Shears', 'price': 599, 'img': 'https://images.unsplash.com/photo-1617467072830-91a3cc938e7a?w=400'},
            {'name': 'Automated Plant Mover', 'price': 3299, 'img': 'https://images.unsplash.com/photo-1416879595882-3373a0480b5b?w=400'},
            {'name': 'Smart Pesticide Sprayer', 'price': 1999, 'img': 'https://images.unsplash.com/photo-1594736797933-d0e501ba2fe6?w=400'},
            {'name': 'Root Development Monitor', 'price': 1199, 'img': 'https://images.unsplash.com/photo-1609267872449-dd63a4afe9ab?w=400'},
            {'name': 'Smart Mulching System', 'price': 2599, 'img': 'https://images.unsplash.com/photo-1523964516115-8ddf8b915c6f?w=400'},
            {'name': 'Automated Harvest Robot', 'price': 8999, 'img': 'https://images.unsplash.com/photo-1621905252507-b35492cc74b4?w=400'},
            {'name': 'Smart Pollination Device', 'price': 1499, 'img': 'https://images.unsplash.com/photo-1542561621-e1c0f3c8b57a?w=400'},
            {'name': 'Growth Tracking Camera', 'price': 2099, 'img': 'https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=400'},
            {'name': 'Smart Ventilation System', 'price': 2899, 'img': 'https://images.unsplash.com/photo-1584464491033-06628f3a6b7b?w=400'},
            {'name': 'Automated Weed Detector', 'price': 3799, 'img': 'https://images.unsplash.com/photo-1594736797933-d0e501ba2fe6?w=400'},
            {'name': 'Smart Leaf Area Meter', 'price': 1099, 'img': 'https://images.unsplash.com/photo-1416879595882-3373a0480b5b?w=400'},
            {'name': 'Precision Watering Wand', 'price': 699, 'img': 'https://images.unsplash.com/photo-1607527941482-5dc7b94da02e?w=400'},
            {'name': 'Smart Seed Germination Box', 'price': 1299, 'img': 'https://images.unsplash.com/photo-1603348077141-6c13f84b4ad9?w=400'},
            {'name': 'Automated Transplanter', 'price': 4599, 'img': 'https://images.unsplash.com/photo-1621905252507-b35492cc74b4?w=400'},
            {'name': 'Smart Plant Health Scanner', 'price': 1799, 'img': 'https://images.unsplash.com/photo-1609267872449-dd63a4afe9ab?w=400'},
            {'name': 'IoT Crop Monitoring Hub', 'price': 3999, 'img': 'https://images.unsplash.com/photo-1574323347407-f5e1ad6d020b?w=400'}
        ]
        
        # Add Smart Nursery products
        for i, prod in enumerate(smart_products, 1):
            product = Product(
                name=prod['name'],
                slug=prod['name'].lower().replace(' ', '-').replace(',', ''),
                description=f"Professional grade {prod['name']} with smart monitoring and automation features.",
                price=prod['price'],
                original_price=prod['price'] + 100,
                category_id=smart_nursery.id,
                status='active',
                stock_quantity=20,
                is_featured=(i <= 6),
                care_level='easy',
                light_requirement='medium',
                image_url=prod['img']
            )
            db.session.add(product)
        
        # Add Agri Store products
        for i, prod in enumerate(agri_products, 1):
            product = Product(
                name=prod['name'],
                slug=prod['name'].lower().replace(' ', '-').replace(',', ''),
                description=f"Advanced agricultural equipment - {prod['name']} for professional farming and gardening applications.",
                price=prod['price'],
                original_price=prod['price'] + 200,
                category_id=agri_store.id,
                status='active',
                stock_quantity=15,
                is_featured=(i <= 6),
                care_level='professional',
                light_requirement='not_applicable',
                image_url=prod['img']
            )
            db.session.add(product)
        
        db.session.commit()
        
        return f"Successfully initialized {len(smart_products)} Smart Nursery products and {len(agri_products)} Agri Store products!"
        
    except Exception as e:
        logger.error(f"Error initializing shop products: {str(e)}")
        db.session.rollback()
        return f'Error: {str(e)}'

@app.route('/debug-cart')
def debug_cart():
    """Debug cart functionality - shows current cart items"""
    if not current_user.is_authenticated:
        return "Please login first: <a href='/create-test-user'>Auto Login</a>"
    
    cart_items = CartItem.query.filter_by(user_id=current_user.id).all()
    products = Product.query.all()
    
    debug_info = f"""
    <h2>Cart Debug Information</h2>
    <p><strong>User:</strong> {current_user.username} (ID: {current_user.id})</p>
    <p><strong>Total Products in DB:</strong> {len(products)}</p>
    <p><strong>Cart Items Count:</strong> {len(cart_items)}</p>
    
    <h3>Products in Database:</h3>
    <ul>
    """
    
    for product in products:
        debug_info += f"<li>ID: {product.id} - {product.name} - ₹{product.price}</li>"
    
    debug_info += """
    </ul>
    
    <h3>Items in Cart:</h3>
    <ul>
    """
    
    for item in cart_items:
        debug_info += f"<li>Cart ID: {item.id} - Product: {item.product.name if item.product else 'None'} - Qty: {item.quantity}</li>"
    
    debug_info += f"""
    </ul>
    
    <h3>Quick Actions:</h3>
    <a href="/cart">View Cart Page</a> | 
    <a href="/smart-farming">Smart Farming Page</a> | 
    <a href="/init-sample-data">Initialize Sample Data</a>
    
    <script>
    function testAddToCart() {{
        fetch('/api/cart/add', {{
            method: 'POST',
            headers: {{'Content-Type': 'application/json'}},
            body: JSON.stringify({{product_id: 1, quantity: 1}})
        }})
        .then(response => response.json())
        .then(data => {{
            alert('Result: ' + JSON.stringify(data));
            location.reload();
        }});
    }}
    </script>
    
    <button onclick="testAddToCart()">Test Add Product 1 to Cart</button>
    """
    
    return debug_info

@app.route('/api/newsletter/subscribe', methods=['POST'])
def api_newsletter_subscribe():
    """Subscribe to newsletter"""
    try:
        data = request.get_json()
        email = data.get('email')
        
        if not email:
            return jsonify({
                'success': False,
                'message': 'Email is required'
            }), 400
        
        # Check if already subscribed
        existing = Newsletter.query.filter_by(email=email).first()
        if existing:
            if existing.is_active:
                return jsonify({
                    'success': False,
                    'message': 'Email already subscribed'
                }), 400
            else:
                existing.is_active = True
                existing.subscribed_at = datetime.datetime.utcnow()
        else:
            newsletter = Newsletter(email=email)
            db.session.add(newsletter)
        
        db.session.commit()
        
        # Send welcome email
        try:
            send_welcome_email(email)
        except Exception as e:
            logger.error(f"Failed to send welcome email: {str(e)}")
        
        return jsonify({
            'success': True,
            'message': 'Successfully subscribed to newsletter'
        })
        
    except Exception as e:
        logger.error(f"API Error - Newsletter subscribe: {str(e)}")
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': 'Subscription failed'
        }), 500

@app.route('/api/cart/update', methods=['POST'])
@login_required
def api_cart_update():
    """Update cart item quantity"""
    try:
        data = request.get_json()
        item_id = data.get('item_id')
        quantity = data.get('quantity', 1)
        
        if not item_id:
            return jsonify({
                'success': False,
                'message': 'Item ID is required'
            }), 400
            
        if quantity < 1:
            return jsonify({
                'success': False,
                'message': 'Quantity must be at least 1'
            }), 400
        
        cart_item = CartItem.query.filter_by(
            id=item_id, 
            user_id=current_user.id
        ).first()
        
        if not cart_item:
            return jsonify({
                'success': False,
                'message': 'Cart item not found'
            }), 404
        
        cart_item.quantity = quantity
        cart_item.updated_at = datetime.datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Cart updated successfully',
            'subtotal': cart_item.subtotal
        })
        
    except Exception as e:
        logger.error(f"API Error - Update cart: {str(e)}")
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': 'Failed to update cart'
        }), 500

@app.route('/api/cart/remove', methods=['POST'])
@login_required
def api_cart_remove():
    """Remove item from cart"""
    try:
        data = request.get_json()
        item_id = data.get('item_id')
        
        if not item_id:
            return jsonify({
                'success': False,
                'message': 'Item ID is required'
            }), 400
        
        cart_item = CartItem.query.filter_by(
            id=item_id, 
            user_id=current_user.id
        ).first()
        
        if not cart_item:
            return jsonify({
                'success': False,
                'message': 'Cart item not found'
            }), 404
        
        db.session.delete(cart_item)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Item removed from cart'
        })
        
    except Exception as e:
        logger.error(f"API Error - Remove from cart: {str(e)}")
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': 'Failed to remove item'
        }), 500

@app.route('/api/cart/clear', methods=['POST'])
@login_required
def api_cart_clear():
    """Clear all items from cart"""
    try:
        CartItem.query.filter_by(user_id=current_user.id).delete()
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Cart cleared successfully'
        })
        
    except Exception as e:
        logger.error(f"API Error - Clear cart: {str(e)}")
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': 'Failed to clear cart'
        }), 500

@app.route('/api/wishlist/clear', methods=['POST'])
@login_required
def api_wishlist_clear():
    """Clear all items from wishlist"""
    try:
        WishlistItem.query.filter_by(user_id=current_user.id).delete()
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Wishlist cleared successfully'
        })
        
    except Exception as e:
        logger.error(f"API Error - Clear wishlist: {str(e)}")
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': 'Failed to clear wishlist'
        }), 500

@app.route('/smart-farming')
@app.route('/agricultural')
@app.route('/agricultural-products')
def smart_farming():
    """Agricultural Products page with chemicals, pesticides, and farming supplies"""
    try:
        # Get agricultural chemical products
        agri_products = Product.query.filter(
            Product.category.has(Category.name.contains('Seeds') | 
                                 Category.name.contains('Fertilizer') |
                                 Category.name.contains('Tools') |
                                 Category.name.contains('Equipment') |
                                 Category.name.contains('Pesticides') |
                                 Category.name.contains('Herbicides')),
            Product.status == 'active'
        ).limit(50).all()
        
        return render_template('agricultural.html', 
                             agri_products=agri_products)
    except Exception as e:
        logger.error(f"Error loading agricultural page: {str(e)}")
        return render_template('agricultural.html', 
                             agri_products=[])

@app.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    """Handle checkout process and redirect to thanks page"""
    if request.method == 'POST':
        try:
            import random
            import string
            order_number = ''.join(random.choices(string.digits, k=8))
            
            cart_items_data = []
            subtotal = 0
            
            # 1. First, check if JSON payload was sent from frontend (LocalStorage or Dynamic Cart)
            if request.is_json:
                data = request.get_json()
                frontend_items = data.get('cart_items', [])
                
                if frontend_items:
                    for item in frontend_items:
                        qty = int(item.get('quantity', 1))
                        price = float(item.get('price', 0))
                        product_id = item.get('id')
                        name = item.get('name', 'Unknown Product')
                        
                        subtotal += price * qty
                        
                        # Find the actual product in DB to ensure integrity and get SKU
                        product = None
                        if product_id and str(product_id).lower() != 'undefined':
                            product = Product.query.get(product_id)
                        if not product:
                            product = Product.query.filter_by(name=name).first()
                            
                        actual_sku = product.sku if (product and product.sku) else 'N/A'
                        actual_product_id = product.id if product else 1 # fallback
                        
                        cart_items_data.append({
                            'product_id': actual_product_id,
                            'quantity': qty,
                            'unit_price': price,
                            'total_price': price * qty,
                            'product_name': name,
                            'product_sku': actual_sku
                        })
            
            # 2. If no JSON items, fallback to database cart (Server Cart)
            if not cart_items_data:
                db_cart_items = CartItem.query.filter_by(user_id=current_user.id).all()
                
                if not db_cart_items:
                    if request.is_json:
                        return jsonify({'success': False, 'message': 'Your cart is empty', 'redirect': url_for('cart')})
                    flash('Your cart is empty', 'error')
                    return redirect(url_for('cart'))
                    
                for item in db_cart_items:
                    if item.product:
                        qty = item.quantity
                        price = item.product.price
                        subtotal += price * qty
                        cart_items_data.append({
                            'product_id': item.product.id,
                            'quantity': qty,
                            'unit_price': price,
                            'total_price': price * qty,
                            'product_name': item.product.name,
                            'product_sku': item.product.sku if item.product.sku else 'N/A'
                        })
                        
            # 3. Create the Order record
            new_order = Order(
                order_number=order_number,
                user_id=current_user.id,
                subtotal=subtotal,
                total_amount=subtotal, 
                status='confirmed',
                payment_status='paid'
            )
            db.session.add(new_order)
            db.session.flush() # Flushes to generate the new_order.id
            
            # 4. Create Order Items
            for item_data in cart_items_data:
                order_item = OrderItem(
                    order_id=new_order.id,
                    product_id=item_data['product_id'],
                    quantity=item_data['quantity'],
                    unit_price=item_data['unit_price'],
                    total_price=item_data['total_price'],
                    product_name=item_data['product_name'],
                    product_sku=item_data['product_sku']
                )
                db.session.add(order_item)
            
            # 5. Clear the user's database cart just in case
            CartItem.query.filter_by(user_id=current_user.id).delete()
            
            # 6. Commit everything to the database
            db.session.commit()
            
            # Return JSON response if requested via Fetch API
            if request.is_json:
                return jsonify({'success': True, 'redirect': url_for('thanks', order=order_number)})
                
            return redirect(url_for('thanks', order=order_number))
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"Checkout error: {str(e)}")
            if request.is_json:
                return jsonify({'success': False, 'message': 'An error occurred during checkout', 'redirect': url_for('cart')})
            flash('An error occurred during checkout. Please try again.', 'error')
            return redirect(url_for('cart'))
            
    return redirect(url_for('thanks'))

@app.route('/thanks')
def thanks():
    """Thank you page after successful order"""
    order_number = request.args.get('order', '12345678')
    return render_template('thanks.html', order_number=order_number)

@app.route('/export-order/<order_number>')
@login_required
def export_order(order_number):
    """Export order details to an Excel file matching the requested format"""
    try:
        # Fetch the order from the database
        order = Order.query.filter_by(order_number=order_number, user_id=current_user.id).first()
        
        if not order:
            flash('Order not found or you do not have permission to view it.', 'error')
            return redirect(url_for('index'))
            
        # Prepare data for the Excel DataFrame
        data = []
        for item in order.items:
            data.append({
                'Order Number': order.order_number,
                'Order Date': order.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                'User Account': f"{current_user.first_name} {current_user.last_name} ({current_user.email})",
                'Product ID': item.product_sku if item.product_sku else 'N/A',
                'Product Name': item.product_name,
                'Quantity': item.quantity,
                'Unit Price': item.unit_price,
                'Total Price': item.total_price
            })
            
        df = pd.DataFrame(data)
        
        # Create and append the Grand Total row
        grand_total_row = pd.DataFrame([{
            'Order Number': 'GRAND TOTAL',
            'Order Date': '',
            'User Account': '',
            'Product ID': '',
            'Product Name': '',
            'Quantity': '',
            'Unit Price': '',
            'Total Price': order.total_amount
        }])
        
        df = pd.concat([df, grand_total_row], ignore_index=True)
        
        # Write to a BytesIO stream instead of a physical file
        output = BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            sheet_name = f'Order_{order_number}'
            df.to_excel(writer, index=False, sheet_name=sheet_name)
            
            # Adjust column widths for better readability
            worksheet = writer.sheets[sheet_name]
            for idx, col in enumerate(df.columns):
                max_len = max(df[col].astype(str).map(len).max(), len(col)) + 2
                worksheet.column_dimensions[chr(65 + idx)].width = max_len
        
        output.seek(0)
        
        return send_file(
            output,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name=f'Order_Report_GM{order_number}.xlsx'
        )
        
    except Exception as e:
        logger.error(f"Error exporting order: {str(e)}")
        flash('Failed to generate order report.', 'error')
        return redirect(url_for('thanks', order=order_number))


@app.route('/services')
def services():
    """Services page"""
    try:
        services = Service.query.filter_by(is_active=True).order_by(Service.featured.desc()).all()
        return render_template('services.html', services=services)
    except Exception as e:
        logger.error(f"Error loading services: {str(e)}")
        return render_template('services.html', services=[])

@app.route('/service/<slug>')
def service_detail(slug):
    """Service detail page"""
    service = Service.query.filter_by(slug=slug, is_active=True).first_or_404()
    return render_template('service_detail.html', service=service)

@app.route('/blogs')
def blogs():
    """Blog listing page"""
    page = request.args.get('page', 1, type=int)
    category = request.args.get('category', '').strip()
    search = request.args.get('search', '').strip()
    tag = request.args.get('tag', '').strip()
    sort = request.args.get('sort', 'latest')

    # Base query: only published blogs
    query = Blog.query.filter_by(status='published')

    # Search across title/excerpt/content when provided
    if search:
        query = query.filter(
            (Blog.title.contains(search)) |
            (Blog.excerpt.contains(search)) |
            (Blog.content.contains(search))
        )

    # Filter by category or tag
    if category:
        query = query.filter_by(category=category)

    if tag:
        query = query.filter(Blog.tags.contains(tag))

    # Sorting
    if sort == 'latest':
        order = Blog.published_at.desc()
    elif sort == 'oldest':
        order = Blog.published_at.asc()
    elif sort == 'popular':
        order = Blog.views.desc()
    elif sort == 'alphabetical':
        order = Blog.title.asc()
    else:
        order = Blog.published_at.desc()

    blogs = query.order_by(order).paginate(page=page, per_page=9, error_out=False)

    # Build categories list
    categories_query = db.session.query(Blog.category).filter(Blog.category.isnot(None)).distinct().all()
    categories = [c[0] for c in categories_query]

    featured_blogs = Blog.query.filter_by(status='published', featured=True).limit(3).all()

    # Seed demo posts if DB is empty (useful for local/dev)
    try:
        total_blogs = Blog.query.count()
        if total_blogs == 0:
            now = datetime.datetime.utcnow()
            sample = [
                Blog(
                    title='Top 10 Indoor Plants for Beginners',
                    slug='top-10-indoor-plants',
                    excerpt='A curated list of easy-care indoor plants to brighten your home.',
                    content='Long form content about indoor plants...',
                    featured_image='/static/images/blogs/indoor.svg',
                    author='Grow Mart Team',
                    tags='indoor-plants,plant-care,beginner',
                    category='indoor',
                    status='published',
                    featured=True,
                    views=123,
                    published_at=now - datetime.timedelta(days=7)
                ),
                Blog(
                    title='Seasonal Care: Preparing Your Garden for Winter',
                    slug='seasonal-care-winter',
                    excerpt='Essential steps to protect your plants during cold months.',
                    content='Long form content about seasonal care...',
                    featured_image='/static/images/blogs/seasonal-care.svg',
                    author='Horticulture Team',
                    tags='seasonal-care,pruning,maintenance',
                    category='seasonal-care',
                    status='published',
                    featured=False,
                    views=87,
                    published_at=now - datetime.timedelta(days=30)
                ),
                Blog(
                    title='How to Deal with Common Pests',
                    slug='deal-with-pests',
                    excerpt='Identify and treat common pests affecting houseplants.',
                    content='Long form content about pest control...',
                    featured_image='/static/images/blogs/pest-control.svg',
                    author='Plant Doctor',
                    tags='pest-control,plant-doctor',
                    category='pest-control',
                    status='published',
                    featured=False,
                    views=45,
                    published_at=now - datetime.timedelta(days=14)
                )
            ]
            for b in sample:
                db.session.add(b)
            db.session.commit()
            # Rebuild values after seeding
            featured_blogs = Blog.query.filter_by(status='published', featured=True).limit(3).all()
            blogs = query.order_by(order).paginate(page=page, per_page=9, error_out=False)
            categories_query = db.session.query(Blog.category).filter(Blog.category.isnot(None)).distinct().all()
            categories = [c[0] for c in categories_query]
    except Exception as e:
        logger.warning(f"Blog seeding skipped or failed: {e}")

    return render_template('blogs.html', 
                         blogs=blogs,
                         categories=categories,
                         current_category=category,
                         featured_blogs=featured_blogs)

@app.route('/blog/<slug>')
def blog_detail(slug):
    """Blog detail page"""
    blog = Blog.query.filter_by(slug=slug, status='published').first_or_404()
    
    # Increment view count
    blog.views += 1
    db.session.commit()
    
    # Get related blogs
    related_blogs = Blog.query.filter(
        Blog.category == blog.category,
        Blog.id != blog.id,
        Blog.status == 'published'
    ).limit(3).all()
    
    return render_template('blog_detail.html', 
                         blog=blog,
                         related_blogs=related_blogs)

@app.route('/about')
def about():
    """About page"""
    return render_template('about.html')

@app.route('/contact')
def contact():
    """Contact page"""
    return render_template('contact.html')

@app.route('/contact', methods=['POST'])
def contact_submit():
    """Handle contact form submission"""
    try:
        name = request.form.get('name')
        email = request.form.get('email')
        phone = request.form.get('phone')
        subject = request.form.get('subject')
        message = request.form.get('message')
        
        # Here you could save to database or send email
        # For now, we'll just flash a success message
        
        flash('Thank you for your message! We will get back to you soon.', 'success')
        return redirect(url_for('contact'))
        
    except Exception as e:
        logger.error(f"Contact form error: {str(e)}")
        flash('There was an error sending your message. Please try again.', 'error')
        return redirect(url_for('contact'))

# Cart and Wishlist Routes
@app.route('/cart')
def cart():
    """Shopping cart page"""
    try:
        cart_items = []
        total = 0
        
        if current_user.is_authenticated:
            # Get cart items from database with proper joins
            cart_items_db = db.session.query(CartItem).join(Product).filter(
                CartItem.user_id == current_user.id,
                Product.status == 'active'
            ).all()
            
            cart_items = []
            for item in cart_items_db:
                if item.product:
                    cart_item_data = {
                        'id': item.id,
                        'product': item.product,
                        'quantity': item.quantity,
                        'subtotal': item.product.price * item.quantity
                    }
                    cart_items.append(cart_item_data)
                    total += cart_item_data['subtotal']
        
        return render_template('cart.html', 
                             cart_items=cart_items,
                             total=total)
    except Exception as e:
        logger.error(f"Cart page error: {str(e)}")
        return render_template('cart.html', cart_items=[], total=0)

@app.route('/wishlist')
def wishlist():
    """Wishlist page"""
    try:
        wishlist_items = []
        
        if current_user.is_authenticated:
            # Get wishlist items from database
            wishlist_items_db = WishlistItem.query.filter_by(user_id=current_user.id).all()
            wishlist_items = [{
                'id': item.id,
                'product': item.product,
                'added_date': item.created_at
            } for item in wishlist_items_db if item.product]
        
        return render_template('wishlist.html', 
                             wishlist_items=wishlist_items)
    except Exception as e:
        logger.error(f"Wishlist page error: {str(e)}")
        return render_template('wishlist.html', wishlist_items=[])

# Wishlist API Routes
@app.route('/api/wishlist/add', methods=['POST'])
def api_add_to_wishlist():
    """Add item to wishlist"""
    try:
        data = request.get_json()
        product_id = data.get('product_id')
        
        if not product_id:
            return jsonify({
                'success': False,
                'message': 'Product ID required'
            }), 400
        
        if not current_user.is_authenticated:
            return jsonify({
                'success': False,
                'message': 'Please login to add to wishlist',
                'requires_login': True
            }), 401
        
        # Check if already in wishlist
        existing = WishlistItem.query.filter_by(
            user_id=current_user.id,
            product_id=product_id
        ).first()
        
        if existing:
            return jsonify({
                'success': False,
                'message': 'Item already in wishlist'
            }), 409
        
        # Add to wishlist
        wishlist_item = WishlistItem(
            user_id=current_user.id,
            product_id=product_id
        )
        db.session.add(wishlist_item)
        db.session.commit()
        
        # Get updated count
        count = WishlistItem.query.filter_by(user_id=current_user.id).count()
        
        return jsonify({
            'success': True,
            'message': 'Added to wishlist',
            'count': count
        })
        
    except Exception as e:
        logger.error(f"Add to wishlist error: {str(e)}")
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': 'Failed to add to wishlist'
        }), 500

@app.route('/api/wishlist/remove', methods=['POST'])
def api_remove_from_wishlist():
    """Remove item from wishlist"""
    try:
        data = request.get_json()
        product_id = data.get('product_id')
        
        if not current_user.is_authenticated:
            return jsonify({
                'success': False,
                'message': 'Login required'
            }), 401
        
        # Find and remove item
        wishlist_item = WishlistItem.query.filter_by(
            user_id=current_user.id,
            product_id=product_id
        ).first()
        
        if wishlist_item:
            db.session.delete(wishlist_item)
            db.session.commit()
            
            # Get updated count
            count = WishlistItem.query.filter_by(user_id=current_user.id).count()
            
            return jsonify({
                'success': True,
                'message': 'Removed from wishlist',
                'count': count
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Item not found in wishlist'
            }), 404
        
    except Exception as e:
        logger.error(f"Remove from wishlist error: {str(e)}")
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': 'Failed to remove from wishlist'
        }), 500

# Authentication Routes
@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page and handler"""
    if request.method == 'POST':
        try:
            username = request.form.get('username')
            password = request.form.get('password')
            
            user = User.query.filter((User.username == username) | (User.email == username)).first()
            
            if user and user.check_password(password):
                login_user(user)
                next_page = request.args.get('next')
                return redirect(next_page or url_for('index'))
            else:
                flash('Invalid username or password', 'error')
                return redirect(url_for('login'))
                
        except Exception as e:
            logger.error(f"Login error: {str(e)}")
            flash('Login failed. Please try again.', 'error')
            return redirect(url_for('login'))
            
    return render_template('auth/login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """Registration page"""
    if request.method == 'POST':
        try:
            first_name = request.form.get('first_name')
            last_name = request.form.get('last_name')
            email = request.form.get('email')
            username = request.form.get('username')
            password = request.form.get('password')
            confirm_password = request.form.get('confirm_password')
            phone = request.form.get('phone')
            
            if password != confirm_password:
                flash('Passwords do not match', 'error')
                return redirect(url_for('register'))
                
            existing_user = User.query.filter((User.username == username) | (User.email == email)).first()
            if existing_user:
                flash('Username or email already exists', 'error')
                return redirect(url_for('register'))
                
            new_user = User(
                username=username,
                email=email,
                first_name=first_name,
                last_name=last_name,
                phone=phone
            )
            new_user.set_password(password)
            
            db.session.add(new_user)
            db.session.commit()
            
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
            
        except Exception as e:
            logger.error(f"Registration error: {str(e)}")
            db.session.rollback()
            flash('An error occurred during registration. Please try again.', 'error')
            return redirect(url_for('register'))
            
    return render_template('auth/register.html')

@app.route('/logout')
@login_required
def logout():
    """Logout user"""
    logout_user()
    flash('You have been logged out successfully.', 'success')
    return redirect(url_for('index'))

# Search Routes
@app.route('/search')
def search():
    """Search page"""
    query = request.args.get('q', '')
    page = request.args.get('page', 1, type=int)
    
    if query:
        # Search in products
        products = Product.query.filter(
            Product.name.contains(query) | 
            Product.description.contains(query) |
            Product.short_description.contains(query)
        ).filter_by(status='active').paginate(
            page=page, per_page=12, error_out=False
        )
    else:
        products = Product.query.filter_by(status='active').paginate(
            page=page, per_page=12, error_out=False
        )
    
    return render_template('search.html', products=products, query=query)

# API Routes
@app.route('/api/search/suggestions')
def api_search_suggestions():
    """Get search suggestions"""
    try:
        query = request.args.get('q', '')
        if len(query) < 2:
            return jsonify({'suggestions': []})
            
        products = Product.query.filter(
            Product.name.contains(query)
        ).filter_by(status='active').limit(5).all()
        
        suggestions = [{
            'name': p.name,
            'type': 'product',
            'url': url_for('product_detail', slug=p.slug)
        } for p in products]
        
        return jsonify({'suggestions': suggestions})
    except Exception as e:
        logger.error(f"Search suggestions error: {str(e)}")
        return jsonify({'suggestions': []})

@app.route('/api/wishlist/count')
def api_wishlist_count():
    """Get wishlist count"""
    try:
        if current_user.is_authenticated:
            count = WishlistItem.query.filter_by(user_id=current_user.id).count()
        else:
            count = 0
        return jsonify({'count': count})
    except Exception as e:
        logger.error(f"Wishlist count error: {str(e)}")
        return jsonify({'count': 0})

@app.route('/api/chatbot/message', methods=['POST'])
def api_chatbot_message():
    """Handle chatbot messages"""
    try:
        data = request.get_json()
        message = data.get('message', '')
        
        # Simple chatbot responses
        responses = {
            'hello': 'Hello! Welcome to Grow Mart. How can I help you today?',
            'help': 'I can help you with plant care, product recommendations, and order assistance.',
            'plants': 'We have a wide variety of indoor and outdoor plants. What type are you looking for?',
            'care': 'Plant care depends on the species. Would you like specific care instructions for a particular plant?',
            'default': 'I\'m here to help! You can ask me about plants, care tips, or our products.'
        }
        
        # Simple keyword matching
        response = responses.get('default')
        message_lower = message.lower()
        
        for keyword, reply in responses.items():
            if keyword in message_lower:
                response = reply
                break
                
        return jsonify({
            'success': True,
            'response': response
        })
        
    except Exception as e:
        logger.error(f"Chatbot error: {str(e)}")
        return jsonify({
            'success': False,
            'response': 'Sorry, I\'m having trouble right now. Please try again later.'
        }), 500

@app.route('/api/cart/count')
def api_cart_count():
    """Get cart items count"""
    try:
        if current_user.is_authenticated:
            count = CartItem.query.filter_by(user_id=current_user.id).count()
        else:
            count = 0
            
        return jsonify({
            'success': True,
            'count': count
        })
    except Exception as e:
        logger.error(f"API Error - Cart count: {str(e)}")
        return jsonify({
            'success': False,
            'count': 0
        })

def send_welcome_email(email):
    """Send welcome email to newsletter subscriber"""
    msg = Message(
        'Welcome to Grow Mart Newsletter! 🌱',
        sender=app.config['MAIL_DEFAULT_SENDER'],
        recipients=[email]
    )
    msg.html = render_template('emails/welcome_newsletter.html', email=email)
    mail.send(msg)

if __name__ == '__main__':
    # Register smart routes blueprint (optional)
    try:
        from api.smart_routes import smart_bp
        app.register_blueprint(smart_bp)
        print("Smart features loaded successfully!")
    except Exception as e:
        print(f"Note: Smart features not available (optional features): {e}")
    
    # Create database tables
    try:
        with app.app_context():
            db.create_all()
            print("Database initialized successfully!")
    except Exception as e:
        print(f"Database initialization error: {e}")
    
    # Run the application
    print("\n" + "="*60)
    print("🌿 Grow Mart - Smart Nursery & Agri Store")
    print("="*60)
    print(f"Server running on: http://127.0.0.1:5000")
    print(f"Network URL: http://0.0.0.0:5000")
    print("Press CTRL+C to quit")
    print("="*60 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)