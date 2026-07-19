# Pakistan Security Monitor - API Integration Guide

## 🚀 Quick Start

The Pakistan Security Monitor API is now running on **http://127.0.0.1:8003**

### Available Documentation
- **Interactive API Docs**: http://127.0.0.1:8003/docs
- **Alternative Docs**: http://127.0.0.1:8003/redoc
- **Health Check**: http://127.0.0.1:8003/health

## 📊 API Overview

The API provides comprehensive threat detection and analysis capabilities with 6 specialized models:

### Core Models
1. **M1 - XLM-R Classifier**: Multilingual transformer-based threat classification
2. **M2 - Rules-based Detector**: Fast keyword and pattern matching
3. **M3 - Semantic Intent Matcher**: Embedding-based semantic analysis
4. **M4 - Sentiment Analyzer**: Sentiment and aggression detection
5. **M5 - Entity Detector**: Financial and weapon pattern detection
6. **M6 - Anomaly Detector**: Statistical anomaly detection

### Threat Categories
- **A**: Violence/Incitement
- **B**: Fraud/Scam/Financial Crime
- **C**: Toxic/Hostility/Hate
- **D**: Benign

## 🔗 Core Endpoints

### 1. Health Check
```http
GET /health
```

**Response:**
```json
{
  "timestamp": "2025-10-10T17:44:50.654784",
  "success": true,
  "message": null,
  "status": "ok",
  "version": "2.0.0",
  "models_loaded": 6
}
```

### 2. Single Threat Analysis
```http
POST /analyze/single
Content-Type: application/json

{
  "text": "Your text to analyze",
  "platform": "TWITTER"
}
```

**Response:**
```json
{
  "text": "Your text to analyze",
  "threat_level": "NONE",
  "confidence_score": 0.117,
  "sentiment_score": 0.0,
  "sentiment_label": "NEUTRAL",
  "keywords_matched": ["threat"],
  "threat_categories": {},
  "model_predictions": {},
  "analysis_timestamp": "2025-10-10T17:45:15.588352",
  "processing_time_ms": 0.0
}
```

### 3. Batch Analysis
```http
POST /analyze/batch
Content-Type: application/json

{
  "texts": ["Text 1", "Text 2", "Text 3"],
  "platform": "TWITTER"
}
```

## 🤖 Individual Model Endpoints

### M1 - XLM-R Classifier
```http
POST /models/m1/predict
Content-Type: application/json

{
  "text": "Text to classify"
}
```

**Response:**
```json
{
  "model_name": "M1_XLM-R_Classifier",
  "predictions": {
    "A": 0.318,
    "B": 0.202,
    "C": 0.232,
    "D": 0.249
  },
  "predicted_label": "A",
  "confidence": 0.318,
  "processing_time_ms": 0.0
}
```

### M2 - Rules-based Detector
```http
POST /models/m2/predict
```

### M3 - Semantic Intent Matcher
```http
POST /models/m3/predict
```

### M4 - Sentiment Analyzer
```http
POST /models/m4/analyze
Content-Type: application/json

{
  "text": "I am very happy today!"
}
```

**Response:**
```json
{
  "polarity": 0.990,
  "aggression": 0.0,
  "intensity": 0.25,
  "a_modulation": 0.075,
  "c_modulation": 0.05,
  "contributing_words": {
    "positive": [],
    "negative": [],
    "aggressive": [],
    "intensifiers": []
  },
  "patterns_detected": {}
}
```

### M5 - Entity Detector
```http
POST /models/m5/detect
```

### M6 - Anomaly Detector
```http
POST /models/m6/detect
```

## 💾 Comment Management

### Submit Comment
```http
POST /comments/submit
Content-Type: application/json

{
  "text": "Comment text",
  "platform": "TWITTER",
  "source_url": "https://twitter.com/example",
  "metadata": {}
}
```

### Get Comment
```http
GET /comments/{comment_id}
```

### Update Comment
```http
PUT /comments/{comment_id}
```

## 🔍 Search & Filtering

### Search Comments
```http
POST /search
Content-Type: application/json

{
  "query": "search term",
  "threat_level": "HIGH",
  "platform": "TWITTER",
  "date_from": "2025-01-01",
  "date_to": "2025-12-31",
  "limit": 100,
  "offset": 0
}
```

## 🔧 Keyword Management

### Get Keywords
```http
GET /keywords
```

### Add/Update Keyword
```http
POST /keywords
Content-Type: application/json

{
  "keyword": "new_threat_word",
  "category": "violence",
  "weight": 2.0,
  "language": "en"
}
```

### Delete Keyword
```http
DELETE /keywords/{keyword_id}
```

## 👥 Manual Review

### Get Pending Reviews
```http
GET /reviews/pending?limit=50
```

### Update Review Status
```http
POST /reviews/update
Content-Type: application/json

{
  "analysis_id": 123,
  "status": "CONFIRMED",
  "notes": "Review notes",
  "reviewer": "admin"
}
```

## 📈 Dashboard & Analytics

