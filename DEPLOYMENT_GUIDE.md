# Pakistan Security Monitor - Streamlit Cloud Deployment Guide

## 🚀 Quick Deployment to Streamlit Cloud

This guide will help you deploy the Pakistan Security Monitor dashboard to Streamlit Cloud in just a few minutes.

### Prerequisites

1. **GitHub Account**: You'll need a GitHub account to host your code
2. **Streamlit Cloud Account**: Sign up at [share.streamlit.io](https://share.streamlit.io)
3. **API Keys**: Gather your API keys for various services (optional for basic functionality)

### Step 1: Prepare Your Repository

1. **Fork or Clone** this repository to your GitHub account
2. **Ensure all files are present**:
   - `requirements.txt` ✅ (Already configured)
   - `.streamlit/config.toml` ✅ (Already configured)
   - `.streamlit/secrets.toml` ✅ (Template provided)
   - `src/ui/advanced_dashboard.py` ✅ (Main application)

### Step 2: Deploy to Streamlit Cloud

1. **Go to Streamlit Cloud**: Visit [share.streamlit.io](https://share.streamlit.io)
2. **Sign in** with your GitHub account
3. **Click "New app"**
4. **Configure your app**:
   - **Repository**: Select your forked repository
   - **Branch**: `main` (or your default branch)
   - **Main file path**: `src/ui/advanced_dashboard.py`
   - **App URL**: Choose a custom URL (e.g., `pakistan-security-monitor`)

### Step 3: Configure Secrets (Optional)

If you want to use external APIs, configure your secrets:

1. **In Streamlit Cloud**, go to your app settings
2. **Click "Secrets"**
3. **Copy the contents** from `.streamlit/secrets.toml`
4. **Replace placeholder values** with your actual API keys:

```toml
[database]
DATABASE_URL = "sqlite:///data/security_monitor.db"

[api_keys]
# Replace with your actual API keys
TWITTER_API_KEY = "your_actual_twitter_api_key"
TWITTER_API_SECRET = "your_actual_twitter_api_secret"
# ... add other keys as needed

[app]
ENVIRONMENT = "production"
DEBUG = false
```

### Step 4: Deploy and Test

1. **Click "Deploy"** - Streamlit Cloud will automatically install dependencies
2. **Wait for deployment** (usually 2-5 minutes)
3. **Test your app** - Click the provided URL to access your dashboard
4. **Verify functionality**:
   - ✅ Dashboard loads properly
   - ✅ Metric cards display correctly
   - ✅ Interactive features work
   - ✅ No console errors

## 🔧 Configuration Details

### Dependencies (`requirements.txt`)

The app uses these key dependencies:
- `streamlit==1.28.0` - Main framework
- `pandas==2.2.3` - Data processing
- `plotly==5.17.0` - Interactive charts
- `sqlite3` - Database (built-in)
- Machine learning libraries for threat detection

### App Configuration (`.streamlit/config.toml`)

```toml
[global]
developmentMode = false

[server]
headless = true
enableCORS = false

[theme]
primaryColor = "#FF6B6B"
backgroundColor = "#0E1117"
secondaryBackgroundColor = "#262730"
textColor = "#FAFAFA"
```

## 🎨 Features Included

### ✨ Interactive Dashboard
- **Auto-refresh functionality** - Real-time data updates
- **Interactive metric cards** - Click for detailed information
- **Filter options** - Customize data views
- **Responsive design** - Works on all devices

### 🛡️ Security Features
- **No hardcoded API keys** - All secrets managed via Streamlit Cloud
- **Environment-based configuration** - Production-ready setup
- **Secure database handling** - SQLite with proper error handling

### 📊 Data Visualization
- **Real-time metrics** - Live threat monitoring
- **Interactive charts** - Plotly-powered visualizations
- **Consistent UI** - Fixed styling issues between loads
- **Mobile-friendly** - Responsive design

## 🚨 Troubleshooting

### Common Issues

1. **App won't start**:
   - Check `requirements.txt` for dependency conflicts
   - Verify main file path is correct: `src/ui/advanced_dashboard.py`

2. **Missing data**:
   - The app works with sample data by default
   - Add API keys in secrets for live data

3. **Styling issues**:
   - Clear browser cache
   - Check if `.streamlit/config.toml` is properly configured

4. **Performance issues**:
   - Disable auto-refresh if not needed
   - Check Streamlit Cloud resource limits

### Getting Help

- **Streamlit Documentation**: [docs.streamlit.io](https://docs.streamlit.io)
- **Community Forum**: [discuss.streamlit.io](https://discuss.streamlit.io)
- **GitHub Issues**: Create an issue in your repository

## 🎯 Next Steps

After successful deployment:

1. **Customize the dashboard** - Add your own data sources
2. **Configure API integrations** - Add real-time data feeds
3. **Set up monitoring** - Track app performance
4. **Share with stakeholders** - Distribute the app URL

## 📱 Mobile Optimization

The dashboard is fully responsive and works great on:
- 📱 Mobile phones
- 📱 Tablets
- 💻 Desktop computers
- 🖥️ Large displays

## 🔒 Security Best Practices

- ✅ No API keys in code
- ✅ Environment-based configuration
- ✅ Secure secret management
- ✅ Production-ready settings
- ✅ Error handling and logging

---

**🎉 Congratulations!** Your Pakistan Security Monitor is now live on Streamlit Cloud!

**App URL**: `https://your-app-name.streamlit.app`

Share this URL with your team and stakeholders to provide them with real-time security monitoring capabilities.