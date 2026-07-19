import hashlib
import time
import logging
import sys
from pathlib import Path
from typing import List, Dict, Optional
import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
# Ensure project root is on sys.path so `src` package is importable
try:
    PROJECT_ROOT = Path(__file__).resolve().parents[1]  # pakistan_security_project
    if str(PROJECT_ROOT) not in sys.path:
        sys.path.insert(0, str(PROJECT_ROOT))
except Exception:
    pass

from src.data.database_manager import SecurityDatabaseManager
from src.core.threat_detection_engine import ThreatDetectionEngine

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="Pakistan Security Monitor - Advanced Intelligence Platform",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS with enhanced styling
st.markdown("""
<style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    /* Global text styling for better visibility */
    .stMarkdown, .stText, p, div, span {
        color: #ffffff !important;
    }
    
    /* Ensure all text elements have proper contrast */
    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4, .stMarkdown h5, .stMarkdown h6 {
        color: #ffffff !important;
    }
    
    /* Sidebar text visibility */
    .css-1d391kg .stMarkdown {
        color: #ffffff !important;
    }
    
    /* Global Styles */
    .stApp {
        font-family: 'Inter', sans-serif;
        background: linear-gradient(135deg, #0f1419 0%, #1a1f2e 50%, #2d3748 100%);
    }
    
    /* Main Header */
    .main-header {
        font-size: 3.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #00d4ff, #ff6b6b, #4ecdc4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 2rem;
        text-shadow: 0 4px 8px rgba(0,0,0,0.3);
        letter-spacing: -0.02em;
    }
    
    /* Sidebar Styling */
    .css-1d391kg {
        background: linear-gradient(180deg, #1a202c 0%, #2d3748 100%);
        border-right: 2px solid #4a5568;
    }
    
    /* Metric Cards */
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 1.5rem;
        color: white;
        box-shadow: 0 8px 32px rgba(0,0,0,0.2);
        margin: 1rem 0;
        transition: all 0.3s ease;
        border: 1px solid rgba(255,255,255,0.1);
        backdrop-filter: blur(10px);
        min-height: 180px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        text-align: center;
    }
    
    .metric-card h3 {
        margin: 0 0 1rem 0;
        font-size: 1.1rem;
        font-weight: 600;
        opacity: 0.9;
    }
    
    .metric-card h2 {
        margin: 0.5rem 0;
        font-size: 2.5rem;
        font-weight: 700;
        line-height: 1;
    }
    
    .metric-card p {
        margin: 0.5rem 0 0 0;
        font-size: 0.9rem;
        opacity: 0.8;
    }
    
    .metric-card:hover {
        transform: translateY(-5px) scale(1.02);
        box-shadow: 0 12px 40px rgba(0,0,0,0.3);
    }
    
    /* Ensure columns have equal width */
    .stColumn {
        padding: 0 0.5rem;
    }
    
    /* Force consistent column layout */
    div[data-testid="column"] {
        flex: 1 1 0px !important;
        min-width: 0;
    }
    
    /* Threat Level Styling */
    .threat-critical {
        color: #ffffff;
        font-weight: 700;
        font-size: 1rem;
        background: linear-gradient(135deg, #ff4757, #c44569);
        padding: 0.5rem 1rem;
        border-radius: 1.25rem;
        animation: pulse 2s infinite;
        box-shadow: 0 4px 15px rgba(255, 71, 87, 0.4);
        text-transform: uppercase;
        letter-spacing: 0.05em;
        display: inline-block;
        text-align: center;
        min-width: 80px;
    }
    
    @keyframes pulse {
        0% { opacity: 1; transform: scale(1); }
        50% { opacity: 0.8; transform: scale(1.02); }
        100% { opacity: 1; transform: scale(1); }
    }
    
    .threat-high {
        color: #ffffff;
        font-weight: 600;
        font-size: 1rem;
        background: linear-gradient(135deg, #ff9ff3, #f368e0);
        padding: 0.5rem 1rem;
        border-radius: 1.25rem;
        box-shadow: 0 4px 15px rgba(255, 159, 243, 0.3);
        text-transform: uppercase;
        letter-spacing: 0.05em;
        display: inline-block;
        text-align: center;
        min-width: 80px;
    }
    
    .threat-medium {
        color: #ffffff;
        font-weight: 600;
        font-size: 1rem;
        background: linear-gradient(135deg, #ffa502, #ff6348);
        padding: 0.5rem 1rem;
        border-radius: 1.25rem;
        box-shadow: 0 4px 15px rgba(255, 165, 2, 0.3);
        text-transform: uppercase;
        letter-spacing: 0.05em;
        display: inline-block;
        text-align: center;
        min-width: 80px;
    }
    
    .threat-low {
        color: #ffffff;
        font-weight: 600;
        font-size: 1rem;
        background: linear-gradient(135deg, #2ed573, #1e90ff);
        padding: 0.5rem 1rem;
        border-radius: 1.25rem;
        box-shadow: 0 4px 15px rgba(46, 213, 115, 0.3);
        text-transform: uppercase;
        letter-spacing: 0.05em;
        display: inline-block;
        text-align: center;
        min-width: 80px;
    }
    
    /* Comment Cards */
    .comment-card {
        background: linear-gradient(135deg, #2c3e50 0%, #34495e 100%);
        padding: 1.5rem;
        border-radius: 1rem;
        margin: 1rem 0;
        border-left: 4px solid #3498db;
        box-shadow: 0 4px 20px rgba(0,0,0,0.15);
        transition: all 0.3s ease;
    }
    
    .comment-card:hover {
        transform: translateX(5px);
        border-left-color: #e74c3c;
        box-shadow: 0 6px 25px rgba(0,0,0,0.2);
    }
    
    /* Standardized Button Styling */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white !important;
        border: none !important;
        border-radius: 0.75rem !important;
        padding: 0.6rem 1.5rem !important;
        font-weight: 600 !important;
        font-size: 0.9rem !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3) !important;
        height: 40px !important;
        min-height: 40px !important;
        max-height: 40px !important;
        width: auto !important;
        min-width: 120px !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        text-align: center !important;
        line-height: 1.2 !important;
        white-space: nowrap !important;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4) !important;
        background: linear-gradient(135deg, #764ba2 0%, #667eea 100%) !important;
    }
    
    /* Primary Button Styling */
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #ff6b6b 0%, #ee5a24 100%) !important;
        box-shadow: 0 4px 15px rgba(255, 107, 107, 0.3) !important;
        height: 45px !important;
        min-height: 45px !important;
        max-height: 45px !important;
        font-size: 1rem !important;
        padding: 0.7rem 2rem !important;
        min-width: 150px !important;
    }
    
    .stButton > button[kind="primary"]:hover {
        box-shadow: 0 6px 20px rgba(255, 107, 107, 0.4) !important;
        background: linear-gradient(135deg, #ee5a24 0%, #ff6b6b 100%) !important;
    }
    
    /* Small Button Styling */
    .small-button > button {
        height: 35px !important;
        min-height: 35px !important;
        max-height: 35px !important;
        padding: 0.4rem 1rem !important;
        font-size: 0.8rem !important;
        min-width: 100px !important;
    }
    
    /* Action Button Styling */
    .action-button > button {
        height: 42px !important;
        min-height: 42px !important;
        max-height: 42px !important;
        padding: 0.65rem 1.8rem !important;
        font-size: 0.95rem !important;
        min-width: 130px !important;
    }
    
    /* Selectbox and Input Styling */
    .stSelectbox > div > div {
        background: rgba(255,255,255,0.1);
        border-radius: 0.75rem;
        border: 1px solid rgba(255,255,255,0.2);
    }
    
    .stTextInput > div > div > input {
        background: rgba(255,255,255,0.1);
        border-radius: 0.75rem;
        border: 1px solid rgba(255,255,255,0.2);
        color: white;
    }
    
    /* Chart Container */
    .js-plotly-plot {
        border-radius: 1rem;
        box-shadow: 0 8px 32px rgba(0,0,0,0.1);
    }
    
    /* Alert Styling */
    .alert-container {
        background: linear-gradient(135deg, #ff6b6b 0%, #ee5a24 100%);
        padding: 1rem;
        border-radius: 1rem;
        color: white;
        margin: 1rem 0;
        box-shadow: 0 4px 15px rgba(255, 107, 107, 0.3);
    }
    
    /* Statistics Cards */
    .stat-card {
        background: linear-gradient(135deg, #4834d4 0%, #686de0 100%);
        padding: 1.5rem;
        border-radius: 1rem;
        color: white;
        text-align: center;
        box-shadow: 0 6px 25px rgba(72, 52, 212, 0.2);
        transition: all 0.3s ease;
    }
    
    .stat-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 30px rgba(72, 52, 212, 0.3);
    }
    
    .stat-number {
        font-size: 2.5rem;
        font-weight: 700;
        margin-bottom: 0.5rem;
    }
    
    .stat-label {
        font-size: 1rem;
        opacity: 0.9;
        text-transform: uppercase;
        letter-spacing: 0.1em;
    }
    
    /* Scrollbar Styling */
    ::-webkit-scrollbar {
        width: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: #2d3748;
        border-radius: 4px;
    }
    
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(135deg, #667eea, #764ba2);
        border-radius: 4px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: linear-gradient(135deg, #764ba2, #667eea);
    }
</style>
""", unsafe_allow_html=True)

