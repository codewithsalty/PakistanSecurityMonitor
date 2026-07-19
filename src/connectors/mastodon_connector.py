#!/usr/bin/env python3
"""
Dark Watch AI v2.0 - Mastodon Connector
Collects data from Mastodon instances for threat analysis
"""

import os
import json
import time
import logging
import requests
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass
from urllib.parse import urljoin

from base_connector import BaseConnector, ConnectorConfig, DataPoint

logger = logging.getLogger(__name__)

@dataclass
class MastodonConfig(ConnectorConfig):
    """Mastodon-specific configuration"""
    instance_url: str = "https://mastodon.social"
    access_token: str = None  # Optional for public data
    max_toots_per_request: int = 40
    search_languages: List[str] = None
    include_replies: bool = False
    include_reblogs: bool = True
    
    def __post_init__(self):
        super().__post_init__()
        if self.search_languages is None:
            self.search_languages = ['en', 'ur']

class MastodonConnector(BaseConnector):
    """
    Mastodon connector for decentralized social media monitoring
    Supports multiple instances and federated timeline access
    """
    
    def __init__(self, config: MastodonConfig):
        """Initialize Mastodon connector"""
        
        super().__init__(config)
        self.config = config
        self.base_url = config.instance_url.rstrip('/')
        self.api_base = f"{self.base_url}/api/v1"
        
        # Setup headers
        self.headers = {
            'User-Agent': 'DarkWatchAI/2.0 (Threat Detection Bot)',
            'Accept': 'application/json'
        }
        
        if config.access_token:
            self.headers['Authorization'] = f'Bearer {config.access_token}'
        
        logger.info(f"MastodonConnector initialized for {self.base_url}")
    
    def test_connection(self) -> bool:
        """Test connection to Mastodon instance"""
        
        try:
            response = self.make_request(f"{self.api_base}/instance")
            
            if response and response.status_code == 200:
                instance_info = response.json()
                logger.info(f"Connected to {instance_info.get('title', 'Unknown')} instance")
                return True
            else:
                logger.error(f"Failed to connect: {response.status_code if response else 'No response'}")
                return False
                
        except Exception as e:
            logger.error(f"Connection test failed: {e}")
            return False
    
    def collect_data(self, **kwargs) -> List[DataPoint]:
        """
        Collect data from Mastodon
        
        Args:
            method: 'timeline', 'search', 'hashtag', 'trending'
            query: Search query or hashtag
            limit: Number of toots to collect
            since_id: Collect toots after this ID
            
        Returns:
            List of DataPoint objects
        """
        
        method = kwargs.get('method', 'timeline')
        limit = kwargs.get('limit', 100)
        
        try:
            if method == 'timeline':
                return self._collect_timeline(limit, kwargs.get('timeline_type', 'public'))
            elif method == 'search':
                return self._collect_search(kwargs.get('query', ''), limit)
            elif method == 'hashtag':
                return self._collect_hashtag(kwargs.get('query', ''), limit)
            elif method == 'trending':
                return self._collect_trending(limit)
            else:
                logger.error(f"Unknown collection method: {method}")
                return []
                
        except Exception as e:
            logger.error(f"Data collection failed: {e}")
            return []
    
    def _collect_timeline(self, limit: int, timeline_type: str = 'public') -> List[DataPoint]:
        """Collect from public timeline"""
        
        data_points = []
        
        try:
            # Build URL
            if timeline_type == 'public':
                url = f"{self.api_base}/timelines/public"
            elif timeline_type == 'local':
                url = f"{self.api_base}/timelines/public?local=true"
            else:
                logger.error(f"Unknown timeline type: {timeline_type}")
                return []
            
            # Parameters
            params = {
                'limit': min(limit, self.config.max_toots_per_request),
                'only_media': False
            }
            
            collected = 0
            max_id = None
            
            while collected < limit:
                if max_id:
                    params['max_id'] = max_id
                
                response = self.make_request(url, params=params)
                
                if not response or response.status_code != 200:
                    logger.error(f"Timeline request failed: {response.status_code if response else 'No response'}")
                    break
                
                toots = response.json()
                
                if not toots:
                    logger.info("No more toots available")
                    break
                
                # Process toots
                for toot in toots:
                    if collected >= limit:
                        break
                    
                    data_point = self._parse_toot(toot)
                    if data_point:
                        data_points.append(data_point)
                        collected += 1
                
                # Update max_id for pagination
                if toots:
                    max_id = toots[-1]['id']
                
                # Rate limiting
                time.sleep(self.config.rate_limit_delay)
            
            logger.info(f"Collected {len(data_points)} toots from {timeline_type} timeline")
            
        except Exception as e:
            logger.error(f"Timeline collection failed: {e}")
        
        return data_points
    
    def _collect_search(self, query: str, limit: int) -> List[DataPoint]:
        """Search for toots containing specific terms"""
        
        data_points = []
        
        try:
            url = f"{self.api_base}/search"
            
            params = {
                'q': query,
                'type': 'statuses',
                'limit': min(limit, self.config.max_toots_per_request),
                'resolve': True
            }
            
            response = self.make_request(url, params=params)
            
            if not response or response.status_code != 200:
                logger.error(f"Search request failed: {response.status_code if response else 'No response'}")
                return []
            
            search_results = response.json()
            toots = search_results.get('statuses', [])
            
            # Process search results
            for toot in toots[:limit]:
                data_point = self._parse_toot(toot)
                if data_point:
                    data_points.append(data_point)
            
            logger.info(f"Collected {len(data_points)} toots from search: '{query}'")
            
        except Exception as e:
            logger.error(f"Search collection failed: {e}")
        
        return data_points
    
    def _collect_hashtag(self, hashtag: str, limit: int) -> List[DataPoint]:
        """Collect toots from a specific hashtag"""
        
        data_points = []
        hashtag = hashtag.lstrip('#')  # Remove # if present
        
        try:
            url = f"{self.api_base}/timelines/tag/{hashtag}"
            
            params = {
                'limit': min(limit, self.config.max_toots_per_request),
                'only_media': False
            }
            
            collected = 0
            max_id = None
            
            while collected < limit:
                if max_id:
                    params['max_id'] = max_id
                
                response = self.make_request(url, params=params)
                
                if not response or response.status_code != 200:
                    logger.error(f"Hashtag request failed: {response.status_code if response else 'No response'}")
                    break
                
                toots = response.json()
                
                if not toots:
                    logger.info(f"No more toots for hashtag #{hashtag}")
                    break
                
                # Process toots
                for toot in toots:
                    if collected >= limit:
                        break
                    
                    data_point = self._parse_toot(toot)
                    if data_point:
                        data_points.append(data_point)
                        collected += 1
                
                # Update max_id for pagination
                if toots:
                    max_id = toots[-1]['id']
                
                # Rate limiting
                time.sleep(self.config.rate_limit_delay)
            
            logger.info(f"Collected {len(data_points)} toots from hashtag #{hashtag}")
            
        except Exception as e:
            logger.error(f"Hashtag collection failed: {e}")
        
        return data_points
    
    def _collect_trending(self, limit: int) -> List[DataPoint]:
        """Collect trending hashtags and related toots"""
        
        data_points = []
        
        try:
            # Get trending hashtags
            url = f"{self.api_base}/trends"
            
            response = self.make_request(url)
            
            if not response or response.status_code != 200:
                logger.error(f"Trending request failed: {response.status_code if response else 'No response'}")
                return []
            
            trends = response.json()
            
            # Collect toots from trending hashtags
            toots_per_hashtag = max(1, limit // len(trends)) if trends else limit
            
            for trend in trends[:10]:  # Top 10 trends
                hashtag = trend.get('name', '').lstrip('#')
                if hashtag:
                    hashtag_toots = self._collect_hashtag(hashtag, toots_per_hashtag)
                    data_points.extend(hashtag_toots)
                    
                    if len(data_points) >= limit:
                        break
            
            logger.info(f"Collected {len(data_points)} toots from trending hashtags")
            
        except Exception as e:
            logger.error(f"Trending collection failed: {e}")
        
        return data_points[:limit]
    
    def _parse_toot(self, toot: Dict[str, Any]) -> Optional[DataPoint]:
        """Parse Mastodon toot into DataPoint"""
        
        try:
            # Skip reblogs if not wanted
            if toot.get('reblog') and not self.config.include_reblogs:
                return None
            
            # Skip replies if not wanted
            if toot.get('in_reply_to_id') and not self.config.include_replies:
                return None
            
            # Extract text content
            content = toot.get('content', '')
            
            # Remove HTML tags (basic)
            import re
            content = re.sub(r'<[^>]+>', '', content)
            content = content.strip()
            
            if not content:
                return None
            
            # Check language filter
            toot_language = toot.get('language', 'en')
            if self.config.search_languages and toot_language not in self.config.search_languages:
                return None
            
            # Extract metadata
            account = toot.get('account', {})
            
            metadata = {
                'toot_id': toot.get('id'),
                'account_id': account.get('id'),
                'username': account.get('username'),
                'display_name': account.get('display_name'),
                'account_url': account.get('url'),
                'followers_count': account.get('followers_count', 0),
                'following_count': account.get('following_count', 0),
                'statuses_count': account.get('statuses_count', 0),
                'created_at': toot.get('created_at'),
                'language': toot_language,
                'visibility': toot.get('visibility', 'public'),
                'replies_count': toot.get('replies_count', 0),
                'reblogs_count': toot.get('reblogs_count', 0),
                'favourites_count': toot.get('favourites_count', 0),
                'sensitive': toot.get('sensitive', False),
                'spoiler_text': toot.get('spoiler_text', ''),
                'tags': [tag.get('name') for tag in toot.get('tags', [])],
                'mentions': [mention.get('username') for mention in toot.get('mentions', [])],
                'media_attachments': len(toot.get('media_attachments', [])),
                'instance_url': self.base_url,
                'toot_url': toot.get('url'),
                'reblog': bool(toot.get('reblog')),
                'in_reply_to': toot.get('in_reply_to_id') is not None
            }
            
            # Parse timestamp
            timestamp = datetime.now()
            if toot.get('created_at'):
                try:
                    timestamp = datetime.fromisoformat(toot['created_at'].replace('Z', '+00:00'))
                except:
                    pass
            
            return DataPoint(
                text=content,
                source='mastodon',
                timestamp=timestamp,
                metadata=metadata
            )
            
        except Exception as e:
            logger.warning(f"Failed to parse toot: {e}")
            return None
    
    def get_instance_info(self) -> Dict[str, Any]:
        """Get information about the Mastodon instance"""
        
        try:
            response = self.make_request(f"{self.api_base}/instance")
            
            if response and response.status_code == 200:
                return response.json()
            else:
                return {}
                
        except Exception as e:
            logger.error(f"Failed to get instance info: {e}")
            return {}
    
    def search_instances(self, query: str) -> List[str]:
        """Search for Mastodon instances (basic implementation)"""
        
        # This would typically use a service like instances.social
        # For now, return some popular instances
        popular_instances = [
            "https://mastodon.social",
            "https://mastodon.online",
            "https://mstdn.social",
            "https://fosstodon.org",
            "https://mas.to",
            "https://mastodon.world",
            "https://hachyderm.io",
            "https://infosec.exchange",
            "https://mastodon.technology"
        ]
        
        # Filter by query if provided
        if query:
            return [instance for instance in popular_instances if query.lower() in instance.lower()]
        
        return popular_instances

# Factory function
def create_mastodon_connector(instance_url: str = "https://mastodon.social",
                             access_token: str = None,
                             rate_limit_delay: float = 1.0,
                             search_languages: List[str] = None) -> MastodonConnector:
    """
    Create Mastodon connector with configuration
    
    Args:
        instance_url: Mastodon instance URL
        access_token: Access token for authenticated requests
        rate_limit_delay: Delay between requests
        search_languages: Languages to filter
        
    Returns:
        Configured MastodonConnector
    """
    
    config = MastodonConfig(
        instance_url=instance_url,
        access_token=access_token,
        rate_limit_delay=rate_limit_delay,
        search_languages=search_languages or ['en', 'ur']
    )
    
    return MastodonConnector(config)

# CLI interface
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Mastodon Data Collector")
    parser.add_argument("--instance", default="https://mastodon.social", 
                       help="Mastodon instance URL")
    parser.add_argument("--token", help="Access token for authenticated requests")
    parser.add_argument("--method", choices=['timeline', 'search', 'hashtag', 'trending'],
                       default='timeline', help="Collection method")
    parser.add_argument("--query", help="Search query or hashtag")
    parser.add_argument("--limit", type=int, default=50, help="Number of toots to collect")
    parser.add_argument("--timeline-type", choices=['public', 'local'], default='public',
                       help="Timeline type for timeline method")
    parser.add_argument("--output", help="Output file for collected data")
    parser.add_argument("--test", action="store_true", help="Test connection only")
    
    args = parser.parse_args()
    
    # Create connector
    connector = create_mastodon_connector(
        instance_url=args.instance,
        access_token=args.token
    )
    
    # Test connection
    if args.test:
        if connector.test_connection():
            print("✓ Connection successful")
            instance_info = connector.get_instance_info()
            print(f"Instance: {instance_info.get('title', 'Unknown')}")
            print(f"Version: {instance_info.get('version', 'Unknown')}")
            print(f"Users: {instance_info.get('stats', {}).get('user_count', 'Unknown')}")
        else:
            print("✗ Connection failed")
        exit()
    
    # Collect data
    print(f"Collecting data using method: {args.method}")
    
    kwargs = {
        'method': args.method,
        'limit': args.limit
    }
    
    if args.query:
        kwargs['query'] = args.query
    
    if args.method == 'timeline':
        kwargs['timeline_type'] = args.timeline_type
    
    data_points = connector.collect_data(**kwargs)
    
    print(f"Collected {len(data_points)} toots")
    
    # Save or display results
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            for dp in data_points:
                f.write(json.dumps({
                    'text': dp.text,
                    'source': dp.source,
                    'timestamp': dp.timestamp.isoformat(),
                    'metadata': dp.metadata
                }, ensure_ascii=False) + '\n')
        print(f"Data saved to {args.output}")
    else:
        # Display sample
        for i, dp in enumerate(data_points[:5]):
            print(f"\n--- Toot {i+1} ---")
            print(f"User: @{dp.metadata.get('username', 'unknown')}")
            print(f"Text: {dp.text[:200]}{'...' if len(dp.text) > 200 else ''}")
            print(f"Time: {dp.timestamp}")
            print(f"Engagement: {dp.metadata.get('favourites_count', 0)} favs, "
                  f"{dp.metadata.get('reblogs_count', 0)} boosts")