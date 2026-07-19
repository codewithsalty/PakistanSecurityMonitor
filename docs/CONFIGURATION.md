# Configuration Guide - Pakistan Security Monitor

This guide covers all configuration options for customizing the Pakistan Security Monitor system to meet your specific requirements.

## 📋 Table of Contents

- [Overview](#overview)
- [Environment Configuration](#environment-configuration)
- [Model Configuration](#model-configuration)
- [Connector Configuration](#connector-configuration)
- [Database Configuration](#database-configuration)
- [Performance Tuning](#performance-tuning)
- [Security Settings](#security-settings)
- [Logging Configuration](#logging-configuration)

## 🔧 Overview

Dark Watch AI v2.0 uses a hierarchical configuration system:

1. **Environment Variables** (`.env` file)
2. **Configuration Files** (`config/`)
3. **Runtime Parameters** (API calls)
4. **Default Values** (fallback)

Configuration priority: Runtime > Config Files > Environment > Defaults

## 🌍 Environment Configuration

### .env File Setup

Create a `.env` file in the project root:

```bash
# =============================================================================
# PAKISTAN SECURITY MONITOR CONFIGURATION
# =============================================================================

# -----------------------------------------------------------------------------
# Database Configuration
# -----------------------------------------------------------------------------
DATABASE_URL=sqlite:///dark_watch.db
# Alternative PostgreSQL: postgresql://user:password@localhost:5432/darkwatch
# Alternative MySQL: mysql://user:password@localhost:3306/darkwatch

DATABASE_POOL_SIZE=10
DATABASE_MAX_OVERFLOW=20
DATABASE_ECHO=false

# -----------------------------------------------------------------------------
# Application Settings
# -----------------------------------------------------------------------------
APP_NAME=Pakistan Security Monitor
APP_VERSION=1.0.0
APP_ENVIRONMENT=development  # development, staging, production
DEBUG_MODE=true
LOG_LEVEL=INFO  # DEBUG, INFO, WARNING, ERROR, CRITICAL

# -----------------------------------------------------------------------------
# Streamlit Configuration
# -----------------------------------------------------------------------------
STREAMLIT_SERVER_PORT=8501
STREAMLIT_SERVER_ADDRESS=localhost
STREAMLIT_SERVER_HEADLESS=false
STREAMLIT_SERVER_RUN_ON_SAVE=true
STREAMLIT_BROWSER_GATHER_USAGE_STATS=false

# -----------------------------------------------------------------------------
# Model Configuration
# -----------------------------------------------------------------------------
MODEL_CACHE_DIR=./models
HUGGINGFACE_CACHE_DIR=./cache/huggingface
TORCH_HOME=./cache/torch
TRANSFORMERS_CACHE=./cache/transformers

# CPU/GPU Settings
CUDA_VISIBLE_DEVICES=""  # Empty for CPU-only, "0" for GPU 0
OMP_NUM_THREADS=4
MKL_NUM_THREADS=4
TOKENIZERS_PARALLELISM=false

# Model Download Settings
HUGGINGFACE_HUB_CACHE=./cache/hub
HF_DATASETS_CACHE=./cache/datasets
TRANSFORMERS_OFFLINE=false

# -----------------------------------------------------------------------------
# Processing Configuration
# -----------------------------------------------------------------------------
DEFAULT_BATCH_SIZE=100
MAX_TEXT_LENGTH=512
ENABLE_PARALLEL_PROCESSING=true
MAX_WORKERS=4

# Anonymization
ANONYMIZATION_ENABLED=true
PRESERVE_STRUCTURE=true
ANONYMIZATION_CACHE_SIZE=10000

# -----------------------------------------------------------------------------
# API Keys and Credentials
# -----------------------------------------------------------------------------

# Twitter/X API
TWITTER_BEARER_TOKEN=your_twitter_bearer_token_here
TWITTER_API_KEY=your_twitter_api_key_here
TWITTER_API_SECRET=your_twitter_api_secret_here
TWITTER_ACCESS_TOKEN=your_twitter_access_token_here
TWITTER_ACCESS_TOKEN_SECRET=your_twitter_access_token_secret_here

# Reddit API
REDDIT_CLIENT_ID=your_reddit_client_id_here
REDDIT_CLIENT_SECRET=your_reddit_client_secret_here
REDDIT_USER_AGENT=DarkWatch/2.0 (by /u/yourusername)

# Telegram API
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
TELEGRAM_API_ID=your_telegram_api_id_here
TELEGRAM_API_HASH=your_telegram_api_hash_here

# Mastodon API
MASTODON_ACCESS_TOKEN=your_mastodon_access_token_here
MASTODON_API_BASE_URL=https://mastodon.social

# News APIs
NEWS_API_KEY=your_news_api_key_here
GDELT_API_KEY=your_gdelt_api_key_here

# -----------------------------------------------------------------------------
# Rate Limiting
# -----------------------------------------------------------------------------
DEFAULT_RATE_LIMIT=1.0  # requests per second
TWITTER_RATE_LIMIT=0.5
REDDIT_RATE_LIMIT=1.0
TELEGRAM_RATE_LIMIT=2.0

# -----------------------------------------------------------------------------
# Security Settings
# -----------------------------------------------------------------------------
SECRET_KEY=your-secret-key-here-change-in-production
ENCRYPTION_KEY=your-encryption-key-here
ENABLE_API_KEY_AUTH=false
API_KEY_HEADER=X-API-Key

# CORS Settings
ENABLE_CORS=true
CORS_ORIGINS=["http://localhost:3000", "http://localhost:8501"]

# -----------------------------------------------------------------------------
# Monitoring and Alerts
# -----------------------------------------------------------------------------
ENABLE_MONITORING=true
METRICS_ENDPOINT=/metrics
HEALTH_CHECK_ENDPOINT=/health

# Alert thresholds
HIGH_RISK_THRESHOLD=0.8
CRITICAL_RISK_THRESHOLD=0.9
ALERT_EMAIL=admin@yourorganization.com

# -----------------------------------------------------------------------------
# Data Retention
# -----------------------------------------------------------------------------
DATA_RETENTION_DAYS=90
CLEANUP_INTERVAL_HOURS=24
ARCHIVE_OLD_DATA=true
ARCHIVE_LOCATION=./archive/

# -----------------------------------------------------------------------------
# Feature Flags
# -----------------------------------------------------------------------------
ENABLE_REAL_TIME_PROCESSING=true
ENABLE_BATCH_PROCESSING=true
ENABLE_WEB_INTERFACE=true
ENABLE_API_INTERFACE=true
ENABLE_CONNECTORS=true
ENABLE_EVALUATION=true
```

### Environment-Specific Configurations

#### Development Environment

```bash
# .env.development
APP_ENVIRONMENT=development
DEBUG_MODE=true
LOG_LEVEL=DEBUG
STREAMLIT_SERVER_RUN_ON_SAVE=true
ENABLE_MONITORING=false
```

#### Production Environment

```bash
# .env.production
APP_ENVIRONMENT=production
DEBUG_MODE=false
LOG_LEVEL=WARNING
STREAMLIT_SERVER_HEADLESS=true
STREAMLIT_SERVER_ADDRESS=0.0.0.0
ENABLE_MONITORING=true
ENABLE_API_KEY_AUTH=true
```

## 🤖 Model Configuration

### config/models.yaml

```yaml
# Model Configuration for Dark Watch AI v2.0

models:
  # M1: XLM-R Classifier
  m1_xlmr:
    enabled: true
    model_name: "xlm-roberta-base"
    max_length: 512
    batch_size: 16
    device: "cpu"
    
    # Fine-tuning settings
    learning_rate: 2e-5
    num_epochs: 3
    warmup_steps: 500
    weight_decay: 0.01
    
    # Zero-shot fallback
    fallback_model: "facebook/bart-large-mnli"
    fallback_labels:
      - "violence and incitement"
      - "fraud and scam"
      - "toxic and hostility"
      - "benign content"

  # M2: Rules-Based Classifier
  m2_rules:
    enabled: true
    lexicon_dir: "lexicons"
    use_aho_corasick: true
    case_sensitive: false
    
    # Language settings
    languages: ["en", "ur", "roman_urdu"]
    language_bonus: 0.1
    context_window: 5
    
    # Pattern weights
    exact_match_weight: 1.0
    partial_match_weight: 0.7
    context_boost: 0.2

  # M3: Semantic Embeddings
  m3_embeddings:
    enabled: true
    model_name: "all-MiniLM-L6-v2"
    similarity_threshold: 0.7
    max_prototypes_per_class: 100
    
    # Clustering settings
    clustering_algorithm: "kmeans"
    n_clusters: 4
    min_cluster_size: 5
    
    # Cache settings
    cache_embeddings: true
    cache_size: 10000

  # M4: Sentiment Analyzer
  m4_sentiment:
    enabled: true
    transformer_model: "cardiffnlp/twitter-roberta-base-sentiment-latest"
    lexicon_based: true
    
    # Sentiment thresholds
    positive_threshold: 0.1
    negative_threshold: -0.1
    aggression_threshold: 0.5
    
    # Language-specific lexicons
    lexicons:
      en: "lexicons/sentiment_en.txt"
      ur: "lexicons/sentiment_ur.txt"

  # M5: Entity Detector
  m5_entities:
    enabled: true
    use_spacy: true
    spacy_model: "en_core_web_sm"
    
    # Entity types to detect
    entity_types:
      - "financial"
      - "weapon"
      - "personal"
      - "drug"
      - "hate"
    
    # Threat scoring
    entity_weights:
      financial: 0.8  # Boost for fraud detection
      weapon: 0.9     # Boost for violence detection
      personal: 0.3
      drug: 0.6
      hate: 0.7

  # M6: Anomaly Detector
  m6_anomaly:
    enabled: true
    algorithms: ["isolation_forest", "one_class_svm"]
    contamination: 0.1
    
    # Feature extraction
    use_tfidf: true
    tfidf_max_features: 5000
    use_pca: true
    pca_components: 100
    
    # Statistical features
    extract_text_stats: true
    extract_char_patterns: true
    extract_entropy: true

# Fusion Configuration
fusion:
  # Model weights (must sum to 1.0)
  weights:
    m1_xlmr: 0.25
    m2_rules: 0.20
    m3_embeddings: 0.20
    m4_sentiment: 0.15
    m5_entities: 0.10
    m6_anomaly: 0.10
  
  # Class thresholds for precision optimization
  thresholds:
    A: 0.75  # Violence/Incitement
    B: 0.70  # Fraud/Scam
    C: 0.65  # Toxic/Hostility
    D: 0.50  # Benign
  
  # Confidence calculation
  confidence_method: "weighted_agreement"
  min_agreement_threshold: 0.6
  
  # Risk level mapping
  risk_levels:
    low: [0.0, 0.3]
    medium: [0.3, 0.6]
    high: [0.6, 0.8]
    critical: [0.8, 1.0]
```

### Model Weight Optimization

```python
# config/weight_optimization.py
from typing import Dict, List
import numpy as np
from sklearn.metrics import precision_score, recall_score

class WeightOptimizer:
    def __init__(self, target_precision: float = 0.80):
        self.target_precision = target_precision
    
    def optimize_weights(self, 
                        validation_data: List[Dict],
                        initial_weights: Dict[str, float]) -> Dict[str, float]:
        """Optimize model weights for target precision."""
        
        # Grid search over weight combinations
        best_weights = initial_weights
        best_precision = 0.0
        
        for iteration in range(100):
            # Generate weight candidates
            weights = self._generate_weight_candidates(initial_weights)
            
            # Evaluate each candidate
            for weight_set in weights:
                precision = self._evaluate_weights(validation_data, weight_set)
                
                if precision >= self.target_precision and precision > best_precision:
                    best_weights = weight_set
                    best_precision = precision
        
        return best_weights
    
    def _generate_weight_candidates(self, base_weights: Dict[str, float]) -> List[Dict[str, float]]:
        """Generate weight candidates around base weights."""
        candidates = []
        
        # Add noise to base weights
        for _ in range(10):
            weights = {}
            total = 0
            
            for model, weight in base_weights.items():
                # Add random noise
                noise = np.random.normal(0, 0.05)
                weights[model] = max(0.01, weight + noise)
                total += weights[model]
            
            # Normalize to sum to 1.0
            for model in weights:
                weights[model] /= total
            
            candidates.append(weights)
        
        return candidates
```

## 🔌 Connector Configuration

### config/connectors.yaml

```yaml
# Connector Configuration for Dark Watch AI v2.0

connectors:
  # GDELT Global Database
  gdelt:
    enabled: true
    name: "GDELT"
    base_url: "https://api.gdeltproject.org/api/v2"
    
    # Rate limiting
    rate_limit: 1.0  # requests per second
    max_retries: 3
    timeout: 30
    
    # Collection settings
    max_results_per_request: 100
    languages: ["en", "ur"]
    keywords:
      - "terrorism"
      - "extremism"
      - "violence"
      - "threat"
      - "security"
    
    # Data filtering
    min_tone: -5.0  # Negative tone threshold
    exclude_duplicates: true
    
    # Collection schedule
    collection_interval: 3600  # seconds
    batch_size: 50

  # Reddit
  reddit:
    enabled: true
    name: "Reddit"
    
    # Authentication (from environment)
    client_id: "${REDDIT_CLIENT_ID}"
    client_secret: "${REDDIT_CLIENT_SECRET}"
    user_agent: "${REDDIT_USER_AGENT}"
    
    # Collection settings
    subreddits:
      - "security"
      - "cybersecurity"
      - "netsec"
      - "privacy"
      - "hacking"
    
    # Filtering
    min_score: 5
    include_comments: true
    max_comment_depth: 3
    exclude_deleted: true
    
    # Rate limiting
    rate_limit: 1.0
    requests_per_minute: 60

  # Twitter/X
  twitter:
    enabled: true
    name: "Twitter"
    
    # Authentication
    bearer_token: "${TWITTER_BEARER_TOKEN}"
    api_version: "v2"
    
    # Search settings
    search_queries:
      - "cybersecurity threat"
      - "data breach"
      - "malware attack"
      - "phishing scam"
    
    # Filtering
    exclude_retweets: true
    exclude_replies: false
    min_public_metrics: 10
    languages: ["en", "ur"]
    
    # Rate limiting
    rate_limit: 0.5
    max_results_per_request: 100

  # Telegram
  telegram:
    enabled: true
    name: "Telegram"
    
    # Authentication
    bot_token: "${TELEGRAM_BOT_TOKEN}"
    api_id: "${TELEGRAM_API_ID}"
    api_hash: "${TELEGRAM_API_HASH}"
    
    # Channels to monitor
    channels:
      - "@security_news"
      - "@cybersec_updates"
    
    # Collection settings
    collect_media: false
    collect_forwards: true
    max_message_age_days: 7
    
    # Rate limiting
    rate_limit: 2.0
    flood_sleep_threshold: 60

  # Mastodon
  mastodon:
    enabled: true
    name: "Mastodon"
    
    # Instance settings
    api_base_url: "${MASTODON_API_BASE_URL}"
    access_token: "${MASTODON_ACCESS_TOKEN}"
    
    # Collection settings
    timelines: ["public", "local"]
    hashtags:
      - "cybersecurity"
      - "infosec"
      - "privacy"
    
    # Filtering
    min_favourites: 1
    exclude_bots: true
    languages: ["en"]

  # Hacker News
  hackernews:
    enabled: true
    name: "HackerNews"
    base_url: "https://hacker-news.firebaseio.com/v0"
    
    # Collection settings
    story_types: ["top", "new", "best"]
    include_comments: true
    max_comments_per_story: 50
    
    # Filtering
    min_score: 10
    security_keywords:
      - "security"
      - "breach"
      - "vulnerability"
      - "exploit"
    
    # Rate limiting
    rate_limit: 1.0
    max_concurrent_requests: 5

# Global Connector Settings
global_settings:
  # Data processing
  enable_anonymization: true
  store_raw_data: false
  
  # Error handling
  continue_on_error: true
  max_consecutive_errors: 5
  error_cooldown_minutes: 15
  
  # Monitoring
  log_collection_stats: true
  alert_on_high_threat_volume: true
  threat_volume_threshold: 50  # per hour
  
  # Data retention
  max_data_age_days: 90
  cleanup_frequency_hours: 24
```

### Connector Manager Configuration

```python
# config/connector_manager.py
from typing import Dict, List
from dataclasses import dataclass
from datetime import datetime, timedelta

@dataclass
class ConnectorSchedule:
    connector_name: str
    enabled: bool
    interval_seconds: int
    last_run: datetime
    next_run: datetime
    max_runtime_seconds: int = 3600
    
class ConnectorManager:
    def __init__(self, config_path: str = "config/connectors.yaml"):
        self.config = self._load_config(config_path)
        self.schedules = self._create_schedules()
    
    def _create_schedules(self) -> List[ConnectorSchedule]:
        """Create collection schedules for all connectors."""
        schedules = []
        
        for name, config in self.config['connectors'].items():
            if config.get('enabled', False):
                interval = config.get('collection_interval', 3600)
                schedule = ConnectorSchedule(
                    connector_name=name,
                    enabled=True,
                    interval_seconds=interval,
                    last_run=datetime.now() - timedelta(seconds=interval),
                    next_run=datetime.now()
                )
                schedules.append(schedule)
        
        return schedules
```

## 🗄️ Database Configuration

### SQLite Configuration (Default)

```python
# config/database.py
import sqlite3
from typing import Optional

class SQLiteConfig:
    def __init__(self, 
                 database_path: str = "dark_watch.db",
                 timeout: int = 30,
                 check_same_thread: bool = False):
        self.database_path = database_path
        self.timeout = timeout
        self.check_same_thread = check_same_thread
        
        # Performance settings
        self.pragma_settings = {
            "journal_mode": "WAL",
            "synchronous": "NORMAL",
            "cache_size": -64000,  # 64MB cache
            "temp_store": "MEMORY",
            "mmap_size": 268435456,  # 256MB mmap
        }
    
    def get_connection(self) -> sqlite3.Connection:
        """Get configured SQLite connection."""
        conn = sqlite3.connect(
            self.database_path,
            timeout=self.timeout,
            check_same_thread=self.check_same_thread
        )
        
        # Apply performance settings
        for pragma, value in self.pragma_settings.items():
            conn.execute(f"PRAGMA {pragma} = {value}")
        
        return conn
```

### PostgreSQL Configuration

```python
# config/postgresql.py
from sqlalchemy import create_engine
from sqlalchemy.pool import QueuePool

class PostgreSQLConfig:
    def __init__(self):
        self.database_url = os.getenv("DATABASE_URL")
        self.pool_size = int(os.getenv("DATABASE_POOL_SIZE", "10"))
        self.max_overflow = int(os.getenv("DATABASE_MAX_OVERFLOW", "20"))
        self.echo = os.getenv("DATABASE_ECHO", "false").lower() == "true"
    
    def create_engine(self):
        """Create SQLAlchemy engine with connection pooling."""
        return create_engine(
            self.database_url,
            poolclass=QueuePool,
            pool_size=self.pool_size,
            max_overflow=self.max_overflow,
            echo=self.echo,
            pool_pre_ping=True,
            pool_recycle=3600
        )
```

## ⚡ Performance Tuning

### config/performance.yaml

```yaml
# Performance Configuration

processing:
  # Batch processing
  default_batch_size: 100
  max_batch_size: 1000
  adaptive_batching: true
  
  # Parallel processing
  enable_multiprocessing: true
  max_workers: 4
  worker_timeout: 300
  
  # Memory management
  max_memory_usage_mb: 2048
  garbage_collection_threshold: 1000
  clear_cache_interval: 3600

models:
  # Model loading
  lazy_loading: true
  model_cache_size: 3
  preload_models: ["m1_xlmr", "m2_rules"]
  
  # Inference optimization
  use_torch_jit: false
  enable_onnx: false
  quantization: false
  
  # GPU settings (if available)
  gpu_memory_fraction: 0.8
  allow_growth: true

caching:
  # Prediction caching
  enable_prediction_cache: true
  cache_size: 10000
  cache_ttl_seconds: 3600
  
  # Embedding caching
  enable_embedding_cache: true
  embedding_cache_size: 50000
  
  # Model caching
  cache_models_on_disk: true
  model_cache_dir: "./models"

database:
  # Connection pooling
  pool_size: 10
  max_overflow: 20
  pool_timeout: 30
  pool_recycle: 3600
  
  # Query optimization
  enable_query_cache: true
  batch_insert_size: 1000
  use_bulk_operations: true
  
  # Indexing
  auto_create_indexes: true
  analyze_frequency: "daily"

monitoring:
  # Performance metrics
  track_processing_time: true
  track_memory_usage: true
  track_model_performance: true
  
  # Alerting
  slow_query_threshold_ms: 1000
  high_memory_threshold_mb: 1500
  low_confidence_threshold: 0.5
```

### Memory Optimization

```python
# config/memory_optimizer.py
import gc
import psutil
import torch
from typing import Optional

class MemoryOptimizer:
    def __init__(self, max_memory_mb: int = 2048):
        self.max_memory_mb = max_memory_mb
        self.current_memory_mb = 0
    
    def check_memory_usage(self) -> float:
        """Check current memory usage in MB."""
        process = psutil.Process()
        memory_mb = process.memory_info().rss / 1024 / 1024
        return memory_mb
    
    def optimize_memory(self):
        """Perform memory optimization."""
        # Clear Python garbage
        gc.collect()
        
        # Clear PyTorch cache if available
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        
        # Clear model caches
        self._clear_model_caches()
    
    def _clear_model_caches(self):
        """Clear model-specific caches."""
        # Implementation depends on specific models
        pass
```

## 🔒 Security Settings

### config/security.yaml

```yaml
# Security Configuration

authentication:
  # API Key authentication
  enable_api_key_auth: false
  api_key_header: "X-API-Key"
  api_keys:
    - name: "admin"
      key: "your-admin-api-key"
      permissions: ["read", "write", "admin"]
    - name: "readonly"
      key: "your-readonly-api-key"
      permissions: ["read"]

encryption:
  # Data encryption
  encrypt_sensitive_data: true
  encryption_algorithm: "AES-256-GCM"
  key_rotation_days: 90
  
  # Database encryption
  encrypt_database: false
  database_encryption_key: "${ENCRYPTION_KEY}"

privacy:
  # Data anonymization
  auto_anonymize: true
  anonymization_level: "medium"  # low, medium, high
  preserve_analytics: true
  
  # Data retention
  max_retention_days: 90
  auto_delete_expired: true
  
  # PII detection
  detect_pii: true
  pii_types:
    - "email"
    - "phone"
    - "ssn"
    - "credit_card"
    - "ip_address"

access_control:
  # CORS settings
  enable_cors: true
  cors_origins:
    - "http://localhost:3000"
    - "http://localhost:8501"
  cors_methods: ["GET", "POST", "PUT", "DELETE"]
  cors_headers: ["Content-Type", "Authorization"]
  
  # Rate limiting
  enable_rate_limiting: true
  default_rate_limit: "100/hour"
  rate_limit_by_ip: true
  
  # Request validation
  validate_input: true
  max_request_size_mb: 10
  allowed_file_types: [".txt", ".json", ".csv"]

logging:
  # Security logging
  log_authentication: true
  log_authorization: true
  log_data_access: true
  
  # Audit trail
  enable_audit_trail: true
  audit_retention_days: 365
  
  # Sensitive data
  mask_sensitive_data: true
  log_level: "INFO"
```

## 📊 Logging Configuration

### config/logging.yaml

```yaml
# Logging Configuration

version: 1
disable_existing_loggers: false

formatters:
  standard:
    format: "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
    datefmt: "%Y-%m-%d %H:%M:%S"
  
  detailed:
    format: "%(asctime)s [%(levelname)s] %(name)s:%(lineno)d - %(funcName)s(): %(message)s"
    datefmt: "%Y-%m-%d %H:%M:%S"
  
  json:
    format: '{"timestamp": "%(asctime)s", "level": "%(levelname)s", "logger": "%(name)s", "message": "%(message)s"}'
    datefmt: "%Y-%m-%dT%H:%M:%S"

handlers:
  console:
    class: logging.StreamHandler
    level: INFO
    formatter: standard
    stream: ext://sys.stdout
  
  file:
    class: logging.handlers.RotatingFileHandler
    level: DEBUG
    formatter: detailed
    filename: logs/darkwatch.log
    maxBytes: 10485760  # 10MB
    backupCount: 5
  
  error_file:
    class: logging.handlers.RotatingFileHandler
    level: ERROR
    formatter: detailed
    filename: logs/errors.log
    maxBytes: 10485760
    backupCount: 10
  
  security_file:
    class: logging.handlers.RotatingFileHandler
    level: INFO
    formatter: json
    filename: logs/security.log
    maxBytes: 10485760
    backupCount: 20

loggers:
  darkwatch:
    level: DEBUG
    handlers: [console, file]
    propagate: false
  
  darkwatch.security:
    level: INFO
    handlers: [security_file]
    propagate: false
  
  darkwatch.models:
    level: INFO
    handlers: [console, file]
    propagate: false
  
  darkwatch.connectors:
    level: INFO
    handlers: [console, file]
    propagate: false

root:
  level: WARNING
  handlers: [console, error_file]
```

## 🔧 Configuration Management

### Configuration Loader

```python
# config/loader.py
import os
import yaml
import json
from typing import Dict, Any, Optional
from pathlib import Path

class ConfigLoader:
    def __init__(self, config_dir: str = "config"):
        self.config_dir = Path(config_dir)
        self.config_cache = {}
    
    def load_config(self, config_name: str) -> Dict[str, Any]:
        """Load configuration from YAML file."""
        if config_name in self.config_cache:
            return self.config_cache[config_name]
        
        config_path = self.config_dir / f"{config_name}.yaml"
        
        if not config_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {config_path}")
        
        with open(config_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        
        # Substitute environment variables
        config = self._substitute_env_vars(config)
        
        self.config_cache[config_name] = config
        return config
    
    def _substitute_env_vars(self, config: Any) -> Any:
        """Recursively substitute environment variables in config."""
        if isinstance(config, dict):
            return {k: self._substitute_env_vars(v) for k, v in config.items()}
        elif isinstance(config, list):
            return [self._substitute_env_vars(item) for item in config]
        elif isinstance(config, str) and config.startswith("${") and config.endswith("}"):
            env_var = config[2:-1]
            return os.getenv(env_var, config)
        else:
            return config
    
    def save_config(self, config_name: str, config: Dict[str, Any]):
        """Save configuration to YAML file."""
        config_path = self.config_dir / f"{config_name}.yaml"
        
        with open(config_path, 'w', encoding='utf-8') as f:
            yaml.dump(config, f, default_flow_style=False, indent=2)
        
        # Update cache
        self.config_cache[config_name] = config
```

### Configuration Validation

```python
# config/validator.py
from typing import Dict, Any, List
from pydantic import BaseModel, validator

class ModelConfig(BaseModel):
    enabled: bool = True
    model_name: str
    max_length: int = 512
    batch_size: int = 16
    device: str = "cpu"
    
    @validator('batch_size')
    def validate_batch_size(cls, v):
        if v <= 0 or v > 1000:
            raise ValueError('Batch size must be between 1 and 1000')
        return v

class FusionConfig(BaseModel):
    weights: Dict[str, float]
    thresholds: Dict[str, float]
    
    @validator('weights')
    def validate_weights(cls, v):
        if abs(sum(v.values()) - 1.0) > 0.001:
            raise ValueError('Model weights must sum to 1.0')
        return v
    
    @validator('thresholds')
    def validate_thresholds(cls, v):
        for threshold in v.values():
            if not 0.0 <= threshold <= 1.0:
                raise ValueError('Thresholds must be between 0.0 and 1.0')
        return v

class ConfigValidator:
    def __init__(self):
        self.validators = {
            'models': ModelConfig,
            'fusion': FusionConfig,
        }
    
    def validate_config(self, config_name: str, config: Dict[str, Any]) -> bool:
        """Validate configuration against schema."""
        if config_name in self.validators:
            try:
                self.validators[config_name](**config)
                return True
            except Exception as e:
                print(f"Configuration validation failed: {e}")
                return False
        return True
```

## 🚀 Quick Configuration Examples

### Minimal Configuration

```yaml
# config/minimal.yaml
models:
  m1_xlmr:
    enabled: true
    model_name: "distilbert-base-multilingual-cased"
  m2_rules:
    enabled: true

fusion:
  weights:
    m1_xlmr: 0.5
    m2_rules: 0.5
  thresholds:
    A: 0.7
    B: 0.7
    C: 0.7
    D: 0.5
```

### High-Performance Configuration

```yaml
# config/high_performance.yaml
models:
  m1_xlmr:
    enabled: true
    batch_size: 32
    device: "cuda"
  m2_rules:
    enabled: true
    use_aho_corasick: true
  m3_embeddings:
    enabled: true
    cache_embeddings: true
    cache_size: 50000

processing:
  enable_multiprocessing: true
  max_workers: 8
  default_batch_size: 200

caching:
  enable_prediction_cache: true
  cache_size: 20000
```

### Security-Focused Configuration

```yaml
# config/security_focused.yaml
security:
  authentication:
    enable_api_key_auth: true
  encryption:
    encrypt_sensitive_data: true
  privacy:
    auto_anonymize: true
    anonymization_level: "high"

logging:
  security_logging: true
  audit_trail: true
  mask_sensitive_data: true
```

---

This configuration guide provides comprehensive control over all aspects of the Dark Watch AI v2.0 system. Adjust settings based on your specific requirements, infrastructure, and security policies.