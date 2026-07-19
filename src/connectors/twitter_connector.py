#!/usr/bin/env python3
"""
Dark Watch AI v2.0 - Twitter/X Connector
Collects data from Twitter/X for threat analysis
"""

import os
import json
import time
import logging
import requests
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass
from urllib.parse import urljoin, urlencode

from base_connector import BaseConnector, ConnectorConfig, DataPoint

logger = logging.getLogger(__name__)

@dataclass
class TwitterConfig(ConnectorConfig):
    """Twitter-specific configuration"""
    bearer_token: str = None
    api_key: str = None
    api_secret: str = None
    access_token: str = None
    access_token_secret: str = None
    api_version: str = "2"  # Twitter API v2
    max_results: int = 100
    include_retweets: bool = False
    include_replies: bool = False
    tweet_fields: List[str] = None
    user_fields: List[str] = None
    expansions: List[str] = None
    
    def __post_init__(self):
        super().__post_init__()
        if self.tweet_fields is None:
            self.tweet_fields = [
                'id', 'text', 'created_at', 'author_id', 'public_metrics',
                'context_annotations', 'entities', 'geo', 'in_reply_to_user_id',
                'lang', 'possibly_sensitive', 'referenced_tweets', 'reply_settings',
                'source', 'withheld'
            ]
        if self.user_fields is None:
            self.user_fields = [
                'id', 'name', 'username', 'created_at', 'description',
                'location', 'public_metrics', 'verified', 'verified_type'
            ]
        if self.expansions is None:
            self.expansions = [
                'author_id', 'referenced_tweets.id', 'referenced_tweets.id.author_id'
            ]

