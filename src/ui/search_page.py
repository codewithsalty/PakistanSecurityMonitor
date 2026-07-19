import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import random
from src.data.database_manager import SecurityDatabaseManager

class SearchPage:
    def __init__(self, db_manager):
        """Initialize the search page with database manager."""
        self.db_manager = db_manager
        
    def render(self):
        """Render the search page with tabs for local and global search."""
        # Add CSS for enhanced text visibility
         st.markdown("""
         <style>
         .content-header {
             color: #ffffff !important;
             text-shadow: 2px 2px 4px rgba(0,0,0,0.8), 0 0 10px rgba(255,255,255,0.3) !important;
             font-weight: 700 !important;
             -webkit-text-stroke: 1px rgba(0,0,0,0.5);
         }
         .content-subheader {
             color: #f0f0f0 !important;
             text-shadow: 1px 1px 3px rgba(0,0,0,0.7), 0 0 8px rgba(255,255,255,0.2) !important;
             font-weight: 600 !important;
             -webkit-text-stroke: 0.5px rgba(0,0,0,0.4);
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
         
         /* Enhanced input styling */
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
         </style>
         """, unsafe_allow_html=True)
        
        st.title("🔍 Advanced Search")
        
        # Create tabs for different search types
        local_tab, global_tab = st.tabs(["Local Database Search", "Global Internet Search"])
        
        # Render content for each tab
        with local_tab:
            self._render_local_search()
            
        with global_tab:
            self._render_global_search()
            
    def render_search_page(self):
        """Alias for render method for backward compatibility."""
        return self.render()
    
    def _render_local_search(self):
        """Render the local database search interface with filters."""
        st.markdown('<h1 class="content-header">Search Local Database</h1>', unsafe_allow_html=True)
        
        # Search input
        search_query = st.text_input("Enter keywords to search:", key="local_search")
        
        # Advanced filters in columns
        col1, col2, col3 = st.columns(3)
        
        with col1:
            platform_options = ["All Platforms", "Twitter", "Facebook", "Instagram", "News Sites", "Forums"]
            platform_filter = st.selectbox("Platform:", platform_options)
        
        with col2:
            date_options = ["Any time", "Past 24 hours", "Past week", "Past month", "Custom range"]
            date_filter = st.selectbox("Date range:", date_options)
            
            # Show custom date inputs if selected
            if date_filter == "Custom range":
                start_date = st.date_input("Start date:", datetime.now() - timedelta(days=7))
                end_date = st.date_input("End date:", datetime.now())
        
        with col3:
            threat_options = ["All levels", "Low", "Medium", "High", "Critical"]
            threat_filter = st.selectbox("Threat level:", threat_options)
        
        # Search button with consistent styling
        st.markdown('<div class="action-button">', unsafe_allow_html=True)
        if st.button("Search Database", key="local_search_btn"):
            st.markdown('</div>', unsafe_allow_html=True)
            if search_query:
                st.markdown('<h2 class="content-subheader">Search Results</h2>', unsafe_allow_html=True)
                
                # Placeholder for actual database search implementation
                # In a real implementation, we would query the database here
                # For now, we'll display sample results
                
                # Sample results (in a real implementation, this would come from the database)
                sample_results = [
                    {
                        "id": 1,
                        "content": f"This is a sample comment containing the keyword '{search_query}'",
                        "platform": "Twitter",
                        "date": datetime.now() - timedelta(days=random.randint(0, 30)),
                        "threat_level": random.choice(["Low", "Medium", "High", "Critical"])
                    },
                    {
                        "id": 2,
                        "content": f"Another example of content with '{search_query}' mentioned multiple times",
                        "platform": "Facebook",
                        "date": datetime.now() - timedelta(days=random.randint(0, 30)),
                        "threat_level": random.choice(["Low", "Medium", "High", "Critical"])
                    },
                    {
                        "id": 3,
                        "content": f"Security concern identified related to {search_query}",
                        "platform": "News Sites",
                        "date": datetime.now() - timedelta(days=random.randint(0, 30)),
                        "threat_level": random.choice(["Low", "Medium", "High", "Critical"])
                    }
                ]
                
                # Display results
                for result in sample_results:
                    # Apply filters (in a real implementation)
                    if (platform_filter == "All Platforms" or result["platform"] == platform_filter) and \
                       (threat_filter == "All levels" or result["threat_level"] == threat_filter):
                        self._render_comment_card(result, search_query)
                
                st.info(f"Found {len(sample_results)} results for '{search_query}'")
            else:
                st.warning("Please enter a search query")
    
    def _render_global_search(self):
        """Render the global internet search interface."""
        st.markdown('<h1 class="content-header">Search External Sources</h1>', unsafe_allow_html=True)
        
        # Search input
        search_query = st.text_input("Enter keywords to search:", key="global_search")
        
        # Source selection
        source_options = ["All Sources", "Social Media", "News Outlets", "Forums", "Blogs"]
        sources = st.multiselect("Sources to search:", source_options, default=["All Sources"])
        
        # Search button with consistent styling
        st.markdown('<div class="action-button">', unsafe_allow_html=True)
        if st.button("Search Internet", key="global_search_btn"):
            st.markdown('</div>', unsafe_allow_html=True)
            if search_query:
                st.markdown('<h2 class="content-subheader">Global Search Results</h2>', unsafe_allow_html=True)
                st.info("Searching external sources... (This is a placeholder for external API integration)")
                
                # Placeholder for actual external API integration
                # In a real implementation, we would call external APIs here
                
                # Sample results (in a real implementation, this would come from external APIs)
                sample_results = [
                    {
                        "id": 101,
                        "content": f"External source mentioning {search_query} in a security context",
                        "source": "Twitter API",
                        "date": datetime.now() - timedelta(days=random.randint(0, 5)),
                        "threat_level": "Medium"
                    },
                    {
                        "id": 102,
                        "content": f"News article discussing {search_query} and potential security implications",
                        "source": "News API",
                        "date": datetime.now() - timedelta(days=random.randint(0, 5)),
                        "threat_level": "High"
                    }
                ]
                
                # Display results
                for result in sample_results:
                    self._render_comment_card(result, search_query)
                
                st.info(f"Found {len(sample_results)} external results for '{search_query}'")
            else:
                st.warning("Please enter a search query")
    
    def _render_comment_card(self, comment, highlight_text=None):
        """Render a comment card with styling based on threat level."""
        # Define colors for different threat levels
        threat_colors = {
            "Low": "green",
            "Medium": "orange",
            "High": "red",
            "Critical": "darkred"
        }
        
        # Get the appropriate color for this comment's threat level
        threat_color = threat_colors.get(comment.get("threat_level", "Low"), "green")
        
        # Create a card with styling
        with st.container():
            # Card header with platform and date - improved visibility
            col1, col2 = st.columns([3, 1])
            with col1:
                platform = comment.get("platform", comment.get("source", "Unknown"))
                st.markdown(f'<div style="color: #ffffff; font-weight: 600; font-size: 1rem;">**Source:** {platform}</div>', unsafe_allow_html=True)
            with col2:
                date_str = comment.get("date", datetime.now()).strftime("%Y-%m-%d")
                st.markdown(f'<div style="color: #ffffff; font-weight: 600; font-size: 1rem;">**Date:** {date_str}</div>', unsafe_allow_html=True)
            
            # Card content with highlighted text and improved visibility
            content = comment.get("content", "")
            if highlight_text and highlight_text in content:
                # Simple highlighting by splitting and joining with styled text
                parts = content.split(highlight_text)
                highlighted_content = f'<span style="background-color: yellow; color: black; padding: 2px 4px; border-radius: 3px;">{highlight_text}</span>'.join(parts)
                st.markdown(f'<div style="padding: 15px; border-radius: 8px; background-color: rgba(255,255,255,0.05); color: #ffffff; line-height: 1.6; font-size: 1rem;">{highlighted_content}</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div style="padding: 15px; border-radius: 8px; background-color: rgba(255,255,255,0.05); color: #ffffff; line-height: 1.6; font-size: 1rem;">{content}</div>', unsafe_allow_html=True)
            
            # Threat level indicator
            st.markdown(f'<div style="color: white; background-color: {threat_color}; padding: 5px; border-radius: 3px; display: inline-block;">Threat Level: {comment.get("threat_level", "Low")}</div>', unsafe_allow_html=True)
            
            # Action buttons with consistent styling
            col1, col2, col3 = st.columns([1, 1, 1])
            with col1:
                st.markdown('<div class="small-button">', unsafe_allow_html=True)
                st.button(f"🔍 Details", key=f"details_{comment.get('id', random.randint(1000, 9999))}")
                st.markdown('</div>', unsafe_allow_html=True)
            with col2:
                st.markdown('<div class="small-button">', unsafe_allow_html=True)
                st.button(f"📊 Analyze", key=f"analyze_{comment.get('id', random.randint(1000, 9999))}")
                st.markdown('</div>', unsafe_allow_html=True)
            with col3:
                st.markdown('<div class="small-button">', unsafe_allow_html=True)
                st.button(f"⭐ Save", key=f"save_{comment.get('id', random.randint(1000, 9999))}")
                st.markdown('</div>', unsafe_allow_html=True)
            
            # Separator
            st.markdown("---")