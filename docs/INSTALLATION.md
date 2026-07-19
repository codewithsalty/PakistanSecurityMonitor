# Installation Guide - Pakistan Security Monitor

This guide provides step-by-step instructions for installing and setting up Pakistan Security Monitor on various platforms.

## 📋 System Requirements

### Minimum Requirements
- **OS**: Windows 10/11, macOS 10.15+, Ubuntu 18.04+
- **Python**: 3.8 or higher
- **RAM**: 4GB minimum, 8GB recommended
- **Storage**: 2GB free space
- **CPU**: Multi-core processor recommended

### Recommended Requirements
- **RAM**: 16GB for optimal performance
- **Storage**: 10GB for model cache and data
- **CPU**: 8+ cores for parallel processing
- **Network**: Stable internet for model downloads

## 🐍 Python Environment Setup

### Option 1: Using Conda (Recommended)

```bash
# Install Miniconda (if not already installed)
# Download from: https://docs.conda.io/en/latest/miniconda.html

# Create new environment
conda create -n pakistan_monitor python=3.9
conda activate pakistan_monitor

# Install base packages
conda install pip git
```

### Option 2: Using Virtual Environment

```bash
# Create virtual environment
python -m venv darkwatch_env

# Activate environment
# Windows:
darkwatch_env\Scripts\activate
# macOS/Linux:
source darkwatch_env/bin/activate
```

## 📦 Installation Methods

### Method 1: Quick Install (Recommended)

```bash
# Clone repository
git clone https://github.com/your-org/dark-watch-ai-v2.git
cd dark-watch-ai-v2

# Install dependencies
pip install -r requirements.txt

# Initialize database
python update_schema_v2.py

# Launch application
streamlit run app/ui.py
```

### Method 2: Development Install

```bash
# Clone with development dependencies
git clone https://github.com/your-org/dark-watch-ai-v2.git
cd dark-watch-ai-v2

# Install in development mode
pip install -e .
pip install -r requirements-dev.txt

# Setup pre-commit hooks
pre-commit install

# Run tests
pytest tests/
```

### Method 3: Docker Install

```bash
# Build Docker image
docker build -t darkwatch:v2.0 .

# Run container
docker run -p 8501:8501 -v $(pwd)/data:/app/data darkwatch:v2.0

# Access at http://localhost:8501
```

## 📋 Dependencies

### Core Dependencies

Create `requirements.txt`:

```txt
# Core Framework
streamlit>=1.28.0
pandas>=1.5.0
numpy>=1.21.0
sqlite3

# Machine Learning
scikit-learn>=1.3.0
transformers>=4.30.0
torch>=2.0.0
sentence-transformers>=2.2.0

# NLP Libraries
spacy>=3.6.0
nltk>=3.8.0
textblob>=0.17.0

# Data Processing
requests>=2.31.0
beautifulsoup4>=4.12.0
# lxml (optional; see Windows notes)
aiohttp>=3.8.0

# Visualization
plotly>=5.15.0
matplotlib>=3.7.0
seaborn>=0.12.0

# Utilities
python-dotenv>=1.0.0
pydantic>=2.0.0
tqdm>=4.65.0
colorama>=0.4.6

# Optional: Advanced Features
telethon>=1.28.0  # Telegram MTProto
praw>=7.7.0       # Reddit API
tweepy>=4.14.0    # Twitter API
mastodon.py>=1.8.0 # Mastodon API
```

### Development Dependencies

Create `requirements-dev.txt`:

```txt
# Testing
pytest>=7.4.0
pytest-cov>=4.1.0
pytest-asyncio>=0.21.0

# Code Quality
black>=23.7.0
flake8>=6.0.0
isort>=5.12.0
mypy>=1.5.0

# Documentation
sphinx>=7.1.0
sphinx-rtd-theme>=1.3.0

# Development Tools
pre-commit>=3.3.0
jupyter>=1.0.0
ipython>=8.14.0
```

## 🔧 Platform-Specific Setup

