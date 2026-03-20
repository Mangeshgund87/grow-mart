#!/bin/bash
# Linux/macOS setup script for Grow Mart

echo "🌱 Setting up Grow Mart development environment..."

# Check Python installation
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo "✅ Found $PYTHON_VERSION"
    PYTHON_CMD=python3
elif command -v python &> /dev/null; then
    PYTHON_VERSION=$(python --version)
    echo "✅ Found $PYTHON_VERSION"
    PYTHON_CMD=python
else
    echo "❌ Python not found! Please install Python 3.11+"
    exit 1
fi

# Create virtual environment
echo "📦 Creating virtual environment..."
$PYTHON_CMD -m venv venv

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "⬆️ Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "📋 Installing Python dependencies..."
pip install -r requirements.txt

# Copy environment file
if [ ! -f ".env" ]; then
    echo "📄 Creating .env file..."
    cp .env.example .env
    echo "⚙️ Please edit .env file with your configuration"
fi

# Check MySQL
echo "🗄️ Checking MySQL connection..."
if command -v mysql &> /dev/null; then
    echo "✅ MySQL found. Please ensure it's running and database 'grow_mart' exists"
    echo "   Create database: mysql -u root -p -e 'CREATE DATABASE grow_mart;'"
    echo "   Import schema: mysql -u root -p grow_mart < database/schema.sql"
else
    echo "⚠️ MySQL not found. Please install MySQL 8.0+"
fi

# Check Redis
echo "💾 Checking Redis..."
if command -v redis-cli &> /dev/null; then
    if redis-cli ping > /dev/null 2>&1; then
        echo "✅ Redis is running"
    else
        echo "⚠️ Redis not running. Please start Redis server: redis-server"
    fi
else
    echo "⚠️ Redis not found. Please install Redis"
fi

echo ""
echo "🎉 Setup complete!"
echo "🚀 Run 'python app.py' to start the application"
echo "🌐 Application will be available at http://localhost:5000"
echo ""
echo "📚 Next steps:"
echo "1. Edit .env file with your API keys and database credentials"
echo "2. Set up MySQL database and import schema"
echo "3. Start Redis server"
echo "4. Run the application: python app.py"