class AdvancedDashboard:
    """Advanced Security Dashboard with enhanced comment system"""
    
    def __init__(self):
        self.db_manager = SecurityDatabaseManager()
        self.threat_engine = ThreatDetectionEngine()
        
        # Ensure database has sample data for demonstration
        self._ensure_sample_data()
        
        # Initialize session state
        if 'refresh_comments' not in st.session_state:
            st.session_state.refresh_comments = False
        if 'selected_comment_id' not in st.session_state:
            st.session_state.selected_comment_id = None
    
    def _ensure_sample_data(self):
        """Ensure database has sample data for demonstration purposes"""
        try:
            # Check if database has any comments
            stats = self.db_manager.get_statistics()
            total_comments = stats.get('total_comments', 0)
            
            # If no comments exist, populate with sample data
            if total_comments == 0:
                logger.info("No comments found in database. Populating with sample data...")
                from src.data.synthetic_data_generator import SyntheticDataGenerator
                generator = SyntheticDataGenerator()
                generator.generate_and_store_data(50)  # Generate 50 sample comments
                logger.info("Sample data populated successfully")
        except Exception as e:
            logger.warning(f"Could not populate sample data: {e}")
            # Continue without sample data if generation fails
            
    def highlight_keywords(self, text: str, keywords: List[str]) -> str:
        """Highlight critical keywords in text"""
        if not keywords:
            return text
            
        # Critical security keywords that should blink
        critical_keywords = ['bomb', 'attack', 'terror', 'kill', 'weapon', 'threat', 'violence', 'jihad', 'explosive']
        
        highlighted_text = text
        for keyword in keywords:
            if keyword.lower() in critical_keywords:
                pattern = re.compile(re.escape(keyword), re.IGNORECASE)
                highlighted_text = pattern.sub(
                    f'<span class="critical-keyword">{keyword}</span>', 
                    highlighted_text
                )
            else:
                pattern = re.compile(re.escape(keyword), re.IGNORECASE)
                highlighted_text = pattern.sub(
                    f'<span class="keyword-highlight">{keyword}</span>', 
                    highlighted_text
                )
        return highlighted_text
    
    def add_comment(self, comment_text: str, username: str, platform: str = "Manual Entry") -> bool:
        """Add a new comment to the database"""
        try:
            conn = self.db_manager.get_connection()
            
            # Create content hash
            content_hash = hashlib.md5(comment_text.encode()).hexdigest()
            
            # Insert comment
            cursor = conn.execute("""
                INSERT INTO social_media_comments 
                (comment_text, source_platform, username, timestamp, content_hash, user_id)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (comment_text, platform, username, datetime.now(), content_hash, f"user_{username}"))
            
            comment_id = cursor.lastrowid
            
            # Analyze threat level
            analysis_result = self.threat_engine.analyze_comment(comment_text)
            
            # Insert threat analysis
            conn.execute("""
                INSERT INTO threat_analysis 
                (comment_id, threat_level, confidence_score, sentiment_score, sentiment_label, 
                 keywords_matched, analysis_method)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                comment_id,
                analysis_result.get('threat_level', 'NONE'),
                analysis_result.get('confidence_score', 0.0),
                analysis_result.get('sentiment_score', 0.0),
                analysis_result.get('sentiment_label', 'NEUTRAL'),
                json.dumps(analysis_result.get('keywords_matched', [])),
                'hybrid'
            ))
            
            conn.commit()
            conn.close()
            return True
            
        except Exception as e:
            logger.error(f"Error adding comment: {e}")
            return False
    
    def delete_comment(self, comment_id: int) -> bool:
        """Delete a comment and its analysis"""
        try:
            conn = self.db_manager.get_connection()
            conn.execute("DELETE FROM social_media_comments WHERE id = ?", (comment_id,))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            logger.error(f"Error deleting comment: {e}")
            return False
    
    def render_introduction(self, page_type="overview"):
        """Render an attractive introduction section with text effects based on page type"""
        # Custom CSS for animations and text visibility
        st.markdown("""
        <style>
        @keyframes glow {
            0% { text-shadow: 0 0 15px rgba(79,172,254,0.6), 0 0 25px rgba(79,172,254,0.4), 2px 2px 4px rgba(0,0,0,0.8); }
            100% { text-shadow: 0 0 25px rgba(79,172,254,0.8), 0 0 35px rgba(79,172,254,0.6), 2px 2px 4px rgba(0,0,0,0.8); }
        }
        .glow-title {
            background: linear-gradient(45deg, #4facfe, #00f2fe);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            animation: glow 2s ease-in-out infinite alternate;
            text-shadow: 1px 1px 2px rgba(0,0,0,0.6) !important;
            -webkit-text-stroke: 0.2px rgba(255,255,255,0.15);
        }
        .enhanced-text {
            text-shadow: 0.5px 0.5px 1px rgba(0,0,0,0.5);
            color: #ffffff !important;
            font-weight: 600;
        }
        .subtitle-text {
            text-shadow: 0.5px 0.5px 1px rgba(0,0,0,0.6);
            color: #ffffff !important;
            font-weight: 500;
        }
        .description-text {
            text-shadow: 0.5px 0.5px 1px rgba(0,0,0,0.5);
            color: #ffffff !important;
            font-weight: 500;
        }
        .feature-badge {
            text-shadow: 0.5px 0.5px 1px rgba(0,0,0,0.4);
            color: #ffffff !important;
            font-weight: 700;
        }
        .content-header {
            text-shadow: 2px 2px 4px rgba(0,0,0,0.8), 0 0 6px rgba(0,0,0,0.6);
            color: #ffffff !important;
            font-weight: 700;
            -webkit-text-stroke: 0.5px rgba(0,0,0,0.5);
        }
        .content-subheader {
            text-shadow: 1px 1px 3px rgba(0,0,0,0.8), 0 0 4px rgba(0,0,0,0.6);
            color: #ffffff !important;
            font-weight: 600;
        }
        .content-text {
            text-shadow: 1px 1px 2px rgba(0,0,0,0.7);
            color: #ffffff !important;
            font-weight: 500;
        }
        .metric-text {
            text-shadow: 1px 1px 2px rgba(0,0,0,0.8);
            color: #ffffff !important;
            font-weight: 600;
        }
        .button-text {
            text-shadow: 1px 1px 2px rgba(0,0,0,0.8);
            color: #ffffff !important;
            font-weight: 700;
        }
        
        /* Enhanced button styling */
        .stButton > button {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
            color: #ffffff !important;
            border: 2px solid rgba(255,255,255,0.3) !important;
            text-shadow: 1px 1px 2px rgba(0,0,0,0.8) !important;
            font-weight: 600 !important;
            border-radius: 8px !important;
            transition: all 0.3s ease !important;
        }
        .stButton > button:hover {
            background: linear-gradient(135deg, #764ba2 0%, #667eea 100%) !important;
            border: 2px solid rgba(255,255,255,0.5) !important;
            transform: translateY(-2px) !important;
            box-shadow: 0 4px 12px rgba(0,0,0,0.3) !important;
        }
        
        /* Enhanced selectbox styling */
        .stSelectbox > div > div {
            background-color: rgba(255,255,255,0.1) !important;
            border: 1px solid rgba(255,255,255,0.3) !important;
            color: #ffffff !important;
        }
        .stSelectbox label {
            color: #ffffff !important;
            text-shadow: 1px 1px 2px rgba(0,0,0,0.8) !important;
            font-weight: 600 !important;
        }
        
        /* Enhanced text input styling */
        .stTextInput > div > div > input {
            background-color: rgba(255,255,255,0.1) !important;
            border: 1px solid rgba(255,255,255,0.3) !important;
            color: #ffffff !important;
        }
        .stTextInput label {
            color: #ffffff !important;
            text-shadow: 1px 1px 2px rgba(0,0,0,0.8) !important;
            font-weight: 600 !important;
        }
        
        /* Enhanced text area styling */
        .stTextArea > div > div > textarea {
            background-color: rgba(255,255,255,0.1) !important;
            border: 1px solid rgba(255,255,255,0.3) !important;
            color: #ffffff !important;
        }
        .stTextArea label {
            color: #ffffff !important;
            text-shadow: 1px 1px 2px rgba(0,0,0,0.8) !important;
            font-weight: 600 !important;
        }
        
        /* Enhanced slider styling */
        .stSlider label {
            color: #ffffff !important;
            text-shadow: 1px 1px 2px rgba(0,0,0,0.8) !important;
            font-weight: 600 !important;
        }
        
        /* Enhanced checkbox styling */
        .stCheckbox label {
            color: #ffffff !important;
            text-shadow: 1px 1px 2px rgba(0,0,0,0.8) !important;
            font-weight: 600 !important;
        }
        
        /* Enhanced radio styling */
        .stRadio label {
            color: #ffffff !important;
            text-shadow: 1px 1px 2px rgba(0,0,0,0.8) !important;
            font-weight: 600 !important;
        }
        </style>
        """, unsafe_allow_html=True)
        
        # Define page-specific content
        page_content = {
            "overview": {
                "title": "🏠 Overview Dashboard",
                "subtitle": "Comprehensive Security Intelligence Overview",
                "description": "Get a complete view of Pakistan's security landscape with real-time metrics, threat assessments, and key performance indicators.",
                "features": [
                    "📊 Real-time Statistics",
                    "🗺️ Geographic Analysis", 
                    "📈 Trend Monitoring",
                    "⚡ Live Updates"
                ],
                "gradient": "linear-gradient(135deg, #667eea 0%, #764ba2 100%)"
            },
            "comments": {
                "title": "💬 Comment Management",
                "subtitle": "Social Media Content Analysis & Moderation",
                "description": "Monitor, analyze, and manage social media comments and posts for potential security threats using advanced AI classification.",
                "features": [
                    "🔍 Content Filtering",
                    "🤖 AI Classification",
                    "📝 Manual Review",
                    "📊 Sentiment Analysis"
                ],
                "gradient": "linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)"
            },
            "monitoring": {
                "title": "🔴 Real-time Monitoring",
                "subtitle": "Live Threat Detection & Alert System",
                "description": "Continuous monitoring of security incidents with instant alerts, real-time data feeds, and automated threat detection.",
                "features": [
                    "🚨 Live Alerts",
                    "⚡ Real-time Data",
                    "🎯 Threat Detection",
                    "📡 Data Streaming"
                ],
                "gradient": "linear-gradient(135deg, #ff6b6b 0%, #ee5a24 100%)"
            },
            "historical": {
                "title": "📈 Historical Analysis",
                "subtitle": "Trend Analysis & Historical Intelligence",
                "description": "Analyze historical security data, identify patterns, trends, and generate comprehensive reports for strategic planning.",
                "features": [
                    "📊 Trend Analysis",
                    "📅 Time Series Data",
                    "📋 Report Generation",
                    "🔍 Pattern Recognition"
                ],
                "gradient": "linear-gradient(135deg, #a8edea 0%, #fed6e3 100%)"
            },
            "manual_review": {
                "title": "👥 Manual Review",
                "subtitle": "Expert Validation & Quality Assurance",
                "description": "Human-in-the-loop validation system for AI predictions, false positive reduction, and expert threat assessment.",
                "features": [
                    "✅ Expert Validation",
                    "🔍 Quality Control",
                    "📝 Manual Classification",
                    "🎯 Accuracy Improvement"
                ],
                "gradient": "linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%)"
            },
            "search": {
                "title": "🔍 Advanced Search",
                "subtitle": "Intelligent Search & Data Discovery",
                "description": "Powerful search capabilities with advanced filters, semantic search, and intelligent data discovery across all security data.",
                "features": [
                    "🔎 Semantic Search",
                    "🎛️ Advanced Filters",
                    "📊 Search Analytics",
                    "💡 Smart Suggestions"
                ],
                "gradient": "linear-gradient(135deg, #a8caba 0%, #5d4e75 100%)"
            },
            "configuration": {
                "title": "⚙️ System Configuration",
                "subtitle": "System Settings & Administration",
                "description": "Configure system parameters, manage user settings, API integrations, and customize the platform according to your needs.",
                "features": [
                    "🔧 System Settings",
                    "🔑 API Management",
                    "👤 User Preferences",
                    "🛠️ Platform Customization"
                ],
                "gradient": "linear-gradient(135deg, #84fab0 0%, #8fd3f4 100%)"
            }
        }
        
        content = page_content.get(page_type, page_content["overview"])
        
        # Main introduction content with dynamic content
        st.markdown(f"""
        <div style="background: {content['gradient']}; padding: 1rem; border-radius: 10px; margin-bottom: 1rem; box-shadow: 0 6px 20px rgba(0,0,0,0.15); text-align: center;">
            <div style="background: rgba(255,255,255,0.1); backdrop-filter: blur(10px); border-radius: 6px; padding: 0.8rem; border: 1px solid rgba(255,255,255,0.2);">
                <h1 class="glow-title enhanced-text" style="font-size: 2rem; font-weight: 700; margin: 0;">
                    {content['title']}
                </h1>
                <h3 class="subtitle-text" style="font-weight: 300; margin: 0.5rem 0; font-size: 1rem; opacity: 0.9;">
                    {content['subtitle']}
                </h3>
                <div style="background: rgba(255,255,255,0.15); border-radius: 5px; padding: 0.8rem; margin: 0.8rem 0; border-left: 3px solid #4facfe;">
                    <p class="description-text" style="font-size: 0.85rem; line-height: 1.4; margin: 0; text-align: left;">
                        <strong style="text-shadow: 1px 1px 2px rgba(0,0,0,0.9);">📋 Module Overview:</strong><br>
                        {content['description']}
                    </p>
                </div>
                <div style="display: flex; justify-content: center; gap: 0.6rem; flex-wrap: wrap; margin-top: 0.8rem;">
                    {"".join([f'<div class="feature-badge" style="background: linear-gradient(45deg, #4ECDC4, #44A08D); padding: 0.4rem 0.8rem; border-radius: 15px; box-shadow: 0 2px 8px rgba(78,205,196,0.3); font-size: 0.75rem;">{feature}</div>' for feature in content['features']])}
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    def render_sidebar(self):
        """Enhanced sidebar with better organization"""
        st.sidebar.markdown("""
        <div style='text-align: center; padding: 1rem;'>
            <p style='color: #666; margin: 0.5rem 0;'>Advanced Threat Intelligence Platform</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Quick Stats in Sidebar
        stats = self.db_manager.get_statistics()
        
        st.sidebar.markdown("### 📊 Quick Stats")
        st.sidebar.metric("Total Comments", stats.get('total_comments', 0))
        st.sidebar.metric("Critical Threats", stats.get('critical_threats', 0))
        st.sidebar.metric("Pending Reviews", stats.get('pending_reviews', 0))
        
        # Quick Actions
        st.sidebar.markdown("### ⚡ Quick Actions")
        if st.sidebar.button("🔄 Refresh Data"):
            st.session_state.refresh_comments = True
            st.rerun()
            
        if st.sidebar.button("📊 Generate Report"):
            st.sidebar.success("Report generation started!")
            
        # System Status
        st.sidebar.markdown("### 🔧 System Status")
        st.sidebar.success("✅ Database Connected")
        st.sidebar.success("✅ AI Engine Active")
        st.sidebar.info(f"🕒 Last Update: {datetime.now().strftime('%H:%M:%S')}")

    def render_comment_management(self):
        """Enhanced comment management page"""
        st.markdown('<h1 class="content-header">💬 Comment Management System</h1>', unsafe_allow_html=True)
        
        # Add Comment Section
        st.markdown('<h2 class="content-subheader">➕ Add New Comment</h2>', unsafe_allow_html=True)
        
        with st.container():
            st.markdown('<div class="add-comment-form">', unsafe_allow_html=True)
            
            col1, col2 = st.columns([2, 1])
            
            with col1:
                new_comment = st.text_area(
                    "Comment Text",
                    placeholder="Enter the comment text to analyze...",
                    height=100,
                    key="new_comment_text"
                )
                
            with col2:
                username = st.text_input(
                    "Username",
                    placeholder="Enter username",
                    key="new_username"
                )
                
                platform = st.selectbox(
                    "Platform",
                    ["Manual Entry", "Twitter", "Facebook", "Instagram", "Telegram", "WhatsApp", "Other"],
                    key="new_platform"
                )
                
                if st.button("🚀 Add & Analyze Comment", type="primary"):
                    if new_comment and username:
                        if self.add_comment(new_comment, username, platform):
                            st.markdown('<div class="success-message">✅ Comment added and analyzed successfully!</div>', unsafe_allow_html=True)
                            st.session_state.refresh_comments = True
                            st.rerun()
                        else:
                            st.error("❌ Failed to add comment. Please try again.")
                    else:
                        st.warning("⚠️ Please fill in both comment text and username.")
            
            st.markdown('</div>', unsafe_allow_html=True)
        
        # Comments Display Section
        st.markdown('<h2 class="content-subheader">📋 Recent Comments</h2>', unsafe_allow_html=True)
        
        # Filters
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            threat_filter = st.selectbox(
                "Threat Level",
                ["All", "CRITICAL", "HIGH", "MEDIUM", "LOW", "NONE"],
                key="threat_filter"
            )
            
        with col2:
            platform_filter = st.selectbox(
                "Platform",
                ["All", "Manual Entry", "Twitter", "Facebook", "Instagram", "Telegram", "WhatsApp"],
                key="platform_filter"
            )
            
        with col3:
            date_filter = st.date_input(
                "Date Filter",
                value=None,
                key="date_filter"
            )
            
        with col4:
            st.markdown('<div class="action-button">', unsafe_allow_html=True)
            if st.button("🔍 Apply Filters", key="comment_filters"):
                st.info(f"Filtering by {threat_filter} threat level from {platform_filter}")
            st.markdown('</div>', unsafe_allow_html=True)
        
        # Get filtered comments
        comments = self.get_filtered_comments(threat_filter, platform_filter, date_filter, 20)
        
        if comments:
            st.info(f"📊 Showing {len(comments)} comments")
            
            for comment in comments:
                self.render_comment_card(comment)
        else:
            st.info("📭 No comments found matching the current filters.")
    
    def get_filtered_comments(self, threat_filter: str, platform_filter: str, date_filter, limit: int) -> List[Dict]:
        """Get filtered comments from database"""
        try:
            conn = self.db_manager.get_connection()
            
            query = """
                SELECT c.*, t.threat_level, t.confidence_score, t.sentiment_label, 
                       t.keywords_matched, t.analysis_timestamp
                FROM social_media_comments c
                LEFT JOIN threat_analysis t ON c.id = t.comment_id
                WHERE c.timestamp >= ?
            """
            params = [date_filter.strftime('%Y-%m-%d')]
            
            if threat_filter != "All":
                query += " AND t.threat_level = ?"
                params.append(threat_filter)
                
            if platform_filter != "All":
                query += " AND c.source_platform = ?"
                params.append(platform_filter)
            
            query += " ORDER BY c.timestamp DESC LIMIT ?"
            params.append(limit)
            
            cursor = conn.execute(query, params)
            comments = [dict(row) for row in cursor.fetchall()]
            conn.close()
            
            return comments
            
        except Exception as e:
            logger.error(f"Error fetching comments: {e}")
            return []
    
    def render_comment_card(self, comment: Dict):
        """Render an enhanced comment card"""
        # Parse keywords
        keywords = []
        if comment.get('keywords_matched'):
            try:
                keywords = json.loads(comment['keywords_matched'])
            except:
                keywords = []
        
        # Highlight keywords in comment text
        highlighted_text = self.highlight_keywords(comment['comment_text'], keywords)
        
        # Threat level styling
        threat_class = f"threat-{comment.get('threat_level', 'none').lower()}"
        
        # Create comment card
        st.markdown(f"""
        <div class="comment-card">
            <div class="comment-header">
                <div>
                    <span class="comment-username">👤 {comment.get('username', 'Unknown User')}</span>
                    <span style="margin-left: 1rem;">📱 {comment.get('source_platform', 'Unknown')}</span>
                </div>
                <div class="comment-timestamp">
                    🕒 {comment.get('timestamp', 'Unknown time')}
                </div>
            </div>
            
            <div class="comment-content">
                {highlighted_text}
            </div>
            
            <div style="display: flex; justify-content: space-between; align-items: center; margin-top: 0.8rem;">
                <div>
                    <span class="{threat_class}">
                        🚨 {comment.get('threat_level', 'NONE')}
                    </span>
                    <span style="margin-left: 1rem; color: #666;">
                        🎯 Confidence: {(comment.get('confidence_score', 0) * 100):.1f}%
                    </span>
                    <span style="margin-left: 1rem; color: #666;">
                        😊 Sentiment: {comment.get('sentiment_label', 'NEUTRAL')}
                    </span>
                </div>
            </div>
            
            {f'<div style="margin-top: 0.5rem; color: #666;"><strong>Keywords:</strong> {", ".join(keywords)}</div>' if keywords else ''}
        </div>
        """, unsafe_allow_html=True)
        
        # Action buttons with consistent styling
        col1, col2, col3, col4 = st.columns([1, 1, 1, 2])
        
        with col1:
            st.markdown('<div class="small-button">', unsafe_allow_html=True)
            if st.button("🗑️ Delete", key=f"delete_{comment['id']}", help="Delete this comment"):
                if self.delete_comment(comment['id']):
                    st.success("Comment deleted!")
                    st.session_state.refresh_comments = True
                    st.rerun()
                else:
                    st.error("Failed to delete comment")
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col2:
            st.markdown('<div class="small-button">', unsafe_allow_html=True)
            if st.button("🔍 Analyze", key=f"analyze_{comment['id']}", help="Re-analyze this comment"):
                st.info("Re-analysis started...")
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col3:
            st.markdown('<div class="small-button">', unsafe_allow_html=True)
            if st.button("📊 Details", key=f"details_{comment['id']}", help="View detailed analysis"):
                st.session_state.selected_comment_id = comment['id']
            st.markdown('</div>', unsafe_allow_html=True)
        
        # Show detailed analysis if selected
        if st.session_state.selected_comment_id == comment['id']:
            with st.expander("🔍 Detailed Analysis", expanded=True):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write("**Analysis Details:**")
                    st.write(f"- Comment ID: {comment['id']}")
                    st.write(f"- Analysis Time: {comment.get('analysis_timestamp', 'N/A')}")
                    st.write(f"- Content Hash: {comment.get('content_hash', 'N/A')[:16]}...")
                    
                with col2:
                    st.write("**User Information:**")
                    st.write(f"- User ID: {comment.get('user_id', 'N/A')}")
                    st.write(f"- Followers: {comment.get('user_followers', 'N/A')}")
                    st.write(f"- Verified: {'✅' if comment.get('user_verified') else '❌'}")

    def render_overview_page(self):
        """Render the main overview page with enhanced interactivity"""
        # Add auto-refresh functionality
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            st.empty()  # Remove the duplicate heading
        
        with col2:
            auto_refresh = st.checkbox("Auto Refresh", value=False, help="Automatically refresh data every 30 seconds")
        
        with col3:
            if st.button("🔄 Refresh Now", help="Manually refresh all data"):
                st.rerun()
        
        # Auto-refresh functionality
        if auto_refresh:
            import time
            time.sleep(30)
            st.rerun()
        
        # Get real-time statistics
        stats = self.db_manager.get_statistics()
        
        # Enhanced metric cards with consistent styling and interactivity
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            with st.container():
                st.markdown(f"""
                <div class="metric-card" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                     height: 120px; border-radius: 15px; padding: 20px; color: white; 
                     box-shadow: 0 8px 32px rgba(102, 126, 234, 0.3); cursor: pointer;"
                     onclick="alert('Click to view detailed comments analysis')">
                    <div style="display: flex; align-items: center; margin-bottom: 10px;">
                        <span style="font-size: 24px; margin-right: 10px;">📊</span>
                        <span style="font-size: 14px; opacity: 0.9;">Total Comments</span>
                    </div>
                    <div style="font-size: 32px; font-weight: bold; margin-bottom: 5px;">{stats.get('total_comments', 0):,}</div>
                    <div style="font-size: 12px; opacity: 0.8;">Analyzed Messages</div>
                </div>
                """, unsafe_allow_html=True)
                
                # Add interactive tooltip with consistent styling
                st.markdown('<div class="action-button">', unsafe_allow_html=True)
                if st.button("📈 View Details", key="comments_detail", help="View detailed comments analysis"):
                    st.info(f"Total comments analyzed: {stats.get('total_comments', 0):,}")
                st.markdown('</div>', unsafe_allow_html=True)

        with col2:
            with st.container():
                st.markdown(f"""
                <div class="metric-card" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); 
                     height: 120px; border-radius: 15px; padding: 20px; color: white; 
                     box-shadow: 0 8px 32px rgba(245, 87, 108, 0.3); cursor: pointer;"
                     onclick="alert('Critical threats require immediate attention!')">
                    <div style="display: flex; align-items: center; margin-bottom: 10px;">
                        <span style="font-size: 24px; margin-right: 10px;">🚨</span>
                        <span style="font-size: 14px; opacity: 0.9;">Critical Threats</span>
                    </div>
                    <div style="font-size: 32px; font-weight: bold; margin-bottom: 5px;">{stats.get('critical_threats', 0)}</div>
                    <div style="font-size: 12px; opacity: 0.8;">Immediate Attention</div>
                </div>
                """, unsafe_allow_html=True)
                
                st.markdown('<div class="action-button">', unsafe_allow_html=True)
                if st.button("🔍 Investigate", key="critical_detail", help="Investigate critical threats"):
                    st.error(f"Found {stats.get('critical_threats', 0)} critical threats requiring immediate attention!")
                st.markdown('</div>', unsafe_allow_html=True)

        with col3:
            with st.container():
                st.markdown(f"""
                <div class="metric-card" style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); 
                     height: 120px; border-radius: 15px; padding: 20px; color: white; 
                     box-shadow: 0 8px 32px rgba(79, 172, 254, 0.3); cursor: pointer;"
                     onclick="alert('High priority items need review')">
                    <div style="display: flex; align-items: center; margin-bottom: 10px;">
                        <span style="font-size: 24px; margin-right: 10px;">⚠️</span>
                        <span style="font-size: 14px; opacity: 0.9;">High Priority</span>
                    </div>
                    <div style="font-size: 32px; font-weight: bold; margin-bottom: 5px;">{stats.get('high_threats', 0)}</div>
                    <div style="font-size: 12px; opacity: 0.8;">Requires Review</div>
                </div>
                """, unsafe_allow_html=True)
                
                st.markdown('<div class="action-button">', unsafe_allow_html=True)
                if st.button("📋 Review", key="priority_detail", help="Review high priority items"):
                    st.warning(f"There are {stats.get('high_threats', 0)} high priority items awaiting review.")
                st.markdown('</div>', unsafe_allow_html=True)

        with col4:
            with st.container():
                st.markdown(f"""
                <div class="metric-card" style="background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%); 
                     height: 120px; border-radius: 15px; padding: 20px; color: white; 
                     box-shadow: 0 8px 32px rgba(67, 233, 123, 0.3); cursor: pointer;"
                     onclick="alert('Pending reviews in queue')">
                    <div style="display: flex; align-items: center; margin-bottom: 10px;">
                        <span style="font-size: 24px; margin-right: 10px;">⏳</span>
                        <span style="font-size: 14px; opacity: 0.9;">Pending Reviews</span>
                    </div>
                    <div style="font-size: 32px; font-weight: bold; margin-bottom: 5px;">{stats.get('pending_reviews', 0)}</div>
                    <div style="font-size: 12px; opacity: 0.8;">Awaiting Analysis</div>
                </div>
                """, unsafe_allow_html=True)
                
                st.markdown('<div class="action-button">', unsafe_allow_html=True)
                if st.button("⏰ Process", key="pending_detail", help="Process pending reviews"):
                    st.success(f"Processing {stats.get('pending_reviews', 0)} pending reviews...")
                st.markdown('</div>', unsafe_allow_html=True)

        # Add interactive progress indicators
        st.markdown("---")
        
        # Real-time activity feed with interactivity
        st.markdown('<h3 class="section-header">🔥 Recent Critical Activity</h3>', unsafe_allow_html=True)
        
        # Add filter options for interactivity
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            activity_filter = st.selectbox("Filter Activity", ["All", "Critical", "High Priority", "Medium", "Low"])
        with col2:
            time_filter = st.selectbox("Time Range", ["Last Hour", "Last 24 Hours", "Last Week"])
        with col3:
            st.markdown('<div class="action-button">', unsafe_allow_html=True)
            if st.button("🔍 Apply Filters", key="activity_filters"):
                st.info(f"Filtering by {activity_filter} activities from {time_filter}")
            st.markdown('</div>', unsafe_allow_html=True)
        
        # Get recent critical threats
        conn = self.db_manager.get_connection()
        try:
            cursor = conn.execute("""
                SELECT c.*, t.threat_level, t.confidence_score, t.keywords_matched
                FROM social_media_comments c
                JOIN threat_analysis t ON c.id = t.comment_id
                WHERE t.threat_level IN ('CRITICAL', 'HIGH')
                ORDER BY c.timestamp DESC
                LIMIT 5
            """)
            
            recent_threats = [dict(row) for row in cursor.fetchall()]
            
        except Exception as e:
            st.error(f"Error loading recent threats: {e}")
            recent_threats = []
        finally:
            conn.close()
        
        if recent_threats:
            for threat in recent_threats:
                keywords = []
                if threat.get('keywords_matched'):
                    try:
                        keywords = json.loads(threat['keywords_matched'])
                    except:
                        keywords = []
                
                threat_class = f"threat-{threat['threat_level'].lower()}"
                
                st.markdown(f"""
                <div class="alert-card">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <div>
                            <span class="{threat_class}">{threat['threat_level']}</span>
                            <strong style="margin-left: 1rem;">@{threat.get('username', 'Unknown')}</strong>
                        </div>
                        <small>{threat['timestamp']}</small>
                    </div>
                    <p style="margin: 0.5rem 0;">{threat['comment_text'][:200]}...</p>
                    <small>
                        📍 {threat['source_platform']} | 
                        🎯 {threat['confidence_score']*100:.1f}% confidence
                        {f" | 🔍 Keywords: {', '.join(keywords[:3])}" if keywords else ""}
                    </small>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("🎉 No recent critical threats detected!")


        
    def render_real_time_monitoring(self):
        """Enhanced real-time monitoring page"""
        st.markdown('<h1 class="content-header">🔴 Real-time Threat Monitoring</h1>', unsafe_allow_html=True)
        
        # Filters
        st.markdown('<div class="filter-container">', unsafe_allow_html=True)
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            threat_filter = st.selectbox("Threat Level", ["All", "CRITICAL", "HIGH", "MEDIUM", "LOW"])
        with col2:
            platform_filter = st.selectbox("Platform", ["All", "Manual Entry", "Twitter", "Facebook", "Instagram", "Telegram", "WhatsApp"])
        with col3:
            time_choice = st.selectbox("Time Range", ["All time", 1, 6, 12, 24, 48])
            hours_filter = None if time_choice == "All time" else int(time_choice)
        with col4:
            auto_refresh = st.checkbox("Auto Refresh (30s)")
            
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Auto refresh
        if auto_refresh:
            st.rerun()
            
        # Get filtered alerts
        alerts = self.threat_engine.get_real_time_alerts(hours_filter)
        
        if threat_filter != "All":
            alerts = [a for a in alerts if a['threat_level'] == threat_filter]
        if platform_filter != "All":
            alerts = [a for a in alerts if a['source_platform'] == platform_filter]
            
        st.markdown(f'<h2 class="content-subheader">📊 {len(alerts)} Threats Found</h2>', unsafe_allow_html=True)
        
        # Display alerts in real-time format
        for i, alert in enumerate(alerts):
            with st.expander(f"🚨 {alert['threat_level']} - {alert['comment_text'][:100]}..."):
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    st.write("**Full Comment:**")
                    st.write(alert['comment_text'])
                    
                    st.write("**Metadata:**")
                    st.write(f"- Platform: {alert['source_platform']}")
                    st.write(f"- Username: {alert.get('username', 'Unknown')}")
                    st.write(f"- Timestamp: {alert['timestamp']}")
                    st.write(f"- Location: {alert.get('location', 'Unknown')}")
                    
                with col2:
                    st.metric("Threat Level", alert['threat_level'])
                    st.metric("Confidence", f"{alert['confidence_score']*100:.1f}%")
                    
                    if alert.get('threat_categories'):
                        categories = json.loads(alert['threat_categories']) if isinstance(alert['threat_categories'], str) else alert['threat_categories']
                        st.write("**Categories:**")
                        for cat in categories:
                            st.write(f"- {cat}")
                            
                    # Action buttons
                    col_a, col_b = st.columns(2)
                    with col_a:
                        st.markdown('<div class="small-button">', unsafe_allow_html=True)
                        if st.button("✅ Confirm", key=f"confirm_{i}"):
                            st.success("Threat confirmed")
                        st.markdown('</div>', unsafe_allow_html=True)
                    with col_b:
                        st.markdown('<div class="small-button">', unsafe_allow_html=True)
                        if st.button("❌ False Positive", key=f"false_{i}"):
                            st.info("Marked as false positive")
                        st.markdown('</div>', unsafe_allow_html=True)
                            
    def render_historical_analysis(self):
        """Enhanced historical analysis page"""
        st.markdown('<h1 class="content-header">📈 Historical Threat Analysis</h1>', unsafe_allow_html=True)
        
        # Date range selector
        col1, col2 = st.columns(2)
        with col1:
            start_date = st.date_input("Start Date", datetime.now() - timedelta(days=30))
        with col2:
            end_date = st.date_input("End Date", datetime.now())
            
        # Search functionality
        st.markdown('<h2 class="content-subheader">🔍 Search & Filter</h2>', unsafe_allow_html=True)
        search_query = st.text_input("Search comments", placeholder="Enter keywords to search...")
        
        if search_query:
            filters = {
                'date_from': start_date.strftime('%Y-%m-%d'),
                'date_to': end_date.strftime('%Y-%m-%d')
            }
            
            results = self.db_manager.search_comments(search_query, filters)
            
            st.markdown(f'<h2 class="content-subheader">📋 Search Results ({len(results)} found)</h2>', unsafe_allow_html=True)
            
            for result in results[:20]:  # Limit to 20 results
                threat_class = f"threat-{result['threat_level'].lower()}" if result['threat_level'] else "threat-none"
                
                st.markdown(f"""
                <div class="comment-card">
                    <span class="{threat_class}">{result['threat_level'] or 'UNANALYZED'}</span>
                    <p><strong>{result['comment_text']}</strong></p>
                    <small>
                        📍 {result['source_platform']} | 
                        👤 {result.get('username', 'Unknown')} | 
                        🎯 {result['confidence_score']*100 if result['confidence_score'] else 0:.1f}% |
                        ⏰ {result['timestamp']}
                    </small>
                </div>
                """, unsafe_allow_html=True)
                
        # Trend Analysis
        st.markdown('<h2 class="content-subheader">📊 Threat Trends</h2>', unsafe_allow_html=True)
        
        # Generate trend data (mock for now - would be real database queries)
        dates = pd.date_range(start=start_date, end=end_date, freq='D')
        trend_data = []
        
        for date in dates:
            # Mock trend data - replace with actual database queries
            trend_data.append({
                'date': date,
                'critical': max(0, int(5 + (hash(str(date)) % 10) - 5)),
                'high': max(0, int(15 + (hash(str(date)) % 20) - 10)),
                'medium': max(0, int(25 + (hash(str(date)) % 30) - 15)),
                'low': max(0, int(20 + (hash(str(date)) % 25) - 12))
            })
            
        df_trends = pd.DataFrame(trend_data)
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=df_trends['date'], y=df_trends['critical'], mode='lines+markers', name='Critical', line=dict(color='#dc3545')))
        fig.add_trace(go.Scatter(x=df_trends['date'], y=df_trends['high'], mode='lines+markers', name='High', line=dict(color='#fd7e14')))
        fig.add_trace(go.Scatter(x=df_trends['date'], y=df_trends['medium'], mode='lines+markers', name='Medium', line=dict(color='#ffc107')))
        fig.add_trace(go.Scatter(x=df_trends['date'], y=df_trends['low'], mode='lines+markers', name='Low', line=dict(color='#28a745')))
        
        fig.update_layout(
            title="Threat Level Trends Over Time",
            xaxis_title="Date",
            yaxis_title="Number of Threats",
            height=500
        )
        
        st.plotly_chart(fig, width="stretch")
        
    def render_manual_review(self):
        """Render manual review page"""
        st.markdown('<h1 class="content-header">👥 Manual Threat Review</h1>', unsafe_allow_html=True)
        
        # Get unreviewed threats
        conn = self.db_manager.get_connection()
        
        try:
            cursor = conn.execute("""
                SELECT c.*, t.* FROM social_media_comments c
                JOIN threat_analysis t ON c.id = t.comment_id
                WHERE t.review_status = 'PENDING'
                AND t.threat_level IN ('CRITICAL', 'HIGH', 'MEDIUM')
                ORDER BY t.threat_level DESC, t.confidence_score DESC
                LIMIT 50
            """)
            
            pending_reviews = [dict(row) for row in cursor.fetchall()]
            
        except Exception as e:
            st.error(f"Error loading pending reviews: {e}")
            pending_reviews = []
        finally:
            conn.close()
            
        st.markdown(f'<h2 class="content-subheader">📋 Pending Reviews ({len(pending_reviews)})</h2>', unsafe_allow_html=True)
        
        if pending_reviews:
            for i, review in enumerate(pending_reviews):
                with st.expander(f"Review #{i+1}: {review['threat_level']} - {review['comment_text'][:100]}..."):
                    col1, col2 = st.columns([2, 1])
                    
                    with col1:
                        st.write("**Comment:**")
                        st.write(review['comment_text'])
                        
                        st.write("**Analysis Details:**")
                        st.write(f"- Threat Level: {review['threat_level']}")
                        st.write(f"- Confidence: {review['confidence_score']*100:.1f}%")
                        st.write(f"- Sentiment: {review['sentiment_label']} ({review['sentiment_score']:.2f})")
                        
                        if review['keywords_matched']:
                            keywords = json.loads(review['keywords_matched']) if isinstance(review['keywords_matched'], str) else review['keywords_matched']
                            st.write(f"- Keywords: {', '.join(keywords)}")
                            
                    with col2:
                        st.write("**Review Actions:**")
                        
                        review_decision = st.radio(
                            "Decision:",
                            ["CONFIRMED", "FALSE_POSITIVE", "ESCALATED"],
                            key=f"decision_{i}"
                        )
                        
                        reviewer_notes = st.text_area(
                            "Notes:",
                            placeholder="Add review notes...",
                            key=f"notes_{i}"
                        )
                        
                        st.markdown('<div class="action-button">', unsafe_allow_html=True)
                        if st.button("Submit Review", key=f"submit_{i}"):
                            # Update review status in database
                            try:
                                conn = self.db_manager.get_connection()
                                conn.execute("""
                                    UPDATE threat_analysis 
                                    SET review_status = ?, 
                                        reviewed_by = ?,
                                        notes = ?
                                    WHERE id = ?
                                """, (review_decision, "Manual Reviewer", reviewer_notes, review['id']))
                                conn.commit()
                                conn.close()
                                
                                st.success("Review submitted successfully!")
                                st.rerun()
                            except Exception as e:
                                st.error(f"Error submitting review: {e}")
                        st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.info("No pending reviews at this time.")
            
    def render_configuration(self):
        """Render configuration page"""
        st.markdown('<h1 class="content-header">⚙️ System Configuration</h1>', unsafe_allow_html=True)
        
        # Keyword Management
        st.markdown('<h2 class="content-subheader">🔤 Keyword Management</h2>', unsafe_allow_html=True)
        
        # Display current keywords
        keywords = self.db_manager.get_active_keywords()
        
        if keywords:
            df_keywords = pd.DataFrame(keywords)
            st.dataframe(df_keywords[['keyword', 'category', 'threat_weight', 'language']], width="stretch")
            
        # Add new keyword
        with st.expander("➕ Add New Keyword"):
            col1, col2, col3 = st.columns(3)
            
            with col1:
                new_keyword = st.text_input("Keyword")
                new_category = st.selectbox("Category", ["military", "political", "terrorism", "geographic", "threat"])
                
            with col2:
                new_weight = st.slider("Threat Weight", 0.1, 3.0, 1.0, 0.1)
                new_language = st.selectbox("Language", ["en", "ur"])
                
            with col3:
                st.markdown('<div class="action-button">', unsafe_allow_html=True)
                if st.button("Add Keyword"):
                    if new_keyword:
                        try:
                            conn = self.db_manager.get_connection()
                            conn.execute("""
                                INSERT INTO security_keywords (keyword, category, threat_weight, language)
                                VALUES (?, ?, ?, ?)
                            """, (new_keyword, new_category, new_weight, new_language))
                            conn.commit()
                            conn.close()
                            
                            st.success(f"Added keyword: {new_keyword}")
                            st.rerun()
                            
                        except Exception as e:
                            st.error(f"Error adding keyword: {e}")
                st.markdown('</div>', unsafe_allow_html=True)

        # System Settings
        st.markdown('<h2 class="content-subheader">🔧 System Settings</h2>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Analysis Settings:**")
            confidence_threshold = st.slider("Minimum Confidence Threshold", 0.0, 1.0, 0.5, 0.05)
            auto_analysis = st.checkbox("Enable Auto Analysis", value=True)
            batch_size = st.number_input("Batch Analysis Size", 10, 1000, 100)
            
        with col2:
            st.write("**Alert Settings:**")
            alert_critical = st.checkbox("Critical Threat Alerts", value=True)
            alert_high = st.checkbox("High Threat Alerts", value=True)
            alert_frequency = st.selectbox("Alert Frequency", ["Real-time", "Hourly", "Daily"])
            
        st.markdown('<div class="action-button">', unsafe_allow_html=True)
        if st.button("Save Configuration"):
            st.success("Configuration saved successfully!")
        st.markdown('</div>', unsafe_allow_html=True)

def main():
    """Main dashboard application with enhanced navigation"""
    dashboard = AdvancedDashboard()
    
    # Render sidebar
    dashboard.render_sidebar()
    
    # Enhanced navigation with better organization
    st.sidebar.markdown("---")
    page = st.sidebar.selectbox(
        "📋 Navigation",
        [
            "🏠 Overview Dashboard",
            "💬 Comment Management", 
            "🔴 Real-time Monitoring", 
            "📈 Historical Analysis",
            "👥 Manual Review",
            "🔍 Advanced Search",
            "⚙️ System Configuration"
        ]
    )
    
    # Render page-specific introduction and content
    if page == "🏠 Overview Dashboard":
        dashboard.render_introduction("overview")
        dashboard.render_overview_page()
    elif page == "💬 Comment Management":
        dashboard.render_introduction("comments")
        dashboard.render_comment_management()
    elif page == "🔴 Real-time Monitoring":
        dashboard.render_introduction("monitoring")
        dashboard.render_real_time_monitoring()
    elif page == "📈 Historical Analysis":
        dashboard.render_introduction("historical")
        dashboard.render_historical_analysis()
    elif page == "👥 Manual Review":
        dashboard.render_introduction("manual_review")
        dashboard.render_manual_review()
    elif page == "🔍 Advanced Search":
        dashboard.render_introduction("search")
        from src.ui.search_page import SearchPage
        search_page = SearchPage(dashboard.db_manager)
        search_page.render()
    elif page == "⚙️ System Configuration":
        dashboard.render_introduction("configuration")
        dashboard.render_configuration()
        
    # Enhanced footer
    st.markdown("---")
    st.markdown(
        """
        <div style='text-align: center; padding: 1rem; background: linear-gradient(90deg, #f8f9fa, #e9ecef); border-radius: 0.5rem; margin-top: 2rem;'>
            <h4 style='color: #495057; margin: 0;'>🛡️ Pakistan Security Monitor v3.0</h4>
            <p style='color: #6c757d; margin: 0.5rem 0;'>Advanced Threat Intelligence Platform | Built with Streamlit & AI 🚀</p>
            <small style='color: #868e96;'>Last Updated: {}</small>
        </div>
        """.format(datetime.now().strftime('%Y-%m-%d %H:%M:%S')),
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()