#!/usr/bin/env python3
"""
Dark Watch AI v2.0 - Reddit Connector
Collects data from Reddit for threat analysis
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
class RedditConfig(ConnectorConfig):
    """Reddit-specific configuration"""
    client_id: str = None
    client_secret: str = None
    user_agent: str = "DarkWatchAI/2.0 (Threat Detection Bot)"
    max_posts_per_request: int = 100
    include_comments: bool = True
    max_comments_per_post: int = 50
    min_score_threshold: int = 0  # Minimum post/comment score
    subreddits: List[str] = None
    
    def __post_init__(self):
        super().__post_init__()
        if self.subreddits is None:
            self.subreddits = [
                'worldnews', 'news', 'politics', 'security', 'cybersecurity',
                'privacy', 'conspiracy', 'unpopularopinion', 'changemyview'
            ]

class RedditConnector(BaseConnector):
    """
    Reddit connector for social media monitoring
    Supports OAuth2 authentication and public data access
    """
    
    def __init__(self, config: RedditConfig):
        """Initialize Reddit connector"""
        
        super().__init__(config)
        self.config = config
        self.base_url = "https://www.reddit.com"
        self.oauth_url = "https://oauth.reddit.com"
        
        # Setup headers
        self.headers = {
            'User-Agent': config.user_agent,
            'Accept': 'application/json'
        }
        
        # Authentication
        self.access_token = None
        self.token_expires = None
        
        if config.client_id and config.client_secret:
            self._authenticate()
        
        logger.info("RedditConnector initialized")
    
    def _authenticate(self) -> bool:
        """Authenticate with Reddit API using OAuth2"""
        
        try:
            auth_url = "https://www.reddit.com/api/v1/access_token"
            
            auth_data = {
                'grant_type': 'client_credentials'
            }
            
            auth_headers = {
                'User-Agent': self.config.user_agent
            }
            
            response = requests.post(
                auth_url,
                data=auth_data,
                headers=auth_headers,
                auth=(self.config.client_id, self.config.client_secret),
                timeout=30
            )
            
            if response.status_code == 200:
                token_data = response.json()
                self.access_token = token_data.get('access_token')
                expires_in = token_data.get('expires_in', 3600)
                self.token_expires = datetime.now() + timedelta(seconds=expires_in - 60)
                
                # Update headers with token
                self.headers['Authorization'] = f'Bearer {self.access_token}'
                
                logger.info("Reddit authentication successful")
                return True
            else:
                logger.error(f"Reddit authentication failed: {response.status_code}")
                return False
                
        except Exception as e:
            logger.error(f"Reddit authentication error: {e}")
            return False
    
    def _check_token_validity(self) -> bool:
        """Check if access token is still valid"""
        
        if not self.access_token or not self.token_expires:
            return False
        
        return datetime.now() < self.token_expires
    
    def _make_reddit_request(self, url: str, params: Dict[str, Any] = None) -> Optional[requests.Response]:
        """Make authenticated request to Reddit API"""
        
        # Check token validity
        if self.access_token and not self._check_token_validity():
            logger.info("Token expired, re-authenticating...")
            self._authenticate()
        
        # Use OAuth endpoint if authenticated
        if self.access_token:
            base_url = self.oauth_url
        else:
            base_url = self.base_url
            # Add .json for public API
            if not url.endswith('.json'):
                url += '.json'
        
        full_url = urljoin(base_url, url)
        
        return self.make_request(full_url, params=params)
    
    def test_connection(self) -> bool:
        """Test connection to Reddit"""
        
        try:
            # Test with a simple subreddit request
            response = self._make_reddit_request('/r/test/hot')
            
            if response and response.status_code == 200:
                logger.info("Reddit connection successful")
                return True
            else:
                logger.error(f"Reddit connection failed: {response.status_code if response else 'No response'}")
                return False
                
        except Exception as e:
            logger.error(f"Reddit connection test failed: {e}")
            return False
    
    def collect_data(self, **kwargs) -> List[DataPoint]:
        """
        Collect data from Reddit
        
        Args:
            method: 'subreddit', 'search', 'user', 'multireddit'
            subreddit: Subreddit name
            sort: 'hot', 'new', 'top', 'rising'
            time_filter: 'hour', 'day', 'week', 'month', 'year', 'all'
            query: Search query
            limit: Number of posts to collect
            
        Returns:
            List of DataPoint objects
        """
        
        method = kwargs.get('method', 'subreddit')
        limit = kwargs.get('limit', 100)
        
        try:
            if method == 'subreddit':
                return self._collect_subreddit(
                    kwargs.get('subreddit', 'worldnews'),
                    kwargs.get('sort', 'hot'),
                    kwargs.get('time_filter', 'day'),
                    limit
                )
            elif method == 'search':
                return self._collect_search(
                    kwargs.get('query', ''),
                    kwargs.get('subreddit', 'all'),
                    kwargs.get('sort', 'relevance'),
                    kwargs.get('time_filter', 'week'),
                    limit
                )
            elif method == 'multireddit':
                return self._collect_multireddit(
                    kwargs.get('subreddits', self.config.subreddits),
                    kwargs.get('sort', 'hot'),
                    limit
                )
            else:
                logger.error(f"Unknown collection method: {method}")
                return []
                
        except Exception as e:
            logger.error(f"Reddit data collection failed: {e}")
            return []
    
    def _collect_subreddit(self, subreddit: str, sort: str, time_filter: str, limit: int) -> List[DataPoint]:
        """Collect posts from a specific subreddit"""
        
        data_points = []
        
        try:
            # Build URL
            url = f"/r/{subreddit}/{sort}"
            
            params = {
                'limit': min(limit, self.config.max_posts_per_request),
                'raw_json': 1
            }
            
            if sort == 'top' and time_filter:
                params['t'] = time_filter
            
            collected = 0
            after = None
            
            while collected < limit:
                if after:
                    params['after'] = after
                
                response = self._make_reddit_request(url, params=params)
                
                if not response or response.status_code != 200:
                    logger.error(f"Subreddit request failed: {response.status_code if response else 'No response'}")
                    break
                
                data = response.json()
                
                if 'data' not in data or 'children' not in data['data']:
                    logger.error("Invalid Reddit response format")
                    break
                
                posts = data['data']['children']
                
                if not posts:
                    logger.info(f"No more posts in r/{subreddit}")
                    break
                
                # Process posts
                for post in posts:
                    if collected >= limit:
                        break
                    
                    post_data = post.get('data', {})
                    
                    # Parse post
                    data_point = self._parse_post(post_data)
                    if data_point:
                        data_points.append(data_point)
                        collected += 1
                    
                    # Collect comments if enabled
                    if self.config.include_comments and post_data.get('id'):
                        comments = self._collect_post_comments(
                            subreddit, 
                            post_data['id'],
                            self.config.max_comments_per_post
                        )
                        data_points.extend(comments)
                
                # Update pagination
                after = data['data'].get('after')
                if not after:
                    break
                
                # Rate limiting
                time.sleep(self.config.rate_limit_delay)
            
            logger.info(f"Collected {len(data_points)} items from r/{subreddit}")
            
        except Exception as e:
            logger.error(f"Subreddit collection failed: {e}")
        
        return data_points
    
    def _collect_search(self, query: str, subreddit: str, sort: str, time_filter: str, limit: int) -> List[DataPoint]:
        """Search Reddit for specific content"""
        
        data_points = []
        
        try:
            url = f"/r/{subreddit}/search"
            
            params = {
                'q': query,
                'sort': sort,
                'restrict_sr': 'on' if subreddit != 'all' else 'off',
                'limit': min(limit, self.config.max_posts_per_request),
                'raw_json': 1
            }
            
            if sort == 'top' and time_filter:
                params['t'] = time_filter
            
            collected = 0
            after = None
            
            while collected < limit:
                if after:
                    params['after'] = after
                
                response = self._make_reddit_request(url, params=params)
                
                if not response or response.status_code != 200:
                    logger.error(f"Search request failed: {response.status_code if response else 'No response'}")
                    break
                
                data = response.json()
                
                if 'data' not in data or 'children' not in data['data']:
                    break
                
                posts = data['data']['children']
                
                if not posts:
                    logger.info(f"No more search results for '{query}'")
                    break
                
                # Process posts
                for post in posts:
                    if collected >= limit:
                        break
                    
                    post_data = post.get('data', {})
                    
                    data_point = self._parse_post(post_data)
                    if data_point:
                        data_points.append(data_point)
                        collected += 1
                
                # Update pagination
                after = data['data'].get('after')
                if not after:
                    break
                
                time.sleep(self.config.rate_limit_delay)
            
            logger.info(f"Collected {len(data_points)} items from search: '{query}'")
            
        except Exception as e:
            logger.error(f"Search collection failed: {e}")
        
        return data_points
    
    def _collect_multireddit(self, subreddits: List[str], sort: str, limit: int) -> List[DataPoint]:
        """Collect from multiple subreddits"""
        
        all_data_points = []
        posts_per_subreddit = max(1, limit // len(subreddits))
        
        for subreddit in subreddits:
            try:
                data_points = self._collect_subreddit(subreddit, sort, 'day', posts_per_subreddit)
                all_data_points.extend(data_points)
                
                if len(all_data_points) >= limit:
                    break
                    
            except Exception as e:
                logger.warning(f"Failed to collect from r/{subreddit}: {e}")
                continue
        
        return all_data_points[:limit]
    
    def _collect_post_comments(self, subreddit: str, post_id: str, limit: int) -> List[DataPoint]:
        """Collect comments from a specific post"""
        
        data_points = []
        
        try:
            url = f"/r/{subreddit}/comments/{post_id}"
            
            params = {
                'limit': limit,
                'raw_json': 1,
                'sort': 'top'
            }
            
            response = self._make_reddit_request(url, params=params)
            
            if not response or response.status_code != 200:
                return []
            
            data = response.json()
            
            if len(data) < 2 or 'data' not in data[1] or 'children' not in data[1]['data']:
                return []
            
            comments = data[1]['data']['children']
            
            # Process comments recursively
            for comment in comments:
                comment_data = comment.get('data', {})
                
                if comment_data.get('kind') == 'more':
                    continue  # Skip "more comments" placeholders
                
                data_point = self._parse_comment(comment_data, subreddit, post_id)
                if data_point:
                    data_points.append(data_point)
                
                # Process replies
                if comment_data.get('replies') and len(data_points) < limit:
                    replies = self._extract_replies(comment_data['replies'], subreddit, post_id)
                    data_points.extend(replies[:limit - len(data_points)])
            
        except Exception as e:
            logger.warning(f"Failed to collect comments for post {post_id}: {e}")
        
        return data_points[:limit]
    
    def _extract_replies(self, replies_data: Any, subreddit: str, post_id: str) -> List[DataPoint]:
        """Extract replies from nested comment structure"""
        
        data_points = []
        
        try:
            if isinstance(replies_data, dict) and 'data' in replies_data:
                children = replies_data['data'].get('children', [])
                
                for child in children:
                    child_data = child.get('data', {})
                    
                    if child_data.get('kind') == 'more':
                        continue
                    
                    data_point = self._parse_comment(child_data, subreddit, post_id)
                    if data_point:
                        data_points.append(data_point)
                    
                    # Recursively process nested replies
                    if child_data.get('replies'):
                        nested_replies = self._extract_replies(child_data['replies'], subreddit, post_id)
                        data_points.extend(nested_replies)
        
        except Exception as e:
            logger.warning(f"Failed to extract replies: {e}")
        
        return data_points
    
    def _parse_post(self, post_data: Dict[str, Any]) -> Optional[DataPoint]:
        """Parse Reddit post into DataPoint"""
        
        try:
            # Check score threshold
            score = post_data.get('score', 0)
            if score < self.config.min_score_threshold:
                return None
            
            # Extract text content
            title = post_data.get('title', '')
            selftext = post_data.get('selftext', '')
            
            # Combine title and text
            text_parts = [title]
            if selftext and selftext != '[removed]' and selftext != '[deleted]':
                text_parts.append(selftext)
            
            text = ' '.join(text_parts).strip()
            
            if not text:
                return None
            
            # Extract metadata
            metadata = {
                'post_id': post_data.get('id'),
                'subreddit': post_data.get('subreddit'),
                'author': post_data.get('author'),
                'title': title,
                'url': post_data.get('url'),
                'permalink': f"https://reddit.com{post_data.get('permalink', '')}",
                'score': score,
                'upvote_ratio': post_data.get('upvote_ratio', 0.5),
                'num_comments': post_data.get('num_comments', 0),
                'created_utc': post_data.get('created_utc'),
                'domain': post_data.get('domain'),
                'is_self': post_data.get('is_self', False),
                'is_video': post_data.get('is_video', False),
                'over_18': post_data.get('over_18', False),
                'spoiler': post_data.get('spoiler', False),
                'stickied': post_data.get('stickied', False),
                'locked': post_data.get('locked', False),
                'archived': post_data.get('archived', False),
                'gilded': post_data.get('gilded', 0),
                'awards': len(post_data.get('all_awardings', [])),
                'flair_text': post_data.get('link_flair_text'),
                'content_type': 'post'
            }
            
            # Parse timestamp
            timestamp = datetime.now()
            if post_data.get('created_utc'):
                timestamp = datetime.fromtimestamp(post_data['created_utc'])
            
            return DataPoint(
                text=text,
                source='reddit',
                timestamp=timestamp,
                metadata=metadata
            )
            
        except Exception as e:
            logger.warning(f"Failed to parse post: {e}")
            return None
    
    def _parse_comment(self, comment_data: Dict[str, Any], subreddit: str, post_id: str) -> Optional[DataPoint]:
        """Parse Reddit comment into DataPoint"""
        
        try:
            # Check score threshold
            score = comment_data.get('score', 0)
            if score < self.config.min_score_threshold:
                return None
            
            # Extract text content
            body = comment_data.get('body', '')
            
            if not body or body in ['[removed]', '[deleted]']:
                return None
            
            # Extract metadata
            metadata = {
                'comment_id': comment_data.get('id'),
                'post_id': post_id,
                'subreddit': subreddit,
                'author': comment_data.get('author'),
                'parent_id': comment_data.get('parent_id'),
                'permalink': f"https://reddit.com{comment_data.get('permalink', '')}",
                'score': score,
                'created_utc': comment_data.get('created_utc'),
                'is_submitter': comment_data.get('is_submitter', False),
                'stickied': comment_data.get('stickied', False),
                'gilded': comment_data.get('gilded', 0),
                'awards': len(comment_data.get('all_awardings', [])),
                'depth': comment_data.get('depth', 0),
                'content_type': 'comment'
            }
            
            # Parse timestamp
            timestamp = datetime.now()
            if comment_data.get('created_utc'):
                timestamp = datetime.fromtimestamp(comment_data['created_utc'])
            
            return DataPoint(
                text=body,
                source='reddit',
                timestamp=timestamp,
                metadata=metadata
            )
            
        except Exception as e:
            logger.warning(f"Failed to parse comment: {e}")
            return None

# Factory function
def create_reddit_connector(client_id: str = None,
                           client_secret: str = None,
                           rate_limit_delay: float = 1.0,
                           include_comments: bool = True,
                           subreddits: List[str] = None) -> RedditConnector:
    """
    Create Reddit connector with configuration
    
    Args:
        client_id: Reddit API client ID
        client_secret: Reddit API client secret
        rate_limit_delay: Delay between requests
        include_comments: Whether to collect comments
        subreddits: List of subreddits to monitor
        
    Returns:
        Configured RedditConnector
    """
    
    config = RedditConfig(
        client_id=client_id,
        client_secret=client_secret,
        rate_limit_delay=rate_limit_delay,
        include_comments=include_comments,
        subreddits=subreddits
    )
    
    return RedditConnector(config)

# CLI interface
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Reddit Data Collector")
    parser.add_argument("--client-id", help="Reddit API client ID")
    parser.add_argument("--client-secret", help="Reddit API client secret")
    parser.add_argument("--method", choices=['subreddit', 'search', 'multireddit'],
                       default='subreddit', help="Collection method")
    parser.add_argument("--subreddit", default="worldnews", help="Subreddit name")
    parser.add_argument("--query", help="Search query")
    parser.add_argument("--sort", choices=['hot', 'new', 'top', 'rising'], 
                       default='hot', help="Sort method")
    parser.add_argument("--time-filter", choices=['hour', 'day', 'week', 'month', 'year', 'all'],
                       default='day', help="Time filter for top posts")
    parser.add_argument("--limit", type=int, default=50, help="Number of posts to collect")
    parser.add_argument("--no-comments", action="store_true", help="Don't collect comments")
    parser.add_argument("--output", help="Output file for collected data")
    parser.add_argument("--test", action="store_true", help="Test connection only")
    
    args = parser.parse_args()
    
    # Create connector
    connector = create_reddit_connector(
        client_id=args.client_id,
        client_secret=args.client_secret,
        include_comments=not args.no_comments
    )
    
    # Test connection
    if args.test:
        if connector.test_connection():
            print("✓ Reddit connection successful")
        else:
            print("✗ Reddit connection failed")
        exit()
    
    # Collect data
    print(f"Collecting data using method: {args.method}")
    
    kwargs = {
        'method': args.method,
        'limit': args.limit,
        'sort': args.sort,
        'time_filter': args.time_filter
    }
    
    if args.subreddit:
        kwargs['subreddit'] = args.subreddit
    
    if args.query:
        kwargs['query'] = args.query
    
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
            print(f"\n--- Item {i+1} ---")
            print(f"Type: {dp.metadata.get('content_type', 'unknown')}")
            print(f"Subreddit: r/{dp.metadata.get('subreddit', 'unknown')}")
            print(f"Author: u/{dp.metadata.get('author', 'unknown')}")
            print(f"Score: {dp.metadata.get('score', 0)}")
            print(f"Text: {dp.text[:200]}{'...' if len(dp.text) > 200 else ''}")
            print(f"Time: {dp.timestamp}")