# 🚀 Running Guide - Pakistan Security Monitor

## Quick Start

### Prerequisites
- Python 3.11 or higher
- Virtual environment activated
- All dependencies installed

### Launch the Application
```bash
# Recommended: Use the main entry point
streamlit run main.py

# Alternative: Direct dashboard launch
streamlit run src/ui/advanced_dashboard.py
```

The application will be available at: **http://localhost:8502**

## 🏗️ New Modular Architecture

The application has been restructured for better maintainability:

```
src/
├── core/                    # Business logic
│   └── threat_detection_engine.py
├── data/                    # Data management
│   ├── database_manager.py
│   ├── synthetic_data_generator.py
│   └── web_crawler.py
└── ui/                      # User interface
    └── advanced_dashboard.py
```

## 📊 Dashboard Features

### 1. Overview Page
- **System Status**: Real-time health indicators
- **Key Metrics**: Critical alerts, detection accuracy, 24h activity
- **Threat Distribution**: Visual breakdown by severity and platform
- **Recent Alerts**: Latest critical security findings

### 2. Real-time Monitoring
- **Live Threat Feed**: Auto-refreshing threat detection
- **Platform Filters**: Filter by Twitter, Reddit, News, etc.
- **Threat Level Filters**: Focus on specific severity levels
- **Geographic Filtering**: Location-based threat analysis

### 3. Historical Analysis
- **Date Range Selection**: Analyze specific time periods
- **Search Functionality**: Find specific threats or keywords
- **Trend Visualization**: Threat patterns over time
- **Export Capabilities**: Download analysis results

### 4. Manual Review
- **Pending Threats**: Human verification queue
- **Review Actions**: Confirm, mark false positive, or escalate
- **Audit Trail**: Track all manual review decisions
- **Batch Processing**: Handle multiple threats efficiently

### 5. System Configuration
- **Keyword Management**: Add/remove security keywords
- **Threshold Settings**: Adjust confidence levels
- **Alert Configuration**: Set up notification preferences
- **Performance Tuning**: Optimize system parameters

## 🔧 Configuration Options

### Environment Variables (.env)
```bash
# Database settings
DATABASE_PATH=data/pakistan_security.db

# Analysis settings
CONFIDENCE_THRESHOLD=0.7
AUTO_ANALYSIS=true
BATCH_SIZE=100

# Alert settings
ALERT_THRESHOLD=0.8
EMAIL_ALERTS=false
```

### System Settings (via UI)
- **Confidence Threshold**: 0.1 - 1.0 (default: 0.7)
- **Auto Analysis**: Enable/disable automatic threat detection
- **Batch Size**: Number of items processed per batch
- **Alert Frequency**: How often to check for new threats

## 📈 Performance Monitoring

### Key Metrics to Watch
- **Processing Speed**: Items analyzed per minute
- **Database Size**: Total records and growth rate
- **Memory Usage**: System resource consumption
- **Response Time**: Dashboard loading and query speeds

### Optimization Tips
1. **Database Maintenance**: Regular cleanup of old records
2. **Batch Processing**: Adjust batch size based on system capacity
3. **Caching**: Enable caching for frequently accessed data
4. **Resource Monitoring**: Keep an eye on CPU and memory usage

## 🛠️ Troubleshooting

### Common Issues

#### Dashboard Won't Load
```bash
# Check if the server is running
# Look for error messages in terminal
# Verify database connectivity
python -c "from src.data.database_manager import SecurityDatabaseManager; db = SecurityDatabaseManager(); print('Database OK')"
```

#### Import Errors
```bash
# Ensure you're in the project root directory
# Check Python path includes src/
# Verify all dependencies are installed
pip install -r requirements.txt
```

#### Database Issues
```bash
# Check database file exists
ls -la data/pakistan_security.db

# Test database connection
python query_db.py
```

#### Performance Issues
- Reduce batch size in configuration
- Clear browser cache
- Restart the application
- Check available system memory

### Log Files
- **Application Logs**: Check terminal output
- **Database Logs**: Look for SQL errors
- **System Logs**: Monitor resource usage

## 🔒 Security Best Practices

### Data Protection
- Database is stored locally
- No external data transmission
- Anonymized processing
- Secure connection handling

### Access Control
- Run on localhost only (default)
- No authentication required for local use
- Consider adding authentication for production

### Privacy Compliance
- No personal data collection
- Public data sources only
- Transparent processing methods
- User consent for data usage

## 🚀 Production Deployment

### Scaling Considerations
- **Database**: Consider PostgreSQL for larger datasets
- **Caching**: Implement Redis for better performance
- **Load Balancing**: Use multiple instances for high traffic
- **Monitoring**: Set up comprehensive logging and alerting

### Security Hardening
- Enable HTTPS
- Implement authentication
- Set up firewall rules
- Regular security updates

### Backup Strategy
- Daily database backups
- Configuration file versioning
- Log file rotation
- Disaster recovery plan

## 📊 Data Management

### Database Schema
- **social_media_comments**: Main threat data
- **threat_keywords**: Security patterns
- **threat_analysis_results**: Analysis outcomes
- **manual_reviews**: Human verification
- **system_alerts**: Critical notifications

### Data Retention
- Configure automatic cleanup
- Archive old records
- Maintain performance
- Comply with regulations

## 🔄 Updates and Maintenance

### Regular Tasks
- Update dependencies
- Clean database
- Review system logs
- Monitor performance

### Version Updates
- Backup current system
- Test in development
- Deploy incrementally
- Monitor for issues

## 📞 Support

### Getting Help
1. Check this guide first
2. Review error messages
3. Check log files
4. Test with minimal configuration

### Reporting Issues
- Include error messages
- Describe steps to reproduce
- Provide system information
- Share relevant log entries

---

## 🎯 Next Steps

After successfully running the application:

1. **Explore the Dashboard**: Navigate through all sections
2. **Configure Settings**: Adjust thresholds and preferences
3. **Review Sample Data**: Understand the threat analysis
4. **Test Manual Review**: Practice the human verification workflow
5. **Monitor Performance**: Watch system metrics and optimize

---

*Last Updated: December 2024*
*Version: 2.0 (Modular Architecture)*
*Status: Production Ready*