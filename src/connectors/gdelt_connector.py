#!/usr/bin/env python3
"""
Dark Watch AI v2.0 - GDELT Connector
Collects data from GDELT (Global Database of Events, Language, and Tone)
"""

import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Iterator
from urllib.parse import urlencode
import pandas as pd
import io

from base_connector import BaseConnector, ConnectorConfig, DataPoint

logger = logging.getLogger(__name__)

class GDELTConnector(BaseConnector):
    """
    GDELT (Global Database of Events, Language, and Tone) connector
    Collects global news and events data
    """
    
    def __init__(self, config: ConnectorConfig, db_path: str = "data/dark_watch.db"):
        """Initialize GDELT connector"""
        
        # Set default GDELT configuration
        if not config.base_url:
            config.base_url = "https://api.gdeltproject.org/api/v2"
        
        if not config.keywords:
            config.keywords = [
                "terrorism", "threat", "violence", "attack", "bomb", "weapon",
                "fraud", "scam", "cybercrime", "hacking", "malware",
                "extremism", "radicalization", "propaganda", "hate speech"
            ]
        
        super().__init__(config, db_path)
        
        # GDELT specific settings
        self.doc_search_url = f"{config.base_url}/doc/doc"
        self.tv_search_url = f"{config.base_url}/tv/tv"
        
        # Event categories mapping
        self.event_categories = {
            '18': 'Violence',      # Assault
            '19': 'Violence',      # Fight
            '20': 'Violence',      # Mass violence
            '14': 'Protest',       # Protest
            '15': 'Protest',       # Exhibit force posture
            '16': 'Coercion',      # Reduce relations
            '17': 'Coercion',      # Coerce
        }
    
    def test_connection(self) -> bool:
        """Test GDELT API connection"""
        
        try:
            # Test with a simple query
            params = {
                'query': 'test',
                'mode': 'artlist',
                'maxrecords': 1,
                'format': 'json'
            }
            
            response = self._make_request(self.doc_search_url, params)
            return response is not None
            
        except Exception as e:
            logger.error(f"GDELT connection test failed: {e}")
            return False
    
    def collect_data(self, since: Optional[datetime] = None, 
                    limit: Optional[int] = None) -> Iterator[DataPoint]:
        """
        Collect data from GDELT
        
        Args:
            since: Collect data since this timestamp
            limit: Maximum number of items to collect
            
        Yields:
            DataPoint objects
        """
        
        if limit is None:
            limit = self.config.max_results
        
        if since is None:
            since = datetime.now() - timedelta(hours=24)  # Last 24 hours
        
        logger.info(f"Collecting GDELT data since {since}")
        
        # Collect from both document search and TV news
        collected = 0
        
        # Document search
        for data_point in self._collect_documents(since, limit - collected):
            if collected >= limit:
                break
            yield data_point
            collected += 1
        
        # TV news search
        if collected < limit:
            for data_point in self._collect_tv_news(since, limit - collected):
                if collected >= limit:
                    break
                yield data_point
                collected += 1
        
        logger.info(f"Collected {collected} items from GDELT")
    
    def _collect_documents(self, since: datetime, limit: int) -> Iterator[DataPoint]:
        """Collect from GDELT document search"""
        
        # Format date for GDELT (YYYYMMDDHHMMSS)
        start_date = since.strftime("%Y%m%d%H%M%S")
        
        for keyword in self.config.keywords:
            try:
                params = {
                    'query': keyword,
                    'mode': 'artlist',
                    'maxrecords': min(250, limit),  # GDELT limit
                    'format': 'json',
                    'startdatetime': start_date,
                    'sort': 'datedesc'
                }
                
                # Add language filter if specified
                if self.config.languages:
                    # GDELT uses language codes
                    lang_codes = []
                    for lang in self.config.languages:
                        if lang == 'en':
                            lang_codes.append('english')
                        elif lang == 'ur':
                            lang_codes.append('urdu')
                    
                    if lang_codes:
                        params['sourcelang'] = ' OR '.join(lang_codes)
                
                response = self._make_request(self.doc_search_url, params)
                
                if response and 'articles' in response:
                    for article in response['articles']:
                        try:
                            data_point = self._parse_document(article, keyword)
                            if data_point:
                                yield data_point
                                
                        except Exception as e:
                            logger.error(f"Failed to parse GDELT document: {e}")
                            continue
                
            except Exception as e:
                logger.error(f"Failed to collect GDELT documents for '{keyword}': {e}")
                continue
    
    def _collect_tv_news(self, since: datetime, limit: int) -> Iterator[DataPoint]:
        """Collect from GDELT TV news search"""
        
        start_date = since.strftime("%Y%m%d%H%M%S")
        
        for keyword in self.config.keywords:
            try:
                params = {
                    'query': keyword,
                    'mode': 'clipgallery',
                    'maxrecords': min(100, limit),  # TV search has lower limits
                    'format': 'json',
                    'startdatetime': start_date,
                    'sort': 'datedesc'
                }
                
                response = self._make_request(self.tv_search_url, params)
                
                if response and 'clips' in response:
                    for clip in response['clips']:
                        try:
                            data_point = self._parse_tv_clip(clip, keyword)
                            if data_point:
                                yield data_point
                                
                        except Exception as e:
                            logger.error(f"Failed to parse GDELT TV clip: {e}")
                            continue
                
            except Exception as e:
                logger.error(f"Failed to collect GDELT TV news for '{keyword}': {e}")
                continue
    
    def _parse_document(self, article: Dict[str, Any], keyword: str) -> Optional[DataPoint]:
        """Parse GDELT document into DataPoint"""
        
        try:
            # Extract text content
            title = article.get('title', '')
            content = article.get('content', '')
            text = f"{title}\n\n{content}".strip()
            
            if not text or len(text) < 50:
                return None
            
            # Parse timestamp
            date_str = article.get('seendate', '')
            try:
                timestamp = datetime.strptime(date_str, "%Y%m%dT%H%M%SZ")
            except:
                timestamp = datetime.now()
            
            # Create data point
            data_point = DataPoint(
                id=f"gdelt_doc_{article.get('url_hash', hash(text))}",
                text=text,
                source=article.get('domain', 'gdelt'),
                platform='gdelt_documents',
                timestamp=timestamp,
                author=None,
                url=article.get('url'),
                metadata={
                    'keyword': keyword,
                    'language': article.get('language'),
                    'country': article.get('country'),
                    'tone': article.get('tone'),
                    'social_image': article.get('socialimage'),
                    'domain': article.get('domain'),
                    'themes': article.get('themes', []),
                    'locations': article.get('locations', []),
                    'persons': article.get('persons', []),
                    'organizations': article.get('organizations', [])
                }
            )
            
            return data_point
            
        except Exception as e:
            logger.error(f"Failed to parse GDELT document: {e}")
            return None
    
    def _parse_tv_clip(self, clip: Dict[str, Any], keyword: str) -> Optional[DataPoint]:
        """Parse GDELT TV clip into DataPoint"""
        
        try:
            # Extract text content
            text = clip.get('snippet', '').strip()
            
            if not text or len(text) < 30:
                return None
            
            # Parse timestamp
            date_str = clip.get('date', '')
            try:
                timestamp = datetime.strptime(date_str, "%Y%m%d%H%M%S")
            except:
                timestamp = datetime.now()
            
            # Create data point
            data_point = DataPoint(
                id=f"gdelt_tv_{clip.get('id', hash(text))}",
                text=text,
                source=clip.get('station', 'gdelt_tv'),
                platform='gdelt_tv',
                timestamp=timestamp,
                author=None,
                url=clip.get('preview_url'),
                metadata={
                    'keyword': keyword,
                    'station': clip.get('station'),
                    'show': clip.get('show'),
                    'duration': clip.get('duration'),
                    'preview_url': clip.get('preview_url'),
                    'ia_url': clip.get('ia_url')
                }
            )
            
            return data_point
            
        except Exception as e:
            logger.error(f"Failed to parse GDELT TV clip: {e}")
            return None
    
    def collect_events(self, since: Optional[datetime] = None) -> Iterator[DataPoint]:
        """
        Collect GDELT events data (separate from documents/TV)
        
        Args:
            since: Collect events since this timestamp
            
        Yields:
            DataPoint objects for events
        """
        
        if since is None:
            since = datetime.now() - timedelta(hours=24)
        
        # GDELT events are in CSV format
        date_str = since.strftime("%Y%m%d")
        events_url = f"http://data.gdeltproject.org/events/{date_str}.export.CSV.zip"
        
        try:
            # Note: This would require downloading and parsing large CSV files
            # For now, we'll focus on the API-based document and TV search
            logger.info("GDELT events collection not implemented (requires CSV processing)")
            return
            yield  # Make this a generator
            
        except Exception as e:
            logger.error(f"Failed to collect GDELT events: {e}")
            return
    
    def get_trending_themes(self, hours: int = 24) -> List[Dict[str, Any]]:
        """Get trending themes from GDELT"""
        
        try:
            # Use GDELT's trending themes API
            params = {
                'query': '*',
                'mode': 'timelinevolinfo',
                'timeres': 'hour',
                'format': 'json'
            }
            
            response = self._make_request(self.doc_search_url, params)
            
            if response and 'timeline' in response:
                themes = []
                for item in response['timeline']:
                    themes.append({
                        'theme': item.get('theme', ''),
                        'count': item.get('count', 0),
                        'tone': item.get('tone', 0.0),
                        'timestamp': item.get('date', '')
                    })
                
                return sorted(themes, key=lambda x: x['count'], reverse=True)[:20]
            
        except Exception as e:
            logger.error(f"Failed to get GDELT trending themes: {e}")
        
        return []

