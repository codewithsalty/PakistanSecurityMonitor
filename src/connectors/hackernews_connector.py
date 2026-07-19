"""
Hacker News Connector for Dark Watch AI v2.0

This module provides functionality to collect posts and comments from Hacker News
for cybersecurity threat analysis and technology monitoring.

Features:
- Collect top stories, new stories, and best stories
- Search for security-related content
- Collect comments from posts
- Filter by keywords and relevance
- Rate limiting and error handling
- CLI interface for testing and data collection
"""

import asyncio
import aiohttp
import json
import time
import logging
from typing import List, Dict, Any, Optional, Set, AsyncGenerator
from dataclasses import dataclass, field
from datetime import datetime, timezone
import argparse
import sys
import os
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from src.data_models import DataPoint
from connectors.base_connector import BaseConnector, ConnectorConfig

logger = logging.getLogger(__name__)

@dataclass
class HackerNewsConfig(ConnectorConfig):
    """Configuration for Hacker News connector"""
    base_url: str = "https://hacker-news.firebaseio.com/v0"
    max_items: int = 500
    include_comments: bool = True
    max_comments_per_story: int = 100
    security_keywords: List[str] = field(default_factory=lambda: [
        "security", "hack", "breach", "vulnerability", "exploit", "malware",
        "ransomware", "phishing", "cybersecurity", "infosec", "privacy",
        "encryption", "authentication", "authorization", "firewall",
        "intrusion", "attack", "threat", "risk", "compliance", "audit"
    ])
    min_score: int = 10
    max_age_hours: int = 168  # 1 week
    story_types: List[str] = field(default_factory=lambda: ["top", "new", "best"])
    
    def __post_init__(self):
        super().__post_init__()
        if not self.base_url.endswith('/v0'):
            self.base_url = self.base_url.rstrip('/') + '/v0'

