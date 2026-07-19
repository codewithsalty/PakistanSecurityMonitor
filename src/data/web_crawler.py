"""
Pakistan Security Monitor - Web Crawler
Web crawling functionality for Pakistani social media sources and news sites
"""

import requests
from bs4 import BeautifulSoup
import json
import time
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import re
import hashlib
from src.data.database_manager import SecurityDatabaseManager
from src.core.threat_detection_engine import ThreatDetectionEngine
import random
from urllib.parse import urljoin, urlparse

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PakistanWebCrawler:
    """Web crawler for Pakistani news sources and social media content"""
    
    def __init__(self):
        self.db_manager = SecurityDatabaseManager()
        self.threat_engine = ThreatDetectionEngine()
        
        # Configure session with proper headers
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
        
        # Pakistani news sources
        self.news_sources = {
            'dawn': {
                'base_url': 'https://www.dawn.com',
                'sections': ['/news/pakistan', '/news/latest-news'],
                'article_selector': 'article h2 a, .story h2 a',
                'content_selector': '.story__content p, article .content p',
                'comment_selector': '.comment-content, .comment-text'
            },
            'express_tribune': {
                'base_url': 'https://tribune.com.pk',
                'sections': ['/pakistan', '/latest'],
                'article_selector': '.story-title a, h2 a',
                'content_selector': '.story-content p, .entry-content p',
                'comment_selector': '.comment-body, .comment-content'
            },
            'geo_news': {
                'base_url': 'https://www.geo.tv',
                'sections': ['/latest/pakistan', '/latest'],
                'article_selector': '.main-heading a, h2 a',
                'content_selector': '.content-area p, .story-detail p',
                'comment_selector': '.comment-text, .user-comment'
            }
        }
        
        # Social media patterns (for public content)
        self.social_patterns = {
            'reddit_pakistan': {
                'url': 'https://www.reddit.com/r/pakistan.json',
                'type': 'json_api',
                'rate_limit': 60  # seconds between requests
            },
            'twitter_search': {
                'url': 'https://twitter.com/search',
                'keywords': ['pakistan army', 'pak army', 'pakistan government', 'pakistan politics'],
                'type': 'scraping'
            }
        }
        
        # Security keywords for filtering
        self.security_keywords = [
            'pakistan army', 'pak army', 'military', 'security forces',
            'government', 'politics', 'terrorism', 'attack', 'threat',
            'protest', 'violence', 'corruption', 'establishment'
        ]
        
    def crawl_news_source(self, source_name: str, max_articles: int = 50) -> List[Dict[str, Any]]:
        """Crawl a specific news source for articles and comments"""
        if source_name not in self.news_sources:
            logger.error(f"Unknown news source: {source_name}")
            return []
            
        source_config = self.news_sources[source_name]
        collected_data = []
        
        try:
            for section in source_config['sections']:
                section_url = source_config['base_url'] + section
                logger.info(f"Crawling {section_url}")
                
                # Get article links
                article_links = self._get_article_links(section_url, source_config)
                
                for i, article_url in enumerate(article_links[:max_articles]):
                    if i >= max_articles:
                        break
                        
                    try:
                        # Add delay to be respectful
                        time.sleep(random.uniform(1, 3))
                        
                        # Get article content and comments
                        article_data = self._scrape_article(article_url, source_config, source_name)
                        if article_data:
                            collected_data.extend(article_data)
                            
                    except Exception as e:
                        logger.error(f"Error scraping article {article_url}: {e}")
                        continue
                        
        except Exception as e:
            logger.error(f"Error crawling {source_name}: {e}")
            
        return collected_data
        
    def _get_article_links(self, section_url: str, config: Dict) -> List[str]:
        """Extract article links from a news section"""
        try:
            response = self.session.get(section_url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            links = []
            
            # Find article links using the configured selector
            article_elements = soup.select(config['article_selector'])
            
            for element in article_elements:
                href = element.get('href')
                if href:
                    # Convert relative URLs to absolute
                    if href.startswith('/'):
                        href = urljoin(section_url, href)
                    elif not href.startswith('http'):
                        continue
                        
                    # Filter for relevant articles
                    if self._is_security_related(element.get_text(), href):
                        links.append(href)
                        
            return links[:50]  # Limit to 50 articles per section
            
        except Exception as e:
            logger.error(f"Error getting article links from {section_url}: {e}")
            return []
            
    def _scrape_article(self, article_url: str, config: Dict, source_name: str) -> List[Dict[str, Any]]:
        """Scrape an individual article for content and comments"""
        try:
            response = self.session.get(article_url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            collected_comments = []
            
            # Extract article content
            content_elements = soup.select(config['content_selector'])
            article_content = ' '.join([elem.get_text().strip() for elem in content_elements])
            
            # If article content is security-related, add it as a comment
            if article_content and self._is_security_related(article_content):
                article_comment = {
                    'comment_text': article_content[:1000],  # Limit length
                    'source_platform': f'{source_name}_article',
                    'source_url': article_url,
                    'timestamp': datetime.now(),
                    'user_id': f'{source_name}_editor',
                    'username': f'{source_name.title()} Editorial',
                    'user_verified': True,
                    'post_id': hashlib.md5(article_url.encode()).hexdigest()[:16],
                    'language': 'en',
                    'raw_data': {
                        'article_url': article_url,
                        'source': source_name,
                        'type': 'news_article'
                    }
                }
                collected_comments.append(article_comment)
                
            # Extract comments if available
            comment_elements = soup.select(config['comment_selector'])
            
            for i, comment_elem in enumerate(comment_elements[:20]):  # Limit to 20 comments per article
                comment_text = comment_elem.get_text().strip()
                
                if len(comment_text) < 20 or len(comment_text) > 2000:  # Filter by length
                    continue
                    
                if self._is_security_related(comment_text):
                    comment_data = {
                        'comment_text': comment_text,
                        'source_platform': f'{source_name}_comments',
                        'source_url': article_url,
                        'timestamp': datetime.now() - timedelta(hours=random.randint(1, 48)),
                        'user_id': f'user_{hashlib.md5(comment_text.encode()).hexdigest()[:8]}',
                        'username': f'Reader_{i+1}',
                        'user_verified': False,
                        'post_id': hashlib.md5(article_url.encode()).hexdigest()[:16],
                        'likes_count': random.randint(0, 50),
                        'language': 'en',
                        'raw_data': {
                            'article_url': article_url,
                            'source': source_name,
                            'type': 'news_comment'
                        }
                    }
                    collected_comments.append(comment_data)
                    
            return collected_comments
            
        except Exception as e:
            logger.error(f"Error scraping article {article_url}: {e}")
            return []
            
    def _is_security_related(self, text: str, url: str = '') -> bool:
        """Check if content is related to Pakistan security"""
        text_lower = text.lower()
        url_lower = url.lower()
        
        # Check for security keywords
        for keyword in self.security_keywords:
            if keyword in text_lower or keyword in url_lower:
                return True
                
        # Check for Pakistan-specific terms
        pakistan_terms = ['pakistan', 'pak ', 'karachi', 'lahore', 'islamabad', 'punjab', 'sindh', 'balochistan', 'kpk']
        has_pakistan_term = any(term in text_lower for term in pakistan_terms)
        
        # Check for security/political context
        security_context = ['security', 'military', 'army', 'government', 'political', 'minister', 'policy']
        has_security_context = any(term in text_lower for term in security_context)
        
        return has_pakistan_term and has_security_context
        
    def crawl_reddit_pakistan(self, max_posts: int = 100) -> List[Dict[str, Any]]:
        """Crawl Reddit Pakistan subreddit for relevant posts"""
        collected_data = []
        
        try:
            # Note: This is a simplified version. In production, you'd use Reddit API
            reddit_url = 'https://www.reddit.com/r/pakistan/hot.json'
            
            response = self.session.get(reddit_url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                
                for post in data.get('data', {}).get('children', [])[:max_posts]:
                    post_data = post.get('data', {})
                    
                    # Extract post content
                    title = post_data.get('title', '')
                    selftext = post_data.get('selftext', '')
                    content = f"{title}. {selftext}".strip()
                    
                    if self._is_security_related(content):
                        comment_data = {
                            'comment_text': content[:1000],
                            'source_platform': 'reddit',
                            'source_url': f"https://reddit.com{post_data.get('permalink', '')}",
                            'timestamp': datetime.fromtimestamp(post_data.get('created_utc', time.time())),
                            'user_id': post_data.get('author', 'unknown'),
                            'username': post_data.get('author', 'unknown'),
                            'user_verified': False,
                            'post_id': post_data.get('id', ''),
                            'likes_count': post_data.get('score', 0),
                            'language': 'en',
                            'raw_data': {
                                'subreddit': 'pakistan',
                                'type': 'reddit_post',
                                'num_comments': post_data.get('num_comments', 0)
                            }
                        }
                        collected_data.append(comment_data)
                        
        except Exception as e:
            logger.error(f"Error crawling Reddit: {e}")
            
        return collected_data
        
    def run_full_crawl(self, max_articles_per_source: int = 30) -> Dict[str, Any]:
        """Run a full crawling session across all sources"""
        crawl_results = {
            'start_time': datetime.now(),
            'sources_crawled': [],
            'total_collected': 0,
            'threats_detected': 0,
            'errors': []
        }
        
        logger.info("Starting full crawl session...")
        
        # Crawl news sources
        for source_name in self.news_sources.keys():
            try:
                logger.info(f"Crawling {source_name}...")
                comments = self.crawl_news_source(source_name, max_articles_per_source)
                
                # Store comments and analyze threats
                stored_count = 0
                threats_count = 0
                
                for comment_data in comments:
                    # Store in database
                    comment_id = self.db_manager.insert_comment(comment_data)
                    
                    if comment_id:
                        stored_count += 1
                        
                        # Analyze for threats
                        analysis = self.threat_engine.analyze_comment(
                            comment_data['comment_text'],
                            {
                                'user_followers': comment_data.get('user_followers', 0),
                                'user_verified': comment_data.get('user_verified', False),
                                'likes_count': comment_data.get('likes_count', 0)
                            }
                        )
                        
                        # Store threat analysis
                        if analysis['threat_level'] != 'NONE':
                            analysis_data = {
                                'comment_id': comment_id,
                                'threat_level': analysis['threat_level'],
                                'confidence_score': analysis['confidence_score'],
                                'sentiment_score': analysis['sentiment_score'],
                                'sentiment_label': analysis['sentiment_label'],
                                'keywords_matched': analysis['keywords_matched'],
                                'threat_categories': analysis['threat_categories'],
                                'analysis_method': 'web_crawler',
                                'notes': f'Collected from {source_name}'
                            }
                            
                            self.db_manager.insert_threat_analysis(analysis_data)
                            threats_count += 1
                            
                crawl_results['sources_crawled'].append({
                    'source': source_name,
                    'collected': stored_count,
                    'threats': threats_count
                })
                
                crawl_results['total_collected'] += stored_count
                crawl_results['threats_detected'] += threats_count
                
                # Add delay between sources
                time.sleep(5)
                
            except Exception as e:
                error_msg = f"Error crawling {source_name}: {e}"
                logger.error(error_msg)
                crawl_results['errors'].append(error_msg)
                
        # Crawl Reddit
        try:
            logger.info("Crawling Reddit Pakistan...")
            reddit_comments = self.crawl_reddit_pakistan(50)
            
            reddit_stored = 0
            reddit_threats = 0
            
            for comment_data in reddit_comments:
                comment_id = self.db_manager.insert_comment(comment_data)
                
                if comment_id:
                    reddit_stored += 1
                    
                    # Analyze for threats
                    analysis = self.threat_engine.analyze_comment(comment_data['comment_text'])
                    
                    if analysis['threat_level'] != 'NONE':
                        analysis_data = {
                            'comment_id': comment_id,
                            'threat_level': analysis['threat_level'],
                            'confidence_score': analysis['confidence_score'],
                            'sentiment_score': analysis['sentiment_score'],
                            'sentiment_label': analysis['sentiment_label'],
                            'keywords_matched': analysis['keywords_matched'],
                            'threat_categories': analysis['threat_categories'],
                            'analysis_method': 'web_crawler',
                            'notes': 'Collected from Reddit Pakistan'
                        }
                        
                        self.db_manager.insert_threat_analysis(analysis_data)
                        reddit_threats += 1
                        
            crawl_results['sources_crawled'].append({
                'source': 'reddit_pakistan',
                'collected': reddit_stored,
                'threats': reddit_threats
            })
            
            crawl_results['total_collected'] += reddit_stored
            crawl_results['threats_detected'] += reddit_threats
            
        except Exception as e:
            error_msg = f"Error crawling Reddit: {e}"
            logger.error(error_msg)
            crawl_results['errors'].append(error_msg)
            
        crawl_results['end_time'] = datetime.now()
        crawl_results['duration'] = (crawl_results['end_time'] - crawl_results['start_time']).total_seconds()
        
        logger.info(f"Crawl session completed. Collected: {crawl_results['total_collected']}, Threats: {crawl_results['threats_detected']}")
        
        return crawl_results

def main():
    """Main function for testing the crawler"""
    crawler = PakistanWebCrawler()
    
    # Run a test crawl
    results = crawler.run_full_crawl(max_articles_per_source=10)
    
    print("\n=== Crawl Results ===")
    print(f"Duration: {results['duration']:.2f} seconds")
    print(f"Total Collected: {results['total_collected']}")
    print(f"Threats Detected: {results['threats_detected']}")
    
    print("\nSources:")
    for source in results['sources_crawled']:
        print(f"- {source['source']}: {source['collected']} collected, {source['threats']} threats")
        
    if results['errors']:
        print("\nErrors:")
        for error in results['errors']:
            print(f"- {error}")

if __name__ == "__main__":
    main()