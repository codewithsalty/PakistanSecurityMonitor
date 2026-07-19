# Pakistan Security Monitor 🛡️

**Advanced Multilingual Threat Detection System**

Pakistan Security Monitor is a comprehensive security intelligence platform that tracks, analyzes, and visualizes security threats and incidents across Pakistan using advanced models and data processing.

## 🎯 Key Features

- **6-Model Hybrid Architecture**: Combines XLM-R, rules, embeddings, sentiment, entities, and anomaly detection
- **Multilingual Support**: English, Urdu, Roman Urdu with extensible language framework
- **CPU-Only Optimization**: No GPU dependencies, runs efficiently on standard hardware
- **Real-time Analysis**: Streamlit dashboard with live monitoring capabilities
- **Explainable AI**: Detailed explanations for every prediction with confidence scores
- **Privacy-First**: Advanced anonymization system with reversible PII masking
- **Modular Design**: Extensible connector system for 10+ data sources

## 🏗️ System Architecture

```
Dark Watch AI v2.0
├── app/                    # Streamlit UI
│   └── ui.py              # Main dashboard
├── src/                   # Core system
│   ├── models/            # 6-model ensemble
│   │   ├── m1_xlmr_classifier.py
│   │   ├── m2_rules.py
│   │   ├── m3_embeddings.py
│   │   ├── m4_sentiment.py
│   │   ├── m5_entities.py
│   │   └── m6_anomaly.py
│   ├── fuse/              # Model fusion
│   │   └── score.py
│   ├── offline_processor.py
│   ├── anonymizer.py
│   └── evaluator.py
├── connectors/            # Data collection
│   ├── base_connector.py
│   ├── gdelt_connector.py
│   ├── hackernews_connector.py
│   ├── mastodon_connector.py
│   ├── reddit_connector.py
│   ├── twitter_connector.py
│   └── telegram_connector.py
├── data/                  # Data storage
│   ├── base/             # Baseline data
│   └── new/              # New data for analysis
└── docs/                 # Documentation
```

## 🚀 Quick Start

### Prerequisites

```bash
# Python 3.8+
pip install -r requirements.txt
```

### Installation

1. **Clone and Setup**:
```bash
git clone <repository>
cd dark-watch-ai-v2
pip install -r requirements.txt
```

2. **Initialize Database**:
```bash
python update_schema_v2.py
```

3. **Launch Dashboard**:
```bash
streamlit run app/ui.py
```

4. **Access Interface**:
   - Open browser to `http://localhost:8501`
   - Navigate through 4 tabs: Overview, Explore, Daily Delta, Connectors

### Basic Usage

```python
from src.fuse.score import HybridFusionScorer

# Initialize system
scorer = HybridFusionScorer()

# Analyze text
result = scorer.predict("Suspicious text content here")

print(f"Risk Label: {result['risk_label']}")
print(f"Confidence: {result['confidence']:.2f}")
print(f"Signals: {result['signals']}")
```

## 📊 Threat Classification

The system classifies content into four risk categories:

| Label | Category | Description | Examples |
|-------|----------|-------------|----------|
| **A** | Violence/Incitement | Direct threats, violence promotion | Terrorist content, hate speech |
| **B** | Fraud/Scam | Financial deception, phishing | Fake investment schemes, phishing |
| **C** | Toxic/Hostility | Harassment, cyberbullying | Online harassment, trolling |
| **D** | Benign | Safe, normal content | News articles, casual conversation |

## 🔧 Configuration

### Environment Variables

```bash
# API Keys (optional)
export TWITTER_BEARER_TOKEN="your_token"
export REDDIT_CLIENT_ID="your_id"
export TELEGRAM_BOT_TOKEN="your_token"

# Database
export DB_PATH="dark_watch.db"

# Model Settings
export MODEL_CACHE_DIR="./models"
export ANONYMIZATION_ENABLED="true"
```

### Model Configuration

```python
# Fusion weights (customizable)
FUSION_WEIGHTS = {
    'xlmr': 0.25,      # XLM-R classifier
    'rules': 0.20,     # Rules-based
    'embeddings': 0.20, # Semantic embeddings
    'sentiment': 0.15,  # Sentiment analysis
    'entities': 0.15,   # Entity detection
    'anomaly': 0.05     # Anomaly detection
}

# Class thresholds for precision ≥ 0.80
CLASS_THRESHOLDS = {
    'A': 0.75,  # Violence/Incitement
    'B': 0.70,  # Fraud/Scam
    'C': 0.65,  # Toxic/Hostility
    'D': 0.50   # Benign
}
```

## 🔌 Data Connectors

### Available Connectors

1. **GDELT**: Global events and news
2. **Hacker News**: Tech discussions and security
3. **Mastodon**: Decentralized social media
4. **Reddit**: Social platform discussions
5. **Twitter/X**: Social media monitoring
6. **Telegram**: Messaging platform data

### Connector Usage

```python
from connectors.reddit_connector import create_reddit_connector

# Initialize connector
connector = create_reddit_connector(
    client_id="your_id",
    client_secret="your_secret"
)

# Collect data
data_points = connector.collect_data(
    method='subreddit',
    subreddit='worldnews',
    limit=100
)

# Process through system
for dp in data_points:
    result = scorer.predict(dp.text)
    # Store results...
```