class TwitterConnector(BaseConnector):
    """
    Twitter/X connector for social media monitoring
    Supports both API v1.1 and v2
    """
    
    def __init__(self, config: TwitterConfig):
        """Initialize Twitter connector"""
        
        super().__init__(config)
        self.config = config
        
        if config.api_version == "2":
            self.base_url = "https://api.twitter.com/2"
        else:
            self.base_url = "https://api.twitter.com/1.1"
        
        # Setup headers
        self.headers = {
            'Accept': 'application/json',
            'User-Agent': 'DarkWatchAI/2.0'
        }
        
        # Authentication
        if config.bearer_token:
            self.headers['Authorization'] = f'Bearer {config.bearer_token}'
        elif config.api_key and config.api_secret:
            # OAuth 1.0a setup would go here
            logger.warning("OAuth 1.0a not implemented, using bearer token only")
        
        logger.info("TwitterConnector initialized")
    
    def test_connection(self) -> bool:
        """Test connection to Twitter API"""
        
        try:
            if self.config.api_version == "2":
                # Test with user lookup
                url = f"{self.base_url}/users/me"
                response = self.make_request(url)
            else:
                # Test with rate limit status
                url = f"{self.base_url}/application/rate_limit_status.json"
                response = self.make_request(url)
            
            if response and response.status_code == 200:
                logger.info("Twitter connection successful")
                return True
            else:
                logger.error(f"Twitter connection failed: {response.status_code if response else 'No response'}")
                return False
                
        except Exception as e:
            logger.error(f"Twitter connection test failed: {e}")
            return False
    
    def collect_data(self, **kwargs) -> List[DataPoint]:
        """
        Collect data from Twitter
        
        Args:
            method: 'search', 'user_timeline', 'hashtag', 'trending'
            query: Search query or hashtag
            user_id: User ID for timeline
            username: Username for timeline
            max_results: Number of tweets to collect
            start_time: Start time for search (ISO format)
            end_time: End time for search (ISO format)
            
        Returns:
            List of DataPoint objects
        """
        
        method = kwargs.get('method', 'search')
        max_results = kwargs.get('max_results', self.config.max_results)
        
        try:
            if method == 'search':
                return self._collect_search(
                    kwargs.get('query', ''),
                    max_results,
                    kwargs.get('start_time'),
                    kwargs.get('end_time')
                )
            elif method == 'user_timeline':
                return self._collect_user_timeline(
                    kwargs.get('user_id'),
                    kwargs.get('username'),
                    max_results
                )
            elif method == 'hashtag':
                hashtag = kwargs.get('query', '').lstrip('#')
                return self._collect_search(f"#{hashtag}", max_results)
            elif method == 'trending':
                return self._collect_trending(kwargs.get('woeid', 1))  # 1 = Worldwide
            else:
                logger.error(f"Unknown collection method: {method}")
                return []
                
        except Exception as e:
            logger.error(f"Twitter data collection failed: {e}")
            return []
    
    def _collect_search(self, query: str, max_results: int, 
                       start_time: str = None, end_time: str = None) -> List[DataPoint]:
        """Search for tweets"""
        
        data_points = []
        
        try:
            if self.config.api_version == "2":
                url = f"{self.base_url}/tweets/search/recent"
                
                params = {
                    'query': query,
                    'max_results': min(max_results, 100),  # API limit
                    'tweet.fields': ','.join(self.config.tweet_fields),
                    'user.fields': ','.join(self.config.user_fields),
                    'expansions': ','.join(self.config.expansions)
                }
                
                if start_time:
                    params['start_time'] = start_time
                if end_time:
                    params['end_time'] = end_time
                
                # Handle retweets and replies
                if not self.config.include_retweets:
                    if 'is:retweet' not in query:
                        params['query'] += ' -is:retweet'
                
                if not self.config.include_replies:
                    if 'is:reply' not in query:
                        params['query'] += ' -is:reply'
                
                collected = 0
                next_token = None
                
                while collected < max_results:
                    if next_token:
                        params['next_token'] = next_token
                    
                    response = self.make_request(url, params=params)
                    
                    if not response or response.status_code != 200:
                        logger.error(f"Search request failed: {response.status_code if response else 'No response'}")
                        break
                    
                    data = response.json()
                    
                    if 'data' not in data:
                        logger.info("No more tweets found")
                        break
                    
                    tweets = data['data']
                    users = {user['id']: user for user in data.get('includes', {}).get('users', [])}
                    
                    # Process tweets
                    for tweet in tweets:
                        if collected >= max_results:
                            break
                        
                        data_point = self._parse_tweet_v2(tweet, users)
                        if data_point:
                            data_points.append(data_point)
                            collected += 1
                    
                    # Check for next page
                    next_token = data.get('meta', {}).get('next_token')
                    if not next_token:
                        break
                    
                    # Rate limiting
                    time.sleep(self.config.rate_limit_delay)
            
            else:
                # API v1.1 implementation
                url = f"{self.base_url}/search/tweets.json"
                
                params = {
                    'q': query,
                    'count': min(max_results, 100),
                    'result_type': 'recent',
                    'include_entities': 'true',
                    'tweet_mode': 'extended'
                }
                
                if not self.config.include_retweets:
                    params['include_rts'] = 'false'
                
                response = self.make_request(url, params=params)
                
                if response and response.status_code == 200:
                    data = response.json()
                    tweets = data.get('statuses', [])
                    
                    for tweet in tweets[:max_results]:
                        data_point = self._parse_tweet_v1(tweet)
                        if data_point:
                            data_points.append(data_point)
            
            logger.info(f"Collected {len(data_points)} tweets for query: '{query}'")
            
        except Exception as e:
            logger.error(f"Search collection failed: {e}")
        
        return data_points
    
    def _collect_user_timeline(self, user_id: str = None, username: str = None, 
                              max_results: int = 100) -> List[DataPoint]:
        """Collect tweets from user timeline"""
        
        data_points = []
        
        try:
            if self.config.api_version == "2":
                if user_id:
                    url = f"{self.base_url}/users/{user_id}/tweets"
                elif username:
                    # First get user ID
                    user_url = f"{self.base_url}/users/by/username/{username}"
                    user_response = self.make_request(user_url)
                    
                    if not user_response or user_response.status_code != 200:
                        logger.error(f"Failed to get user ID for {username}")
                        return []
                    
                    user_data = user_response.json()
                    user_id = user_data['data']['id']
                    url = f"{self.base_url}/users/{user_id}/tweets"
                else:
                    logger.error("Either user_id or username must be provided")
                    return []
                
                params = {
                    'max_results': min(max_results, 100),
                    'tweet.fields': ','.join(self.config.tweet_fields),
                    'user.fields': ','.join(self.config.user_fields),
                    'expansions': ','.join(self.config.expansions)
                }
                
                # Handle retweets and replies
                excludes = []
                if not self.config.include_retweets:
                    excludes.append('retweets')
                if not self.config.include_replies:
                    excludes.append('replies')
                
                if excludes:
                    params['exclude'] = ','.join(excludes)
                
                collected = 0
                pagination_token = None
                
                while collected < max_results:
                    if pagination_token:
                        params['pagination_token'] = pagination_token
                    
                    response = self.make_request(url, params=params)
                    
                    if not response or response.status_code != 200:
                        logger.error(f"Timeline request failed: {response.status_code if response else 'No response'}")
                        break
                    
                    data = response.json()
                    
                    if 'data' not in data:
                        logger.info("No more tweets in timeline")
                        break
                    
                    tweets = data['data']
                    users = {user['id']: user for user in data.get('includes', {}).get('users', [])}
                    
                    # Process tweets
                    for tweet in tweets:
                        if collected >= max_results:
                            break
                        
                        data_point = self._parse_tweet_v2(tweet, users)
                        if data_point:
                            data_points.append(data_point)
                            collected += 1
                    
                    # Check for next page
                    pagination_token = data.get('meta', {}).get('next_token')
                    if not pagination_token:
                        break
                    
                    time.sleep(self.config.rate_limit_delay)
            
            logger.info(f"Collected {len(data_points)} tweets from user timeline")
            
        except Exception as e:
            logger.error(f"Timeline collection failed: {e}")
        
        return data_points
    
    def _collect_trending(self, woeid: int = 1) -> List[DataPoint]:
        """Collect trending topics"""
        
        data_points = []
        
        try:
            if self.config.api_version == "1.1":
                url = f"{self.base_url}/trends/place.json"
                params = {'id': woeid}
                
                response = self.make_request(url, params=params)
                
                if response and response.status_code == 200:
                    data = response.json()
                    trends = data[0]['trends'] if data else []
                    
                    for trend in trends:
                        # Create a data point for each trend
                        text = f"Trending: {trend['name']}"
                        if trend.get('query'):
                            text += f" (Query: {trend['query']})"
                        
                        metadata = {
                            'trend_name': trend['name'],
                            'query': trend.get('query'),
                            'url': trend.get('url'),
                            'tweet_volume': trend.get('tweet_volume'),
                            'woeid': woeid,
                            'content_type': 'trend'
                        }
                        
                        data_point = DataPoint(
                            text=text,
                            source='twitter',
                            timestamp=datetime.now(),
                            metadata=metadata
                        )
                        
                        data_points.append(data_point)
            
            logger.info(f"Collected {len(data_points)} trending topics")
            
        except Exception as e:
            logger.error(f"Trending collection failed: {e}")
        
        return data_points
    
    def _parse_tweet_v2(self, tweet: Dict[str, Any], users: Dict[str, Any]) -> Optional[DataPoint]:
        """Parse Twitter API v2 tweet into DataPoint"""
        
        try:
            text = tweet.get('text', '')
            
            if not text:
                return None
            
            # Get user info
            author_id = tweet.get('author_id')
            user_info = users.get(author_id, {})
            
            # Extract metadata
            metadata = {
                'tweet_id': tweet.get('id'),
                'author_id': author_id,
                'username': user_info.get('username'),
                'display_name': user_info.get('name'),
                'user_verified': user_info.get('verified', False),
                'user_description': user_info.get('description'),
                'user_location': user_info.get('location'),
                'user_followers': user_info.get('public_metrics', {}).get('followers_count', 0),
                'user_following': user_info.get('public_metrics', {}).get('following_count', 0),
                'retweet_count': tweet.get('public_metrics', {}).get('retweet_count', 0),
                'like_count': tweet.get('public_metrics', {}).get('like_count', 0),
                'reply_count': tweet.get('public_metrics', {}).get('reply_count', 0),
                'quote_count': tweet.get('public_metrics', {}).get('quote_count', 0),
                'lang': tweet.get('lang'),
                'possibly_sensitive': tweet.get('possibly_sensitive', False),
                'source': tweet.get('source'),
                'in_reply_to_user_id': tweet.get('in_reply_to_user_id'),
                'context_annotations': tweet.get('context_annotations', []),
                'entities': tweet.get('entities', {}),
                'geo': tweet.get('geo'),
                'referenced_tweets': tweet.get('referenced_tweets', []),
                'content_type': 'tweet'
            }
            
            # Parse timestamp
            timestamp = datetime.now()
            if tweet.get('created_at'):
                timestamp = datetime.fromisoformat(tweet['created_at'].replace('Z', '+00:00'))
            
            return DataPoint(
                text=text,
                source='twitter',
                timestamp=timestamp,
                metadata=metadata
            )
            
        except Exception as e:
            logger.warning(f"Failed to parse tweet v2: {e}")
            return None
    
    def _parse_tweet_v1(self, tweet: Dict[str, Any]) -> Optional[DataPoint]:
        """Parse Twitter API v1.1 tweet into DataPoint"""
        
        try:
            # Use full_text if available (extended mode)
            text = tweet.get('full_text') or tweet.get('text', '')
            
            if not text:
                return None
            
            user = tweet.get('user', {})
            
            # Extract metadata
            metadata = {
                'tweet_id': tweet.get('id_str'),
                'author_id': user.get('id_str'),
                'username': user.get('screen_name'),
                'display_name': user.get('name'),
                'user_verified': user.get('verified', False),
                'user_description': user.get('description'),
                'user_location': user.get('location'),
                'user_followers': user.get('followers_count', 0),
                'user_following': user.get('friends_count', 0),
                'retweet_count': tweet.get('retweet_count', 0),
                'favorite_count': tweet.get('favorite_count', 0),
                'lang': tweet.get('lang'),
                'possibly_sensitive': tweet.get('possibly_sensitive', False),
                'source': tweet.get('source'),
                'in_reply_to_user_id': tweet.get('in_reply_to_user_id_str'),
                'in_reply_to_status_id': tweet.get('in_reply_to_status_id_str'),
                'entities': tweet.get('entities', {}),
                'geo': tweet.get('geo'),
                'coordinates': tweet.get('coordinates'),
                'place': tweet.get('place'),
                'is_quote_status': tweet.get('is_quote_status', False),
                'content_type': 'tweet'
            }
            
            # Parse timestamp
            timestamp = datetime.now()
            if tweet.get('created_at'):
                timestamp = datetime.strptime(tweet['created_at'], '%a %b %d %H:%M:%S %z %Y')
            
            return DataPoint(
                text=text,
                source='twitter',
                timestamp=timestamp,
                metadata=metadata
            )
            
        except Exception as e:
            logger.warning(f"Failed to parse tweet v1: {e}")
            return None