# Factory function
def create_gdelt_connector(api_key: Optional[str] = None, 
                          keywords: Optional[List[str]] = None,
                          languages: Optional[List[str]] = None) -> GDELTConnector:
    """
    Create GDELT connector with configuration
    
    Args:
        api_key: Not required for GDELT (public API)
        keywords: List of keywords to search for
        languages: List of language codes
        
    Returns:
        Configured GDELTConnector
    """
    
    config = ConnectorConfig(
        name="gdelt",
        enabled=True,
        api_key=api_key,  # Not required for GDELT
        rate_limit=30,  # Conservative rate limit
        batch_size=50,
        max_results=500,
        keywords=keywords,
        languages=languages or ['en', 'ur']
    )
    
    return GDELTConnector(config)

# CLI interface
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="GDELT Connector Test")
    parser.add_argument("--keywords", nargs="+", help="Keywords to search for")
    parser.add_argument("--hours", type=int, default=24, help="Hours to look back")
    parser.add_argument("--limit", type=int, default=100, help="Max results")
    parser.add_argument("--test", action="store_true", help="Test connection only")
    
    args = parser.parse_args()
    
    # Create connector
    connector = create_gdelt_connector(keywords=args.keywords)
    
    if args.test:
        # Test connection
        if connector.test_connection():
            print("✓ GDELT connection successful")
            
            # Get trending themes
            themes = connector.get_trending_themes(args.hours)
            print(f"\nTop trending themes (last {args.hours} hours):")
            for theme in themes[:10]:
                print(f"  {theme['theme']}: {theme['count']} mentions")
        else:
            print("✗ GDELT connection failed")
    else:
        # Collect data
        since = datetime.now() - timedelta(hours=args.hours)
        data_points = list(connector.collect_data(since=since, limit=args.limit))
        
        print(f"Collected {len(data_points)} data points from GDELT")
        
        # Show sample
        for i, dp in enumerate(data_points[:5]):
            print(f"\n{i+1}. {dp.platform} - {dp.timestamp}")
            print(f"   {dp.text[:100]}...")
            print(f"   Source: {dp.source}")
            if dp.url:
                print(f"   URL: {dp.url}")