### Windows Setup

```powershell
# Install Python from Microsoft Store or python.org
# Open PowerShell as Administrator

# Install Git
winget install Git.Git

# Clone and setup
git clone https://github.com/your-org/dark-watch-ai-v2.git
cd dark-watch-ai-v2

# Create virtual environment
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install spaCy models
python -m spacy download en_core_web_sm

# Initialize database
python update_schema_v2.py

# Launch application
streamlit run app/ui.py
```

Note: On Windows, installing lxml from source may require additional system libraries and build tools. If you do not need HTML/XML parsing that strictly depends on lxml, you can skip it. If needed later, you can install lxml after setting up build tools or using a prebuilt wheel.

### macOS Setup

```bash
# Install Homebrew (if not installed)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Python and Git
brew install python git

# Clone and setup
git clone https://github.com/your-org/dark-watch-ai-v2.git
cd dark-watch-ai-v2

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install spaCy models
python -m spacy download en_core_web_sm

# Initialize database
python update_schema_v2.py

# Launch application
streamlit run app/ui.py
```

### Ubuntu/Debian Setup

```bash
# Update system packages
sudo apt update && sudo apt upgrade -y

# Install Python and dependencies
sudo apt install python3 python3-pip python3-venv git build-essential

# Clone and setup
git clone https://github.com/your-org/dark-watch-ai-v2.git
cd dark-watch-ai-v2

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install spaCy models
python -m spacy download en_core_web_sm

# Initialize database
python update_schema_v2.py

# Launch application
streamlit run app/ui.py
```

## 🗄️ Database Setup

### SQLite Database (Default)

```bash
# Initialize database schema
python update_schema_v2.py

# Verify database creation
ls -la dark_watch.db

# Check tables
sqlite3 dark_watch.db ".tables"
```

### PostgreSQL Setup (Optional)

```bash
# Install PostgreSQL
# Ubuntu: sudo apt install postgresql postgresql-contrib
# macOS: brew install postgresql
# Windows: Download from postgresql.org

# Create database
sudo -u postgres createdb darkwatch

# Update connection string in config
export DATABASE_URL="postgresql://user:password@localhost/darkwatch"

# Run migrations
python update_schema_v2.py --database postgresql
```

## 🤖 Model Downloads

### Automatic Download (Recommended)

Models are downloaded automatically on first use:

```python
# First run will download models
from src.fuse.score import HybridFusionScorer
scorer = HybridFusionScorer()  # Downloads models automatically
```

### Manual Download

```bash
# Download spaCy models
python -m spacy download en_core_web_sm
python -m spacy download xx_ent_wiki_sm  # Multilingual

# Download NLTK data
python -c "import nltk; nltk.download('vader_lexicon')"
python -c "import nltk; nltk.download('punkt')"
python -c "import nltk; nltk.download('stopwords')"

# Pre-download Hugging Face models
python -c "
from transformers import AutoTokenizer, AutoModel
AutoTokenizer.from_pretrained('xlm-roberta-base')
AutoModel.from_pretrained('xlm-roberta-base')
"
```

## 🔑 API Configuration

### Environment Variables

Create `.env` file:

```bash
# Database
DATABASE_URL=sqlite:///dark_watch.db

# API Keys (optional)
TWITTER_BEARER_TOKEN=your_twitter_token
REDDIT_CLIENT_ID=your_reddit_id
REDDIT_CLIENT_SECRET=your_reddit_secret
TELEGRAM_BOT_TOKEN=your_telegram_token
TELEGRAM_API_ID=your_telegram_api_id
TELEGRAM_API_HASH=your_telegram_hash

# Model Settings
MODEL_CACHE_DIR=./models
HUGGINGFACE_CACHE_DIR=./cache/huggingface

# Application Settings
STREAMLIT_SERVER_PORT=8501
STREAMLIT_SERVER_ADDRESS=localhost
LOG_LEVEL=INFO
ANONYMIZATION_ENABLED=true
```