# Factory function
def create_twitter_connector(bearer_token: str = None,
                           api_key: str = None,
                           api_secret: str = None,
                           access_token: str = None,
                           access_token_secret: str = None,
                           api_version: str = "2",
                           rate_limit_delay: float = 1.0,
                           include_retweets: bool = False,
                           include_replies: bool = False) -> TwitterConnector:
    """
    Create Twitter connector with configuration
    
    Args:
        bearer_token: Twitter API Bearer Token
        api_key: Twitter API Key
        api_secret: Twitter API Secret
        access_token: Twitter Access Token
        access_token_secret: Twitter Access Token Secret
        api_version: API version ("1.1" or "2")
        rate_limit_delay: Delay between requests
        include_retweets: Whether to include retweets
        include_replies: Whether to include replies
        
    Returns:
        Configured TwitterConnector
    """
    
    config = TwitterConfig(
        bearer_token=bearer_token,
        api_key=api_key,
        api_secret=api_secret,
        access_token=access_token,
        access_token_secret=access_token_secret,
        api_version=api_version,
        rate_limit_delay=rate_limit_delay,
        include_retweets=include_retweets,
        include_replies=include_replies
    )
    
    return TwitterConnector(config)

# CLI interface
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Twitter Data Collector")
    parser.add_argument("--bearer-token", help="Twitter API Bearer Token")
    parser.add_argument("--api-key", help="Twitter API Key")
    parser.add_argument("--api-secret", help="Twitter API Secret")
    parser.add_argument("--access-token", help="Twitter Access Token")
    parser.add_argument("--access-token-secret", help="Twitter Access Token Secret")
    parser.add_argument("--api-version", choices=['1.1', '2'], default='2', help="API version")
    parser.add_argument("--method", choices=['search', 'user_timeline', 'hashtag', 'trending'],
                       default='search', help="Collection method")
    parser.add_argument("--query", help="Search query or hashtag")
    parser.add_argument("--user-id", help="User ID for timeline")
    parser.add_argument("--username", help="Username for timeline")
    parser.add_argument("--max-results", type=int, default=100, help="Number of tweets to collect")
    parser.add_argument("--include-retweets", action="store_true", help="Include retweets")
    parser.add_argument("--include-replies", action="store_true", help="Include replies")
    parser.add_argument("--output", help="Output file for collected data")
    parser.add_argument("--test", action="store_true", help="Test connection only")
    
    args = parser.parse_args()
    
    # Create connector
    connector = create_twitter_connector(
        bearer_token=args.bearer_token,
        api_key=args.api_key,
        api_secret=args.api_secret,
        access_token=args.access_token,
        access_token_secret=args.access_token_secret,
        api_version=args.api_version,
        include_retweets=args.include_retweets,
        include_replies=args.include_replies
    )
    
    # Test connection
    if args.test:
        if connector.test_connection():
            print("✓ Twitter connection successful")
        else:
            print("✗ Twitter connection failed")
        exit()
    
    # Collect data
    print(f"Collecting data using method: {args.method}")
    
    kwargs = {
        'method': args.method,
        'max_results': args.max_results
    }
    
    if args.query:
        kwargs['query'] = args.query
    
    if args.user_id:
        kwargs['user_id'] = args.user_id
    
    if args.username:
        kwargs['username'] = args.username
    
    data_points = connector.collect_data(**kwargs)
    
    print(f"Collected {len(data_points)} items")
    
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
        for i, dp in enumerate(data_points[:3]):
            print(f"\n--- Tweet {i+1} ---")
            print(f"Author: @{dp.metadata.get('username', 'unknown')}")
            print(f"Verified: {dp.metadata.get('user_verified', False)}")
            print(f"Likes: {dp.metadata.get('like_count', 0)}")
            print(f"Retweets: {dp.metadata.get('retweet_count', 0)}")
            print(f"Text: {dp.text[:200]}{'...' if len(dp.text) > 200 else ''}")
            print(f"Time: {dp.timestamp}")