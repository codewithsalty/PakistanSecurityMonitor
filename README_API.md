# Pakistan Security Monitor - FastAPI Documentation

## 🚀 Quick Start

### Running the API Server

```bash
# Navigate to project directory
cd "c:\Users\grcla\OneDrive\Desktop\URAAN PAK DEF\pakistan_security_project"

# Install dependencies (if not already installed)
pip install -r requirements.txt

# Start the API server
python run_api.py
```

**Server Details:**
- **Base URL:** `http://127.0.0.1:8002`
- **Interactive Docs:** `http://127.0.0.1:8002/docs`
- **Alternative Docs:** `http://127.0.0.1:8002/redoc`
- **Health Check:** `http://127.0.0.1:8002/health`

---

## 📋 API Endpoints Overview

### 🏥 Health & Status
- `GET /health` - Health check and system status

### 🔍 Threat Analysis
- `POST /analyze/single` - Analyze single comment
- `POST /analyze/batch` - Analyze multiple comments (up to 100)

### 🤖 Individual Models
- `POST /models/m1/predict` - XLM-R Classifier
- `POST /models/m2/predict` - Rules-based Detector  
- `POST /models/m3/predict` - Semantic Intent Matcher
- `POST /models/m4/analyze` - Sentiment & Aggression Analysis
- `POST /models/m5/detect` - Entity & Pattern Detection
- `POST /models/m6/detect` - Anomaly Detection

### 💬 Comment Management
- `POST /comments/submit` - Submit new comment
- `GET /comments/{comment_id}` - Get specific comment
- `DELETE /comments/{comment_id}` - Delete comment

### 🔎 Search & Discovery
- `POST /search` - Advanced search with filters

### 🏷️ Keyword Management
- `GET /keywords` - Get all keywords (with filters)
- `POST /keywords` - Add new keyword
- `DELETE /keywords/{keyword_id}` - Delete keyword

### 👨‍💼 Manual Review
- `GET /reviews/pending` - Get pending reviews
- `PUT /reviews/update` - Update review status

### 📊 Dashboard & Analytics
- `GET /dashboard/overview` - Dashboard overview stats
- `GET /statistics` - Comprehensive system statistics
- `POST /analysis/historical` - Historical analysis data

### 🚨 Real-time Monitoring
- `GET /alerts` - Get real-time alerts
- `PUT /alerts/{alert_id}/acknowledge` - Acknowledge alert

### ⚙️ System Configuration
- `GET /config` - Get system configuration
- `PUT /config` - Update system configuration

---

## 🔧 Detailed Endpoint Documentation

### Health Check
```http
GET /health
```
**Response:**
```json
{
  "timestamp": "2024-01-01T12:00:00",
  "success": true,
  "status": "healthy",
  "version": "1.0.0",
  "models_loaded": 6
}
```

### Single Comment Analysis
```http
POST /analyze/single
Content-Type: application/json

{
  "text": "This is a sample comment to analyze",
  "metadata": {
    "source": "twitter",
    "user_id": "12345"
  }
}
```

**Response:**
```json
{
  "text": "This is a sample comment to analyze",
  "threat_level": "LOW",
  "confidence_score": 0.75,
  "sentiment_score": 0.2,
  "sentiment_label": "POSITIVE",
  "keywords_matched": ["sample"],
  "threat_categories": ["Benign"],
  "model_predictions": {
    "m1_xlmr": {"Benign": 0.8, "Violence": 0.2},
    "m2_rules": {"Benign": 0.9, "Violence": 0.1}
  },
  "analysis_timestamp": "2024-01-01T12:00:00",
  "processing_time_ms": 150.5
}
```

### Batch Analysis
```http
POST /analyze/batch
Content-Type: application/json

{
  "texts": [
    "First comment to analyze",
    "Second comment to analyze"
  ],
  "metadata": {
    "batch_id": "batch_001"
  }
}
```

### Individual Model Predictions

#### XLM-R Classifier (M1)
```http
POST /models/m1/predict
Content-Type: application/json

{
  "text": "Comment to classify"
}
```

#### Sentiment Analysis (M4)
```http
POST /models/m4/analyze
Content-Type: application/json

{
  "text": "Comment to analyze sentiment"
}
```

**Response:**
```json
{
  "polarity": 0.3,
  "aggression": 0.1,
  "intensity": 0.5,
  "a_modulation": 1.2,
  "c_modulation": 0.8,
  "contributing_words": {
    "positive": ["good", "nice"],
    "negative": ["bad"]
  },
  "patterns_detected": ["positive_sentiment"]
}
```

### Comment Submission
```http
POST /comments/submit
Content-Type: application/json

{
  "comment_text": "This is a new comment",
  "source_platform": "Twitter",
  "source_url": "https://twitter.com/user/status/123",
  "user_id": "user123",
  "username": "testuser",
  "user_followers": 1000,
  "user_verified": false,
  "likes_count": 5,
  "shares_count": 2,
  "language": "en",
  "location": "Pakistan"
}
```

### Advanced Search
```http
POST /search
Content-Type: application/json

{
  "query": "terrorism",
  "platform_filter": "Twitter",
  "threat_level_filter": "HIGH",
  "date_from": "2024-01-01T00:00:00",
  "date_to": "2024-01-31T23:59:59",
  "limit": 50,
  "offset": 0
}
```