class HackerNewsConnector(BaseConnector):
    """
    Hacker News connector for collecting cybersecurity and technology content
    
    Provides methods to:
    - Collect top, new, and best stories
    - Search for security-related content
    - Collect comments from posts
    - Filter content by keywords and relevance
    """
    
    def __init__(self, config: HackerNewsConfig):
        """
        Initialize Hacker News connector
        
        Args:
            config: HackerNewsConfig instance with connection settings
        """
        super().__init__(config)
        self.config = config
        self.session: Optional[aiohttp.ClientSession] = None
        self._item_cache: Dict[int, Dict[str, Any]] = {}
        self._processed_items: Set[int] = set()
        
    async def __aenter__(self):
        """Async context manager entry"""
        await self.connect()
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        await self.disconnect()
        
    async def connect(self) -> bool:
        """
        Establish connection to Hacker News API
        
        Returns:
            bool: True if connection successful
        """
        try:
            timeout = aiohttp.ClientTimeout(total=30)
            self.session = aiohttp.ClientSession(
                timeout=timeout,
                headers={'User-Agent': 'DarkWatch-AI/2.0'}
            )
            
            # Test connection
            async with self.session.get(f"{self.config.base_url}/maxitem.json") as response:
                if response.status == 200:
                    logger.info("Successfully connected to Hacker News API")
                    return True
                else:
                    logger.error(f"Failed to connect to Hacker News API: {response.status}")
                    return False
                    
        except Exception as e:
            logger.error(f"Error connecting to Hacker News API: {e}")
            return False
            
    async def disconnect(self):
        """Close connection to Hacker News API"""
        if self.session:
            await self.session.close()
            self.session = None
            logger.info("Disconnected from Hacker News API")
            
    async def test_connection(self) -> Dict[str, Any]:
        """
        Test connection to Hacker News API
        
        Returns:
            dict: Connection test results
        """
        result = {
            'status': 'unknown',
            'response_time': None,
            'max_item_id': None,
            'error': None
        }
        
        try:
            start_time = time.time()
            
            if not self.session:
                await self.connect()
                
            async with self.session.get(f"{self.config.base_url}/maxitem.json") as response:
                result['response_time'] = time.time() - start_time
                
                if response.status == 200:
                    max_item = await response.json()
                    result['status'] = 'success'
                    result['max_item_id'] = max_item
                    logger.info(f"Hacker News API test successful. Max item ID: {max_item}")
                else:
                    result['status'] = 'error'
                    result['error'] = f"HTTP {response.status}"
                    
        except Exception as e:
            result['status'] = 'error'
            result['error'] = str(e)
            logger.error(f"Hacker News API test failed: {e}")
            
        return result
        
    async def _get_item(self, item_id: int) -> Optional[Dict[str, Any]]:
        """
        Get item by ID from Hacker News API
        
        Args:
            item_id: Item ID to fetch
            
        Returns:
            dict: Item data or None if not found
        """
        if item_id in self._item_cache:
            return self._item_cache[item_id]
            
        try:
            async with self.session.get(f"{self.config.base_url}/item/{item_id}.json") as response:
                if response.status == 200:
                    item = await response.json()
                    if item:
                        self._item_cache[item_id] = item
                        return item
                        
        except Exception as e:
            logger.error(f"Error fetching item {item_id}: {e}")
            
        return None
        
    async def _get_story_ids(self, story_type: str = "top") -> List[int]:
        """
        Get story IDs from Hacker News API
        
        Args:
            story_type: Type of stories ("top", "new", "best")
            
        Returns:
            list: List of story IDs
        """
        try:
            url = f"{self.config.base_url}/{story_type}stories.json"
            async with self.session.get(url) as response:
                if response.status == 200:
                    story_ids = await response.json()
                    return story_ids[:self.config.max_items]
                    
        except Exception as e:
            logger.error(f"Error fetching {story_type} stories: {e}")
            
        return []
        
    def _is_relevant_content(self, text: str) -> bool:
        """
        Check if content is relevant based on security keywords
        
        Args:
            text: Text content to check
            
        Returns:
            bool: True if content is relevant
        """
        if not text:
            return False
            
        text_lower = text.lower()
        return any(keyword.lower() in text_lower for keyword in self.config.security_keywords)
        
    def _parse_item_to_datapoint(self, item: Dict[str, Any], item_type: str = "story") -> Optional[DataPoint]:
        """
        Parse Hacker News item to DataPoint
        
        Args:
            item: Raw item data from API
            item_type: Type of item ("story" or "comment")
            
        Returns:
            DataPoint: Parsed data point or None
        """
        try:
            # Extract basic information
            item_id = item.get('id')
            author = item.get('by', 'unknown')
            timestamp = item.get('time', 0)
            
            # Convert timestamp
            created_at = datetime.fromtimestamp(timestamp, tz=timezone.utc) if timestamp else datetime.now(timezone.utc)
            
            # Extract content
            title = item.get('title', '')
            text = item.get('text', '')
            url = item.get('url', '')
            
            # Combine content for analysis
            content_parts = []
            if title:
                content_parts.append(title)
            if text:
                content_parts.append(text)
            if url:
                content_parts.append(f"URL: {url}")
                
            content = ' '.join(content_parts)
            
            if not content.strip():
                return None
                
            # Check relevance
            if not self._is_relevant_content(content):
                return None
                
            # Create metadata
            metadata = {
                'item_id': item_id,
                'item_type': item_type,
                'score': item.get('score', 0),
                'descendants': item.get('descendants', 0),
                'url': url,
                'title': title,
                'parent': item.get('parent'),
                'kids': item.get('kids', []),
                'source': 'hackernews'
            }
            
            return DataPoint(
                id=f"hn_{item_id}",
                content=content,
                author=author,
                created_at=created_at,
                platform="hackernews",
                url=f"https://news.ycombinator.com/item?id={item_id}",
                metadata=metadata
            )
            
        except Exception as e:
            logger.error(f"Error parsing item {item.get('id', 'unknown')}: {e}")
            return None
            
    async def collect_stories(self, story_types: Optional[List[str]] = None) -> AsyncGenerator[DataPoint, None]:
        """
        Collect stories from Hacker News
        
        Args:
            story_types: Types of stories to collect ("top", "new", "best")
            
        Yields:
            DataPoint: Parsed story data points
        """
        if not self.session:
            await self.connect()
            
        if story_types is None:
            story_types = self.config.story_types
            
        for story_type in story_types:
            logger.info(f"Collecting {story_type} stories from Hacker News")
            
            story_ids = await self._get_story_ids(story_type)
            
            for story_id in story_ids:
                if story_id in self._processed_items:
                    continue
                    
                item = await self._get_item(story_id)
                if not item:
                    continue
                    
                # Check if story meets criteria
                score = item.get('score', 0)
                if score < self.config.min_score:
                    continue
                    
                # Check age
                timestamp = item.get('time', 0)
                if timestamp:
                    age_hours = (time.time() - timestamp) / 3600
                    if age_hours > self.config.max_age_hours:
                        continue
                        
                datapoint = self._parse_item_to_datapoint(item, "story")
                if datapoint:
                    self._processed_items.add(story_id)
                    yield datapoint
                    
                    # Collect comments if enabled
                    if self.config.include_comments and item.get('kids'):
                        async for comment in self._collect_comments(item.get('kids', [])):
                            yield comment
                            
                # Rate limiting
                await asyncio.sleep(0.1)
                
    async def _collect_comments(self, comment_ids: List[int], max_comments: Optional[int] = None) -> AsyncGenerator[DataPoint, None]:
        """
        Collect comments from story
        
        Args:
            comment_ids: List of comment IDs
            max_comments: Maximum number of comments to collect
            
        Yields:
            DataPoint: Parsed comment data points
        """
        if max_comments is None:
            max_comments = self.config.max_comments_per_story
            
        collected = 0
        
        for comment_id in comment_ids:
            if collected >= max_comments:
                break
                
            if comment_id in self._processed_items:
                continue
                
            comment = await self._get_item(comment_id)
            if not comment:
                continue
                
            datapoint = self._parse_item_to_datapoint(comment, "comment")
            if datapoint:
                self._processed_items.add(comment_id)
                yield datapoint
                collected += 1
                
                # Recursively collect replies
                if comment.get('kids') and collected < max_comments:
                    remaining = max_comments - collected
                    async for reply in self._collect_comments(comment.get('kids', []), remaining):
                        yield reply
                        collected += 1
                        if collected >= max_comments:
                            break
                            
            await asyncio.sleep(0.05)  # Rate limiting for comments
            
    async def collect_data(self, **kwargs) -> AsyncGenerator[DataPoint, None]:
        """
        Main data collection method
        
        Args:
            **kwargs: Additional collection parameters
            
        Yields:
            DataPoint: Collected data points
        """
        story_types = kwargs.get('story_types', self.config.story_types)
        
        async for datapoint in self.collect_stories(story_types):
            yield datapoint

