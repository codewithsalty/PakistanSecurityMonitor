#!/usr/bin/env python3
"""
Dark Watch AI v2.0 - Base Connector
Abstract base class for all API connectors
"""

import abc
import time
import json
import sqlite3
import logging
import requests
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Iterator
from dataclasses import dataclass
import hashlib
import os
import sys

# Add src to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

try:
    from fuse.score import HybridFusionScorer
except ImportError:
    logging.warning("HybridFusionScorer not available")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class ConnectorConfig:
    """Configuration for connectors"""
    name: str
    enabled: bool = True
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    rate_limit: int = 60  # requests per minute
    batch_size: int = 100
    max_results: int = 1000
    keywords: List[str] = None
    languages: List[str] = None
    
    def __post_init__(self):
        if self.keywords is None:
            self.keywords = []
        if self.languages is None:
            self.languages = ['en', 'ur']

@dataclass
class DataPoint:
    """Standardized data point from any connector"""
    id: str
    text: str
    source: str
    platform: str
    timestamp: datetime
    author: Optional[str] = None
    url: Optional[str] = None
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}

class BaseConnector(abc.ABC):
    """
    Abstract base class for all API connectors
    Provides common functionality for data collection and processing
    """
    
    def __init__(self, config: ConnectorConfig, db_path: str = "data/dark_watch.db"):
        """
        Initialize connector
        
        Args:
            config: Connector configuration
            db_path: Path to SQLite database
        """
        self.config = config
        self.db_path = db_path
        self.session = requests.Session()
        self.last_request_time = 0
        self.fusion_scorer = None
        
        # Set up session headers
        self.session.headers.update({
            'User-Agent': 'DarkWatch-AI/2.0 (Threat Intelligence System)',
            'Accept': 'application/json',
            'Content-Type': 'application/json'
        })
        
        # Add API key if provided
        if self.config.api_key:
            self._setup_authentication()
        
        logger.info(f"Initialized {self.config.name} connector")
    
    def _setup_authentication(self):
        """Setup authentication headers - override in subclasses"""
        pass
    
    def _rate_limit(self):
        """Enforce rate limiting"""
        if self.config.rate_limit > 0:
            min_interval = 60.0 / self.config.rate_limit
            elapsed = time.time() - self.last_request_time
            
            if elapsed < min_interval:
                sleep_time = min_interval - elapsed
                time.sleep(sleep_time)
        
        self.last_request_time = time.time()
    
    def _make_request(self, url: str, params: Dict[str, Any] = None, 
                     headers: Dict[str, str] = None) -> Optional[Dict[str, Any]]:
        """
        Make rate-limited HTTP request
        
        Args:
            url: Request URL
            params: Query parameters
            headers: Additional headers
            
        Returns:
            Response JSON or None if failed
        """
        self._rate_limit()
        
        try:
            response = self.session.get(
                url, 
                params=params, 
                headers=headers or {},
                timeout=30
            )
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Request failed for {url}: {e}")
            return None
        except json.JSONDecodeError as e:
            logger.error(f"JSON decode failed for {url}: {e}")
            return None
    
    @abc.abstractmethod
    def collect_data(self, since: Optional[datetime] = None, 
                    limit: Optional[int] = None) -> Iterator[DataPoint]:
        """
        Collect data from the API
        
        Args:
            since: Collect data since this timestamp
            limit: Maximum number of items to collect
            
        Yields:
            DataPoint objects
        """
        pass
    
    @abc.abstractmethod
    def test_connection(self) -> bool:
        """
        Test API connection
        
        Returns:
            True if connection successful, False otherwise
        """
        pass
    
    def get_status(self) -> Dict[str, Any]:
        """
        Get connector status
        
        Returns:
            Status information
        """
        return {
            'name': self.config.name,
            'enabled': self.config.enabled,
            'connected': self.test_connection(),
            'rate_limit': self.config.rate_limit,
            'last_collection': self._get_last_collection_time(),
            'total_collected': self._get_total_collected_count()
        }
    
    def _get_last_collection_time(self) -> Optional[str]:
        """Get timestamp of last data collection"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT MAX(timestamp) FROM threat_data 
                WHERE source LIKE ?
            """, (f"%{self.config.name}%",))
            
            result = cursor.fetchone()
            conn.close()
            
            return result[0] if result and result[0] else None
            
        except Exception as e:
            logger.error(f"Failed to get last collection time: {e}")
            return None
    
    def _get_total_collected_count(self) -> int:
        """Get total number of items collected by this connector"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT COUNT(*) FROM threat_data 
                WHERE source LIKE ?
            """, (f"%{self.config.name}%",))
            
            result = cursor.fetchone()
            conn.close()
            
            return result[0] if result else 0
            
        except Exception as e:
            logger.error(f"Failed to get collection count: {e}")
            return 0
    
    def process_and_store(self, data_points: List[DataPoint], 
                         analyze: bool = True) -> Dict[str, Any]:
        """
        Process data points through AI models and store in database
        
        Args:
            data_points: List of data points to process
            analyze: Whether to run AI analysis
            
        Returns:
            Processing results
        """
        if not data_points:
            return {'processed': 0, 'stored': 0, 'errors': 0}
        
        logger.info(f"Processing {len(data_points)} data points from {self.config.name}")
        
        processed = 0
        stored = 0
        errors = 0
        
        # Initialize fusion scorer if needed
        if analyze and self.fusion_scorer is None:
            try:
                self.fusion_scorer = HybridFusionScorer()
            except Exception as e:
                logger.error(f"Failed to initialize fusion scorer: {e}")
                analyze = False
        
        # Process in batches
        for i in range(0, len(data_points), self.config.batch_size):
            batch = data_points[i:i + self.config.batch_size]
            
            try:
                batch_results = self._process_batch(batch, analyze)
                self._store_batch(batch_results)
                
                processed += len(batch)
                stored += len(batch_results)
                
                logger.info(f"Processed batch {i//self.config.batch_size + 1}: {len(batch)} items")
                
            except Exception as e:
                logger.error(f"Failed to process batch: {e}")
                errors += len(batch)
        
        return {
            'processed': processed,
            'stored': stored,
            'errors': errors,
            'connector': self.config.name
        }
    
    def _process_batch(self, batch: List[DataPoint], analyze: bool) -> List[Dict[str, Any]]:
        """Process a batch of data points"""
        
        results = []
        
        for data_point in batch:
            try:
                result = self._process_single_point(data_point, analyze)
                results.append(result)
                
            except Exception as e:
                logger.error(f"Failed to process data point {data_point.id}: {e}")
                # Add error result
                results.append({
                    'id': data_point.id,
                    'source': f"{self.config.name}:{data_point.source}",
                    'description': data_point.text[:1000],
                    'threat_type': 'D',
                    'risk_score': 0.0,
                    'timestamp': data_point.timestamp.isoformat(),
                    'indicators': json.dumps({}),
                    'metadata': json.dumps({
                        'error': str(e),
                        'platform': data_point.platform,
                        'author': data_point.author,
                        'url': data_point.url,
                        'original_metadata': data_point.metadata
                    }),
                    'risk_label': 'D',
                    'confidence': 0.0,
                    'signals': json.dumps({}),
                    'embed_id': self._generate_embed_id(data_point.text)
                })
        
        return results
    
    def _process_single_point(self, data_point: DataPoint, analyze: bool) -> Dict[str, Any]:
        """Process a single data point"""
        
        # Basic result structure
        result = {
            'id': data_point.id,
            'source': f"{self.config.name}:{data_point.source}",
            'description': data_point.text[:1000],  # Truncate if too long
            'timestamp': data_point.timestamp.isoformat(),
            'metadata': json.dumps({
                'platform': data_point.platform,
                'author': data_point.author,
                'url': data_point.url,
                'original_metadata': data_point.metadata
            }),
            'embed_id': self._generate_embed_id(data_point.text)
        }
        
        if analyze and self.fusion_scorer:
            try:
                # Run AI analysis
                analysis = self.fusion_scorer.predict(data_point.text)
                
                result.update({
                    'threat_type': analysis['risk_label'],
                    'risk_score': analysis['confidence'],
                    'indicators': json.dumps(analysis.get('fusion_scores', {})),
                    'risk_label': analysis['risk_label'],
                    'confidence': analysis['confidence'],
                    'signals': json.dumps(analysis['signals'])
                })
                
            except Exception as e:
                logger.error(f"AI analysis failed for {data_point.id}: {e}")
                # Use default values
                result.update({
                    'threat_type': 'D',
                    'risk_score': 0.0,
                    'indicators': json.dumps({}),
                    'risk_label': 'D',
                    'confidence': 0.0,
                    'signals': json.dumps({})
                })
        else:
            # No analysis - use default values
            result.update({
                'threat_type': 'D',
                'risk_score': 0.0,
                'indicators': json.dumps({}),
                'risk_label': 'D',
                'confidence': 0.0,
                'signals': json.dumps({})
            })
        
        return result
    
    def _generate_embed_id(self, text: str) -> str:
        """Generate unique embedding ID for text"""
        return hashlib.md5(text.encode('utf-8')).hexdigest()[:16]
    
    def _store_batch(self, results: List[Dict[str, Any]]):
        """Store batch results in database"""
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            for result in results:
                # Check if already exists
                cursor.execute("""
                    SELECT id FROM threat_data WHERE embed_id = ?
                """, (result['embed_id'],))
                
                if cursor.fetchone():
                    # Update existing
                    cursor.execute("""
                        UPDATE threat_data SET
                            source = ?, description = ?, threat_type = ?, 
                            risk_score = ?, timestamp = ?, indicators = ?,
                            metadata = ?, risk_label = ?, confidence = ?, signals = ?
                        WHERE embed_id = ?
                    """, (
                        result['source'], result['description'], result['threat_type'],
                        result['risk_score'], result['timestamp'], result['indicators'],
                        result['metadata'], result['risk_label'], result['confidence'],
                        result['signals'], result['embed_id']
                    ))
                else:
                    # Insert new
                    cursor.execute("""
                        INSERT INTO threat_data 
                        (source, description, threat_type, risk_score, timestamp,
                         indicators, metadata, risk_label, confidence, signals, embed_id)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        result['source'], result['description'], result['threat_type'],
                        result['risk_score'], result['timestamp'], result['indicators'],
                        result['metadata'], result['risk_label'], result['confidence'],
                        result['signals'], result['embed_id']
                    ))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            logger.error(f"Failed to store batch: {e}")
            raise
    
    def run_collection(self, since: Optional[datetime] = None, 
                      limit: Optional[int] = None, 
                      analyze: bool = True) -> Dict[str, Any]:
        """
        Run data collection process
        
        Args:
            since: Collect data since this timestamp
            limit: Maximum number of items to collect
            analyze: Whether to run AI analysis
            
        Returns:
            Collection results
        """
        if not self.config.enabled:
            logger.info(f"Connector {self.config.name} is disabled")
            return {'status': 'disabled'}
        
        if not self.test_connection():
            logger.error(f"Connection test failed for {self.config.name}")
            return {'status': 'connection_failed'}
        
        logger.info(f"Starting data collection for {self.config.name}")
        start_time = time.time()
        
        try:
            # Collect data
            data_points = list(self.collect_data(since, limit))
            
            if not data_points:
                logger.info(f"No new data found for {self.config.name}")
                return {'status': 'no_data', 'collected': 0}
            
            # Process and store
            results = self.process_and_store(data_points, analyze)
            
            elapsed_time = time.time() - start_time
            
            logger.info(f"Collection completed for {self.config.name}: "
                       f"{results['processed']} processed in {elapsed_time:.1f}s")
            
            return {
                'status': 'success',
                'collected': len(data_points),
                'processed': results['processed'],
                'stored': results['stored'],
                'errors': results['errors'],
                'elapsed_time': elapsed_time
            }
            
        except Exception as e:
            logger.error(f"Collection failed for {self.config.name}: {e}")
            return {'status': 'error', 'error': str(e)}

class ConnectorManager:
    """Manages multiple connectors"""
    
    def __init__(self, db_path: str = "data/dark_watch.db"):
        self.db_path = db_path
        self.connectors: Dict[str, BaseConnector] = {}
        
    def register_connector(self, connector: BaseConnector):
        """Register a connector"""
        self.connectors[connector.config.name] = connector
        logger.info(f"Registered connector: {connector.config.name}")
    
    def get_connector(self, name: str) -> Optional[BaseConnector]:
        """Get connector by name"""
        return self.connectors.get(name)
    
    def list_connectors(self) -> List[str]:
        """List all registered connector names"""
        return list(self.connectors.keys())
    
    def get_all_status(self) -> Dict[str, Dict[str, Any]]:
        """Get status of all connectors"""
        return {name: connector.get_status() 
                for name, connector in self.connectors.items()}
    
    def run_all_collections(self, since: Optional[datetime] = None,
                           analyze: bool = True) -> Dict[str, Dict[str, Any]]:
        """Run data collection for all enabled connectors"""
        
        results = {}
        
        for name, connector in self.connectors.items():
            if connector.config.enabled:
                logger.info(f"Running collection for {name}")
                results[name] = connector.run_collection(since=since, analyze=analyze)
            else:
                results[name] = {'status': 'disabled'}
        
        return results
    
    def run_collection(self, connector_name: str, 
                      since: Optional[datetime] = None,
                      analyze: bool = True) -> Dict[str, Any]:
        """Run collection for specific connector"""
        
        connector = self.get_connector(connector_name)
        if not connector:
            return {'status': 'not_found'}
        
        return connector.run_collection(since=since, analyze=analyze)