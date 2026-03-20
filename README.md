# Grow Mart - Smart Nursery & Agri Store Website

A comprehensive e-commerce platform for plant nurseries with AI-powered plant diagnosis, smart recommendations, and modern web technologies.

## 🌱 Features

### Core E-commerce Features
- **Product Catalog**: Browse plants, seeds, tools, and accessories
- **Smart Search**: AI-powered search with filters and suggestions
- **Shopping Cart & Wishlist**: Full shopping experience
- **User Accounts**: Registration, login, profiles, order history
- **Order Management**: Complete order processing and tracking
- **Payment Integration**: Razorpay and Stripe payment gateways
- **Reviews & Ratings**: Product reviews and ratings system

### Smart Plant Care Features
- **AI Plant Diagnosis**: Upload plant photos for AI-powered health diagnosis
- **Plant Doctor Chatbot**: 24/7 AI assistant for plant care advice
- **Smart Recommendations**: Personalized plant suggestions based on preferences
- **Care Schedules**: Automated watering and care reminders
- **Weather Integration**: Care recommendations based on local weather
- **IoT Monitoring**: Smart sensor integration (coming soon)
- **Expert Consultations**: Video calls with plant specialists

### Modern Web Features
- **Responsive Design**: Works on all devices
- **Dark/Light Themes**: Multiple theme options with accessibility support
- **Progressive Web App**: Mobile app-like experience
- **Fast Performance**: Optimized loading and caching
- **SEO Optimized**: Search engine friendly

## 🚀 Technology Stack

### Frontend
- **HTML5**: Semantic markup with accessibility features
- **CSS3**: Modern styling with Grid, Flexbox, and CSS custom properties
- **JavaScript (ES6+)**: Vanilla JavaScript with modern features
- **Service Workers**: PWA functionality and offline support

### Backend
- **Python 3.11**: Modern Python with type hints
- **Flask**: Lightweight and flexible web framework
- **SQLAlchemy**: Database ORM with MySQL support
- **Redis**: Caching and session storage
- **Celery**: Background task processing

### AI & External Services
- **OpenAI GPT-4**: Plant diagnosis and chatbot
- **OpenWeatherMap**: Weather-based plant care
- **Twilio**: SMS notifications
- **Payment Gateways**: Razorpay and Stripe

### DevOps & Deployment
- **Docker**: Containerization
- **Nginx**: Reverse proxy and static file serving
- **Gunicorn**: WSGI HTTP server
- **MySQL 8.0**: Primary database
- **SSL/TLS**: HTTPS encryption

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.11+
- MySQL 8.0+
- Redis 6.0+
- Node.js 18+ (optional, for development tools)

### Local Development Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/your-username/grow-mart.git
   cd grow-mart
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your actual configuration
   ```

5. **Set up database**
   ```bash
   mysql -u root -p
   CREATE DATABASE grow_mart;
   mysql -u root -p grow_mart < database/schema.sql
   ```

6. **Start Redis**
   ```bash
   redis-server
   ```

7. **Run the application**
   ```bash
   python app.py
   ```

Visit `http://localhost:5000` to see the application.

### Docker Setup

1. **Build and run with Docker Compose**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   docker-compose up --build
   ```

2. **For production with Nginx**
   ```bash
   docker-compose --profile production up --build
   ```

## 📁 Project Structure

```
grow-mart/
├── app.py                      # Main Flask application
├── config.py                   # Configuration settings
├── requirements.txt            # Python dependencies
├── Dockerfile                  # Docker configuration
├── docker-compose.yml         # Docker Compose setup
├── nginx.conf                  # Nginx configuration
├── .env.example               # Environment variables template
├── templates/                  # Jinja2 HTML templates
│   ├── base.html              # Base template
│   ├── index.html             # Homepage
│   ├── shop.html              # Product catalog
│   ├── product-details.html   # Product details
│   ├── smart-farming.html     # AI features page
│   ├── services.html          # Services page
│   ├── about.html             # About page
│   └── contact.html           # Contact page
├── static/                    # Static files
│   ├── css/                   # Stylesheets
│   │   ├── style.css          # Main styles
│   │   ├── themes.css         # Theme system
│   │   ├── home.css           # Homepage styles
│   │   └── smart-features.css # Smart features styles
│   ├── js/                    # JavaScript files
│   │   ├── main.js            # Core functionality
│   │   ├── theme.js           # Theme switching
│   │   ├── home.js            # Homepage features
│   │   ├── chatbot.js         # Chatbot functionality
│   │   └── smart-features.js  # AI features
│   └── images/                # Image assets
├── api/                       # API modules
│   ├── smart_features.py      # AI and smart features
│   └── smart_routes.py        # Smart feature routes
└── database/                  # Database files
    └── schema.sql             # Database schema
```

## 🔧 Configuration

### Environment Variables

Key configuration options:

```bash
# Application
FLASK_ENV=development          # development/production/testing
SECRET_KEY=your-secret-key     # Flask secret key

# Database
DATABASE_URL=mysql+pymysql://user:pass@host/db
REDIS_URL=redis://localhost:6379/0

# AI Services
OPENAI_API_KEY=your-openai-key
WEATHER_API_KEY=your-weather-key

# Payment
RAZORPAY_KEY_ID=your-razorpay-id
RAZORPAY_KEY_SECRET=your-razorpay-secret

# Email
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password
```

### Database Schema

The application uses a comprehensive MySQL schema with tables for:
- Users and authentication
- Products and categories
- Orders and payments
- Reviews and ratings
- Plant diagnosis history
- IoT sensor data
- Services and bookings

## 🤖 AI Features

### Plant Diagnosis
- Upload plant photos for AI analysis
- GPT-4 Vision for plant identification and health assessment
- Treatment recommendations and care advice
- Diagnosis history tracking

### Smart Recommendations
- AI-powered plant suggestions based on user preferences
- Environmental compatibility analysis
- Care level matching
- Product availability integration

### Chatbot
- 24/7 plant care assistant
- Context-aware conversations
- Integration with plant database
- Quick suggestion responses

## 🚀 Deployment

### Production Deployment

1. **Set up production server**
   - Ubuntu 20.04+ or CentOS 8+
   - Docker and Docker Compose
   - SSL certificates

2. **Configure environment**
   ```bash
   cp .env.example .env
   # Set production values
   FLASK_ENV=production
   DATABASE_URL=mysql+pymysql://user:pass@host/db
   ```

3. **Deploy with Docker**
   ```bash
   docker-compose --profile production up -d
   ```

4. **Set up SSL**
   - Place SSL certificates in `./ssl/`
   - Configure domain in `nginx.conf`

### Performance Optimization

- **Caching**: Redis for session and application caching
- **CDN**: Use CloudFront or similar for static assets
- **Database**: Connection pooling and query optimization
- **Monitoring**: Health checks and application monitoring

## 🧪 Testing

Run tests with:
```bash
python -m pytest tests/
```

For coverage:
```bash
python -m pytest --cov=app tests/
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- OpenAI for GPT-4 API
- OpenWeatherMap for weather data
- Flask community for the excellent framework
- All contributors and testers

## 📞 Support

For support and questions:
- Email: support@growmart.com
- Documentation: [Wiki](https://github.com/your-username/grow-mart/wiki)
- Issues: [GitHub Issues](https://github.com/your-username/grow-mart/issues)

---

**Grow Mart** - Nurturing growth with technology 🌱