### API Key Setup

#### Twitter/X API
1. Visit [developer.twitter.com](https://developer.twitter.com)
2. Create developer account
3. Create new app
4. Copy Bearer Token to `.env`

#### Reddit API
1. Visit [reddit.com/prefs/apps](https://reddit.com/prefs/apps)
2. Create new application
3. Copy Client ID and Secret to `.env`

#### Telegram API
1. Visit [my.telegram.org](https://my.telegram.org)
2. Create new application
3. Copy API ID and Hash to `.env`

## ✅ Verification

### Test Installation

```bash
# Test core functionality
python -c "
from src.fuse.score import HybridFusionScorer
scorer = HybridFusionScorer()
result = scorer.predict('This is a test message')
print(f'Test successful: {result}')
"

# Test database
python -c "
import sqlite3
conn = sqlite3.connect('dark_watch.db')
cursor = conn.cursor()
cursor.execute('SELECT COUNT(*) FROM threat_data')
print(f'Database working: {cursor.fetchone()[0]} records')
conn.close()
"

# Test Streamlit
streamlit hello
```

### Run Test Suite

```bash
# Install test dependencies
pip install pytest pytest-cov

# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html

# Test specific components
pytest tests/test_models.py -v
pytest tests/test_connectors.py -v
```

## 🚀 Launch Application

### Development Mode

```bash
# Launch with debug mode
streamlit run app/ui.py --server.runOnSave true

# Access at http://localhost:8501
```

### Production Mode

```bash
# Launch with production settings
streamlit run app/ui.py \
  --server.port 8501 \
  --server.address 0.0.0.0 \
  --server.headless true \
  --server.enableCORS false
```

### Docker Deployment

```dockerfile
# Dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
RUN python update_schema_v2.py

EXPOSE 8501
CMD ["streamlit", "run", "app/ui.py", "--server.address", "0.0.0.0"]
```

```bash
# Build and run
docker build -t darkwatch:v2.0 .
docker run -p 8501:8501 darkwatch:v2.0
```

## 🔧 Troubleshooting

### Common Issues

#### 1. Model Download Failures
```bash
# Clear cache and retry
rm -rf ~/.cache/huggingface/
rm -rf ~/.cache/torch/
python -c "from src.fuse.score import HybridFusionScorer; HybridFusionScorer()"
```

#### 2. Database Errors
```bash
# Reset database
rm dark_watch.db
python update_schema_v2.py
```

#### 3. Port Already in Use
```bash
# Find process using port 8501
lsof -i :8501  # macOS/Linux
netstat -ano | findstr :8501  # Windows

# Kill process or use different port
streamlit run app/ui.py --server.port 8502
```

#### 4. Memory Issues
```bash
# Reduce model cache size
export TRANSFORMERS_CACHE=./cache/small
export TORCH_HOME=./cache/torch

# Use smaller models
# Edit src/models/m1_xlmr_classifier.py
# Change model to 'distilbert-base-multilingual-cased'
```

### Performance Optimization

```bash
# Enable multiprocessing
export OMP_NUM_THREADS=4
export MKL_NUM_THREADS=4

# Optimize memory usage
export PYTORCH_CUDA_ALLOC_CONF=max_split_size_mb:512

# Use CPU-only mode
export CUDA_VISIBLE_DEVICES=""
```

## 📚 Next Steps

After successful installation:

1. **Read Documentation**: Check [docs/](docs/) for detailed guides
2. **Configure Connectors**: Set up API keys for data sources
3. **Test Models**: Run evaluation suite to verify performance
4. **Customize Settings**: Adjust model weights and thresholds
5. **Deploy**: Set up production environment

## 🆘 Getting Help

- **Documentation**: [docs/README.md](README.md)
- **Issues**: GitHub Issues
- **Community**: GitHub Discussions
- **Email**: support@darkwatch.ai

---

**Installation Complete!** 🎉 Your Pakistan Security Monitor system is ready for use.