## 📈 Performance Metrics

### Target Performance
- **Precision**: ≥ 0.80 for classes A, B, C
- **Recall**: ≥ 0.70 for all classes
- **F1-Score**: ≥ 0.75 overall
- **Processing Speed**: ~100 texts/second (CPU)

### Model Contributions
```
XLM-R Classifier:    25% weight (primary classification)
Rules Engine:        20% weight (pattern matching)
Semantic Embeddings: 20% weight (intent understanding)
Sentiment Analysis:  15% weight (emotional context)
Entity Detection:    15% weight (threat indicators)
Anomaly Detection:    5% weight (unusual patterns)
```

## 🔒 Privacy & Security

### Anonymization Features
- **PII Detection**: Emails, phones, names, addresses
- **Reversible Masking**: Maintain analysis capability
- **Configurable Levels**: Partial to full anonymization
- **Audit Trail**: Track anonymization operations

### Security Best Practices
- No API keys in code
- Encrypted credential storage
- Rate limiting on all connectors
- Input validation and sanitization

## 🛠️ Development

### Adding New Models

1. **Create Model Class**:
```python
# src/models/m7_new_model.py
class NewModel:
    def predict(self, text: str) -> Dict[str, Any]:
        # Implementation
        return {
            'scores': {'A': 0.1, 'B': 0.2, 'C': 0.3, 'D': 0.4},
            'confidence': 0.85,
            'explanation': "Model reasoning"
        }
```

2. **Update Fusion System**:
```python
# src/fuse/score.py
from src.models.m7_new_model import NewModel

class HybridFusionScorer:
    def __init__(self):
        # Add new model
        self.new_model = NewModel()
        
    def predict_with_models(self, text: str):
        # Include in prediction pipeline
        results['new_model'] = self.new_model.predict(text)
```

### Adding New Connectors

1. **Inherit Base Connector**:
```python
# connectors/new_connector.py
from base_connector import BaseConnector, ConnectorConfig, DataPoint

class NewConnector(BaseConnector):
    def collect_data(self, **kwargs) -> List[DataPoint]:
        # Implementation
        pass
```

2. **Register in Manager**:
```python
# Update connector manager
from connectors.new_connector import NewConnector
```

## 📚 API Reference

### Core Classes

#### HybridFusionScorer
```python
scorer = HybridFusionScorer()
result = scorer.predict(text)
# Returns: {'risk_label': str, 'confidence': float, 'signals': dict}
```

#### TextAnonymizer
```python
anonymizer = TextAnonymizer()
anonymized = anonymizer.anonymize(text)
original = anonymizer.reverse_anonymize(anonymized, metadata)
```

#### OfflineProcessor
```python
processor = OfflineProcessor()
processor.process_directory('data/new/')
# Processes all files and stores results
```

### Connector Interface

All connectors implement:
```python
def test_connection() -> bool
def collect_data(**kwargs) -> List[DataPoint]
```

## 🧪 Testing & Evaluation

### Run Evaluation
```bash
python src/evaluator.py --data-source database --eval-type fusion
```

### Performance Testing
```bash
# Test individual models
python src/evaluator.py --eval-type individual

# Cross-validation
python src/evaluator.py --eval-type cross_validation --folds 5

# Generate synthetic test data
python src/evaluator.py --eval-type synthetic --samples 1000
```

## 📋 Troubleshooting

### Common Issues

1. **Model Loading Errors**:
   - Check internet connection for model downloads
   - Verify `transformers` library version
   - Clear model cache: `rm -rf ~/.cache/huggingface/`

2. **Database Issues**:
   - Run schema update: `python update_schema_v2.py`
   - Check file permissions on `dark_watch.db`

3. **Connector Failures**:
   - Verify API credentials
   - Check rate limiting settings
   - Test connection: `python connectors/connector_name.py --test`

4. **Performance Issues**:
   - Reduce batch sizes
   - Disable unused models
   - Check system memory usage

### Debug Mode

```bash
# Enable detailed logging
export LOG_LEVEL=DEBUG
streamlit run app/ui.py
```

## 🤝 Contributing

1. Fork the repository
2. Create feature branch: `git checkout -b feature/new-feature`
3. Commit changes: `git commit -am 'Add new feature'`
4. Push branch: `git push origin feature/new-feature`
5. Submit pull request

### Development Guidelines
- Follow PEP 8 style guide
- Add type hints to all functions
- Include docstrings for public methods
- Write unit tests for new features
- Update documentation

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Hugging Face**: Pre-trained models and transformers library
- **Streamlit**: Interactive dashboard framework
- **scikit-learn**: Machine learning utilities
- **GDELT Project**: Global event data
- **Community Contributors**: Bug reports and feature suggestions

## 📞 Support

- **Documentation**: [docs/](docs/)
- **Issues**: GitHub Issues
- **Discussions**: GitHub Discussions
- **Email**: support@darkwatch.ai

---

**Dark Watch AI v2.0** - Protecting digital spaces through advanced threat detection 🛡️