### Dashboard Overview
```http
GET /dashboard/overview
```

### Statistics
```http
GET /statistics
```

### Historical Analysis
```http
POST /analysis/historical
Content-Type: application/json

{
  "date_from": "2025-01-01",
  "date_to": "2025-12-31",
  "group_by": "day",
  "threat_levels": ["HIGH", "CRITICAL"]
}
```

## 🚨 Real-time Monitoring

### Get Active Alerts
```http
GET /alerts
```

### Acknowledge Alert
```http
POST /alerts/{alert_id}/acknowledge
```

## ⚙️ System Configuration

### Get Configuration
```http
GET /config
```

### Update Configuration
```http
PUT /config
Content-Type: application/json

{
  "threat_thresholds": {
    "critical": 0.9,
    "high": 0.7,
    "medium": 0.5,
    "low": 0.3
  },
  "model_weights": {
    "m1": 0.3,
    "m2": 0.2,
    "m3": 0.2,
    "m4": 0.1,
    "m5": 0.1,
    "m6": 0.1
  }
}
```

## 🌐 Frontend Integration Examples

### JavaScript/React Integration
```javascript
// Single threat analysis
const analyzeText = async (text, platform = 'TWITTER') => {
  try {
    const response = await fetch('http://127.0.0.1:8003/analyze/single', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ text, platform })
    });
    
    const result = await response.json();
    return result;
  } catch (error) {
    console.error('Analysis failed:', error);
    throw error;
  }
};

// Usage
analyzeText("Suspicious message here")
  .then(result => {
    console.log('Threat Level:', result.threat_level);
    console.log('Confidence:', result.confidence_score);
    console.log('Sentiment:', result.sentiment_label);
  });
```

### Python Integration
```python
import requests
import json

class PakistanSecurityAPI:
    def __init__(self, base_url="http://127.0.0.1:8003"):
        self.base_url = base_url
    
    def analyze_single(self, text, platform="TWITTER"):
        """Analyze single text for threats"""
        url = f"{self.base_url}/analyze/single"
        payload = {"text": text, "platform": platform}
        
        response = requests.post(url, json=payload)
        response.raise_for_status()
        return response.json()
    
    def analyze_batch(self, texts, platform="TWITTER"):
        """Analyze multiple texts"""
        url = f"{self.base_url}/analyze/batch"
        payload = {"texts": texts, "platform": platform}
        
        response = requests.post(url, json=payload)
        response.raise_for_status()
        return response.json()
    
    def get_dashboard_overview(self):
        """Get dashboard statistics"""
        url = f"{self.base_url}/dashboard/overview"
        response = requests.get(url)
        response.raise_for_status()
        return response.json()

# Usage
api = PakistanSecurityAPI()

# Analyze single text
result = api.analyze_single("Test message for analysis")
print(f"Threat Level: {result['threat_level']}")
print(f"Confidence: {result['confidence_score']}")

# Get dashboard data
dashboard = api.get_dashboard_overview()
print(f"Total Comments: {dashboard['total_comments']}")
print(f"Critical Threats: {dashboard['critical_threats']}")
```

### PowerShell Integration
```powershell
# Function to analyze text
function Invoke-ThreatAnalysis {
    param(
        [string]$Text,
        [string]$Platform = "TWITTER",
        [string]$ApiUrl = "http://127.0.0.1:8003"
    )
    
    $body = @{
        text = $Text
        platform = $Platform
    } | ConvertTo-Json
    
    $response = Invoke-RestMethod -Uri "$ApiUrl/analyze/single" -Method POST -ContentType "application/json" -Body $body
    return $response
}

# Usage
$result = Invoke-ThreatAnalysis -Text "Sample text to analyze"
Write-Host "Threat Level: $($result.threat_level)"
Write-Host "Confidence: $($result.confidence_score)"
```

## 🔒 Security Considerations

1. **API Access**: Currently running on localhost (127.0.0.1)
2. **Authentication**: No authentication implemented (development mode)
3. **Rate Limiting**: Not implemented
4. **CORS**: Enabled for all origins (development mode)

## 🚀 Performance Tips

1. **Batch Processing**: Use `/analyze/batch` for multiple texts
2. **Model Selection**: Use individual model endpoints for specific needs
3. **Caching**: Models implement internal caching for better performance
4. **Async Processing**: API supports asynchronous processing

## 🛠️ Troubleshooting

### Common Issues

1. **Connection Refused**: Ensure API server is running on port 8003
2. **Import Errors**: Check that all dependencies are installed
3. **Model Loading**: First request may be slower due to model initialization

### Health Check
Always verify API status:
```bash
curl http://127.0.0.1:8003/health
```

### Logs
Check server logs for detailed error information in the terminal where the API is running.

## 📞 Support

For technical support or questions:
- Check the interactive API documentation at `/docs`
- Review server logs for error details
- Ensure all required dependencies are installed

---

**Pakistan Security Monitor API v2.0.0**  
*Comprehensive threat detection and analysis platform*