# CLI Interface
async def main():
    """CLI interface for Hacker News connector"""
    parser = argparse.ArgumentParser(description="Hacker News Connector for Dark Watch AI")
    parser.add_argument('--action', choices=['test', 'collect'], default='test',
                       help='Action to perform')
    parser.add_argument('--story-types', nargs='+', choices=['top', 'new', 'best'],
                       default=['top'], help='Types of stories to collect')
    parser.add_argument('--max-items', type=int, default=100,
                       help='Maximum number of items to collect')
    parser.add_argument('--include-comments', action='store_true',
                       help='Include comments in collection')
    parser.add_argument('--output', help='Output file for collected data')
    parser.add_argument('--verbose', action='store_true',
                       help='Enable verbose logging')
    
    args = parser.parse_args()
    
    # Setup logging
    level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(level=level, format='%(asctime)s - %(levelname)s - %(message)s')
    
    # Create configuration
    config = HackerNewsConfig(
        max_items=args.max_items,
        include_comments=args.include_comments,
        story_types=args.story_types
    )
    
    # Initialize connector
    connector = HackerNewsConnector(config)
    
    try:
        if args.action == 'test':
            print("Testing Hacker News API connection...")
            result = await connector.test_connection()
            print(f"Status: {result['status']}")
            if result['response_time']:
                print(f"Response time: {result['response_time']:.2f}s")
            if result['max_item_id']:
                print(f"Max item ID: {result['max_item_id']}")
            if result['error']:
                print(f"Error: {result['error']}")
                
        elif args.action == 'collect':
            print(f"Collecting {args.story_types} stories from Hacker News...")
            
            collected_data = []
            async for datapoint in connector.collect_data(story_types=args.story_types):
                collected_data.append({
                    'id': datapoint.id,
                    'content': datapoint.content[:200] + '...' if len(datapoint.content) > 200 else datapoint.content,
                    'author': datapoint.author,
                    'created_at': datapoint.created_at.isoformat(),
                    'platform': datapoint.platform,
                    'url': datapoint.url,
                    'metadata': datapoint.metadata
                })
                
                print(f"Collected: {datapoint.id} by {datapoint.author}")
                
                if len(collected_data) >= args.max_items:
                    break
                    
            print(f"\nCollected {len(collected_data)} items")
            
            if args.output:
                with open(args.output, 'w', encoding='utf-8') as f:
                    json.dump(collected_data, f, indent=2, ensure_ascii=False)
                print(f"Data saved to {args.output}")
                
    except KeyboardInterrupt:
        print("\nCollection interrupted by user")
    except Exception as e:
        print(f"Error: {e}")
        logger.exception("Unexpected error in main")
    finally:
        await connector.disconnect()

if __name__ == "__main__":
    asyncio.run(main())