### Keyword Management
```http
POST /keywords
Content-Type: application/json

{
  "keyword": "terrorist",
  "category": "violence",
  "threat_weight": 4.5,
  "language": "en",
  "is_active": true
}
```

### Review Update
```http
PUT /reviews/update
Content-Type: application/json

{
  "analysis_id": 123,
  "review_status": "CONFIRMED",
  "reviewer": "analyst_john",
  "notes": "Confirmed threat after manual review"
}
```

### Historical Analysis
```http
POST /analysis/historical
Content-Type: application/json

{
  "date_from": "2024-01-01T00:00:00",
  "date_to": "2024-01-31T23:59:59",
  "group_by": "day",
  "threat_level_filter": "HIGH",
  "platform_filter": "Twitter"
}
```

---

## 🎯 Core Features & Models

### 🤖 Six AI Models (M1-M6)

1. **M1 - XLM-R Classifier**
   - Multilingual transformer-based classification
   - Categories: Violence, Fraud, Toxic, Benign
   - CPU-optimized with caching

2. **M2 - Rules-based Detector**
   - Fast lexicon-based matching
   - Supports English, Urdu, Roman Urdu
   - Uses Aho-Corasick algorithm

3. **M3 - Semantic Intent Matcher**
   - Sentence embedding similarity
   - Prototype-based classification
   - Semantic understanding

4. **M4 - Sentiment & Aggression Analyzer**
   - Polarity, aggression, intensity scores
   - Multilingual sentiment analysis
   - Pattern detection

5. **M5 - Entity & Pattern Detector**
   - Financial entity detection (cards, accounts)
   - Weapon pattern recognition
   - Named Entity Recognition (NER)

6. **M6 - Anomaly Detector**
   - Statistical anomaly detection
   - Isolation Forest & One-Class SVM
   - Text feature vectorization

### 🎯 Threat Categories

- **Violence/Incitement** - Violent threats, terrorism
- **Fraud/Scam/Financial Crime** - Financial fraud, scams
- **Toxic/Hostility/Hate** - Hate speech, harassment
- **Benign** - Safe, non-threatening content

### 📊 Threat Levels

- **NONE** - No threat detected
- **LOW** - Minor concern
- **MEDIUM** - Moderate threat
- **HIGH** - Significant threat
- **CRITICAL** - Immediate attention required

---

## 🔒 Security Features

### Pakistan-Specific Patterns
- Anti-military sentiment detection
- Anti-government rhetoric identification
- Separatist movement monitoring
- Terrorism support detection
- Violence incitement recognition

### Real-time Monitoring
- Automatic threat analysis
- Alert generation for critical threats
- Real-time dashboard updates
- Batch processing capabilities

### Manual Review System
- Human analyst workflow
- Review status tracking
- Notes and escalation
- Quality assurance

---

## 🛠️ Configuration Options

### System Settings
- **Confidence Threshold:** Minimum confidence for threat detection
- **Auto Analysis:** Enable/disable automatic analysis
- **Batch Size:** Number of comments processed together
- **Alert Settings:** Notification preferences
- **Model Weights:** Individual model importance

### Database Schema
- **Comments:** Social media posts and metadata
- **Threat Analysis:** AI model results and scores
- **Keywords:** Custom threat keywords and weights
- **Reviews:** Manual analyst reviews and notes

---

## 📈 Performance & Scalability

### Processing Capabilities
- **Single Analysis:** ~150ms average
- **Batch Processing:** Up to 100 comments
- **Concurrent Requests:** Multi-threaded support
- **Database:** SQLite with optimization

### Monitoring & Metrics
- Processing time tracking
- Model performance metrics
- System resource usage
- Error rate monitoring

---

## 🚨 Error Handling

### Common Error Codes
- **400** - Bad Request (invalid input)
- **404** - Not Found (resource doesn't exist)
- **422** - Validation Error (schema mismatch)
- **500** - Internal Server Error

### Error Response Format
```json
{
  "success": false,
  "error_code": "VALIDATION_ERROR",
  "error_message": "Text field is required",
  "details": {
    "field": "text",
    "constraint": "min_length"
  },
  "timestamp": "2024-01-01T12:00:00"
}
```

---

## 🔄 Integration Examples

### Python Client
```python
import requests

# Analyze single comment
response = requests.post(
    "http://127.0.0.1:8002/analyze/single",
    json={"text": "Sample comment"}
)
result = response.json()
print(f"Threat Level: {result['threat_level']}")
```

### JavaScript/Node.js
```javascript
const response = await fetch('http://127.0.0.1:8002/analyze/single', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ text: 'Sample comment' })
});
const result = await response.json();
console.log(`Threat Level: ${result.threat_level}`);
```

### cURL
```bash
curl -X POST "http://127.0.0.1:8002/analyze/single" \
  -H "Content-Type: application/json" \
  -d '{"text": "Sample comment"}'
```

---

## 📞 Support & Troubleshooting

### Common Issues
1. **Port 8002 already in use:** Change port in `run_api.py`
2. **Model loading errors:** Check dependencies installation
3. **Database errors:** Ensure write permissions in project directory
4. **Memory issues:** Reduce batch size or enable model caching

### Logs & Debugging
- Check console output for detailed error messages
- Enable debug logging in `api/main.py`
- Monitor system resources during processing

---

**🇵🇰 Pakistan Security Monitor API - Protecting Digital Spaces**