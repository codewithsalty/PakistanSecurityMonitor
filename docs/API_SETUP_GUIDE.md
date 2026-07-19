# 🔑 API Setup Guide for Pakistan Security Monitoring System

This guide will help you obtain all necessary API keys to make your monitoring system fully operational with real data.

## 🎯 Priority APIs (Essential for Core Functionality)

### 1. **Google Perspective API** (90% Accuracy Threat Detection)
**Purpose**: Detect toxic, threatening, and harmful content in real-time

**How to Get:**
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing one
3. Enable the **Perspective API**:
   - Navigate to "APIs & Services" → "Library"
   - Search for "Perspective API"
   - Click "Enable"
4. Create credentials:
   - Go to "APIs & Services" → "Credentials"
   - Click "Create Credentials" → "API Key"
   - Copy your API key

**Cost**: Free tier: 1,000 requests/day | Paid: $1 per 1,000 requests
**Setup Time**: 5 minutes

```python
# Add to your .env file
PERSPECTIVE_API_KEY=your_api_key_here
```

### 2. **Twitter/X API v2** (5.8M Pakistani Users)
**Purpose**: Monitor Pakistani Twitter content and users

**How to Get:**
1. Go to [Twitter Developer Portal](https://developer.twitter.com/)
2. Apply for developer account (approval takes 1-3 days)
3. Create a new app
4. Get your keys from the "Keys and Tokens" tab

**Cost**: Free tier: 500,000 tweets/month | Basic: $100/month
**Setup Time**: 1-3 days (approval time)

```python
# Add to your .env file
TWITTER_BEARER_TOKEN=your_bearer_token_here
TWITTER_API_KEY=your_api_key_here
TWITTER_API_SECRET=your_api_secret_here
```

### 3. **Reddit API** (150K+ Pakistani Users)
**Purpose**: Monitor r/pakistan and related subreddits

**How to Get:**
1. Go to [Reddit Apps](https://www.reddit.com/prefs/apps)
2. Click "Create App" or "Create Another App"
3. Choose "script" type
4. Get your client ID and secret

**Cost**: Free (rate limited)
**Setup Time**: 2 minutes

```python
# Add to your .env file
REDDIT_CLIENT_ID=your_client_id_here
REDDIT_CLIENT_SECRET=your_client_secret_here
REDDIT_USER_AGENT=PakistanSecurityMonitor/1.0
```

## 🕵️ OSINT APIs (Intelligence Gathering)

### 4. **Shodan API** (Infrastructure Monitoring)
**Purpose**: Monitor Pakistani infrastructure and exposed services

**How to Get:**
1. Go to [Shodan.io](https://www.shodan.io/)
2. Create account and verify email
3. Go to "My Account" → "API Key"
4. Copy your API key

**Cost**: Free: 100 queries/month | Membership: $59/month
**Setup Time**: 2 minutes

```python
# Add to your .env file
SHODAN_API_KEY=your_api_key_here
```

### 5. **VirusTotal API** (Malware Detection)
**Purpose**: Detect malware targeting Pakistan

**How to Get:**
1. Go to [VirusTotal](https://www.virustotal.com/)
2. Create account and verify email
3. Go to your profile → "API Key"
4. Copy your API key

**Cost**: Free: 1,000 requests/day | Premium: $180/month
**Setup Time**: 2 minutes

```python
# Add to your .env file
VIRUSTOTAL_API_KEY=your_api_key_here
```

### 6. **Have I Been Pwned API** (Data Breach Monitoring)
**Purpose**: Monitor Pakistani email addresses in data breaches

**How to Get:**
1. Go to [Have I Been Pwned API](https://haveibeenpwned.com/API/v3)
2. Purchase API access ($3.50/month)
3. Get your API key via email

**Cost**: $3.50/month
**Setup Time**: 5 minutes

```python
# Add to your .env file
HIBP_API_KEY=your_api_key_here
```

## 📱 Social Media APIs (Extended Coverage)

### 7. **YouTube Data API v3** (Pakistani Content)
**Purpose**: Monitor Pakistani YouTube channels and comments

**How to Get:**
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Enable "YouTube Data API v3"
3. Create API credentials
4. Copy your API key

**Cost**: Free: 10,000 units/day | Paid: $0.05 per 1,000 units
**Setup Time**: 5 minutes

```python
# Add to your .env file
YOUTUBE_API_KEY=your_api_key_here
```

### 8. **Telegram Bot API** (Pakistani Channels)
**Purpose**: Monitor Pakistani Telegram channels and groups

**How to Get:**
1. Message [@BotFather](https://t.me/botfather) on Telegram
2. Send `/newbot` command
3. Follow instructions to create bot
4. Get your bot token

**Cost**: Free
**Setup Time**: 2 minutes

```python
# Add to your .env file
TELEGRAM_BOT_TOKEN=your_bot_token_here
```

## 🏛️ Government & Academic APIs

### 9. **World Bank API** (Pakistan Data)
**Purpose**: Economic and demographic data about Pakistan

**How to Get:**
- No API key required
- Direct access to Pakistan data

**Cost**: Free
**Setup Time**: Immediate

```python
# No API key needed - direct access
WORLD_BANK_BASE_URL=https://api.worldbank.org/v2/country/PAK
```

### 10. **News API** (Pakistani News Sources)
**Purpose**: Monitor Pakistani news outlets

**How to Get:**
1. Go to [NewsAPI.org](https://newsapi.org/)
2. Register for free account
3. Get your API key from dashboard

**Cost**: Free: 1,000 requests/month | Pro: $449/month
**Setup Time**: 2 minutes

```python
# Add to your .env file
NEWS_API_KEY=your_api_key_here
```

## 🔧 Setup Instructions

### Step 1: Create Environment File
Create a `.env` file in your project root:

```bash
# Core AI Models
PERSPECTIVE_API_KEY=your_perspective_api_key
OPENAI_API_KEY=your_openai_api_key  # Optional for advanced analysis

# Social Media APIs
TWITTER_BEARER_TOKEN=your_twitter_bearer_token
TWITTER_API_KEY=your_twitter_api_key
TWITTER_API_SECRET=your_twitter_api_secret
REDDIT_CLIENT_ID=your_reddit_client_id
REDDIT_CLIENT_SECRET=your_reddit_client_secret
REDDIT_USER_AGENT=PakistanSecurityMonitor/1.0
YOUTUBE_API_KEY=your_youtube_api_key
TELEGRAM_BOT_TOKEN=your_telegram_bot_token

# OSINT APIs
SHODAN_API_KEY=your_shodan_api_key
VIRUSTOTAL_API_KEY=your_virustotal_api_key
HIBP_API_KEY=your_hibp_api_key

# News & Data APIs
NEWS_API_KEY=your_news_api_key

# Database Configuration
DATABASE_URL=sqlite:///data/dark_watch.db
```

### Step 2: Install Required Packages
```bash
pip install python-dotenv requests tweepy praw shodan virustotal-api
```

### Step 3: Test API Connections
Run this test script to verify all APIs are working:

```python
# test_apis.py
import os
from dotenv import load_dotenv
import requests

load_dotenv()

def test_perspective_api():
    api_key = os.getenv('PERSPECTIVE_API_KEY')
    if not api_key:
        return "❌ Perspective API key not found"
    
    url = f'https://commentanalyzer.googleapis.com/v1alpha1/comments:analyze?key={api_key}'
    data = {
        'requestedAttributes': {'TOXICITY': {}},
        'comment': {'text': 'Test message'}
    }
    
    try:
        response = requests.post(url, json=data)
        if response.status_code == 200:
            return "✅ Perspective API working"
        else:
            return f"❌ Perspective API error: {response.status_code}"
    except Exception as e:
        return f"❌ Perspective API error: {e}"

def test_twitter_api():
    bearer_token = os.getenv('TWITTER_BEARER_TOKEN')
    if not bearer_token:
        return "❌ Twitter Bearer Token not found"
    
    headers = {'Authorization': f'Bearer {bearer_token}'}
    url = 'https://api.twitter.com/2/tweets/search/recent?query=pakistan&max_results=10'
    
    try:
        response = requests.get(url, headers=headers)
        if response.status_code == 200:
            return "✅ Twitter API working"
        else:
            return f"❌ Twitter API error: {response.status_code}"
    except Exception as e:
        return f"❌ Twitter API error: {e}"

# Run tests
print("🔍 Testing API Connections...")
print(test_perspective_api())
print(test_twitter_api())
```

## 💰 Cost Summary

| API | Free Tier | Paid Plan | Priority |
|-----|-----------|-----------|----------|
| Perspective API | 1K requests/day | $1/1K requests | HIGH |
| Twitter API | 500K tweets/month | $100/month | HIGH |
| Reddit API | Free (rate limited) | Free | HIGH |
| Shodan API | 100 queries/month | $59/month | MEDIUM |
| VirusTotal API | 1K requests/day | $180/month | MEDIUM |
| HIBP API | None | $3.50/month | LOW |
| YouTube API | 10K units/day | $0.05/1K units | LOW |
| Telegram API | Free | Free | LOW |
| News API | 1K requests/month | $449/month | LOW |

**Total Monthly Cost (All APIs)**: ~$400/month for full access
**Minimum Viable Cost**: ~$100/month (Twitter + Perspective API)

## 🚀 Quick Start (Free Tier)

To get started immediately with free tiers:

1. **Get Perspective API** (5 minutes) - Core threat detection
2. **Get Reddit API** (2 minutes) - Pakistani community monitoring  
3. **Get Shodan API** (2 minutes) - Basic infrastructure monitoring
4. **Apply for Twitter API** (1-3 days) - Major social media coverage

This gives you a fully functional system for demonstration purposes!

## 🔒 Security Best Practices

1. **Never commit API keys** to version control
2. **Use environment variables** for all sensitive data
3. **Rotate API keys** regularly
4. **Monitor API usage** to avoid unexpected charges
5. **Use rate limiting** to stay within free tiers

## 📞 Support Contacts

- **Perspective API**: [Google Cloud Support](https://cloud.google.com/support)
- **Twitter API**: [Twitter Developer Support](https://developer.twitter.com/en/support)
- **Reddit API**: [Reddit API Support](https://www.reddit.com/dev/api)
- **Shodan API**: [Shodan Support](https://help.shodan.io/)

---

**Note**: Some APIs require approval (especially Twitter). Apply early and have backup plans ready for your demonstration.