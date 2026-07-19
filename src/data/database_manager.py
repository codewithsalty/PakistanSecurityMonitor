"""
Pakistan Security Monitor - Database Management System
Comprehensive database schema and operations for threat intelligence
"""

import sqlite3
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
import hashlib
import os

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SecurityDatabaseManager:
    """Comprehensive database manager for Pakistan Security Monitor"""
    
    def __init__(self, db_path: str = "data/pakistan_security.db"):
        self.db_path = db_path
        self.ensure_data_directory()
        self.init_database()
        
    def ensure_data_directory(self):
        """Ensure data directory exists"""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        
    def get_connection(self) -> sqlite3.Connection:
        """Get database connection with proper configuration"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Enable dict-like access
        conn.execute("PRAGMA foreign_keys = ON")  # Enable foreign key constraints
        return conn
        
    def init_database(self):
        """Initialize database with comprehensive schema"""
        conn = self.get_connection()
        try:
            # Social Media Comments Table
            conn.execute("""
                CREATE TABLE IF NOT EXISTS social_media_comments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    comment_text TEXT NOT NULL,
                    source_platform TEXT NOT NULL,
                    source_url TEXT,
                    timestamp DATETIME NOT NULL,
                    collected_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    user_id TEXT,
                    username TEXT,
                    user_followers INTEGER,
                    user_verified BOOLEAN DEFAULT FALSE,
                    post_id TEXT,
                    parent_comment_id TEXT,
                    likes_count INTEGER DEFAULT 0,
                    shares_count INTEGER DEFAULT 0,
                    language TEXT DEFAULT 'en',
                    location TEXT,
                    content_hash TEXT UNIQUE,
                    raw_data TEXT  -- JSON string of original data
                )
            """)
            
            # Threat Analysis Table
            conn.execute("""
                CREATE TABLE IF NOT EXISTS threat_analysis (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    comment_id INTEGER NOT NULL,
                    threat_level TEXT NOT NULL CHECK (threat_level IN ('CRITICAL', 'HIGH', 'MEDIUM', 'LOW', 'NONE')),
                    confidence_score REAL NOT NULL CHECK (confidence_score >= 0 AND confidence_score <= 1),
                    sentiment_score REAL CHECK (sentiment_score >= -1 AND sentiment_score <= 1),
                    sentiment_label TEXT CHECK (sentiment_label IN ('POSITIVE', 'NEGATIVE', 'NEUTRAL')),
                    keywords_matched TEXT,  -- JSON array of matched keywords
                    threat_categories TEXT,  -- JSON array of threat categories
                    analysis_timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    analysis_method TEXT,  -- 'keyword', 'ml', 'manual', 'hybrid'
                    reviewed_by TEXT,
                    review_status TEXT DEFAULT 'PENDING' CHECK (review_status IN ('PENDING', 'CONFIRMED', 'FALSE_POSITIVE', 'ESCALATED')),
                    notes TEXT,
                    FOREIGN KEY (comment_id) REFERENCES social_media_comments (id) ON DELETE CASCADE
                )
            """)
            
            # Keywords and Patterns Table
            conn.execute("""
                CREATE TABLE IF NOT EXISTS security_keywords (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    keyword TEXT NOT NULL UNIQUE,
                    category TEXT NOT NULL,
                    threat_weight REAL DEFAULT 1.0,
                    language TEXT DEFAULT 'en',
                    is_active BOOLEAN DEFAULT TRUE,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Threat Patterns Table
            conn.execute("""
                CREATE TABLE IF NOT EXISTS threat_patterns (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    pattern_name TEXT NOT NULL,
                    pattern_regex TEXT,
                    keywords_combination TEXT,  -- JSON array
                    threat_level TEXT NOT NULL,
                    confidence_threshold REAL DEFAULT 0.7,
                    description TEXT,
                    is_active BOOLEAN DEFAULT TRUE,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Data Sources Table
            conn.execute("""
                CREATE TABLE IF NOT EXISTS data_sources (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source_name TEXT NOT NULL UNIQUE,
                    source_type TEXT NOT NULL,  -- 'social_media', 'news', 'forum', 'blog'
                    base_url TEXT,
                    api_endpoint TEXT,
                    collection_method TEXT,  -- 'api', 'scraping', 'rss'
                    is_active BOOLEAN DEFAULT TRUE,
                    last_collected DATETIME,
                    collection_frequency INTEGER DEFAULT 3600,  -- seconds
                    rate_limit INTEGER DEFAULT 100,  -- requests per hour
                    credentials_required BOOLEAN DEFAULT FALSE,
                    config_json TEXT,  -- JSON configuration
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Collection Statistics Table
            conn.execute("""
                CREATE TABLE IF NOT EXISTS collection_stats (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source_id INTEGER NOT NULL,
                    collection_date DATE NOT NULL,
                    comments_collected INTEGER DEFAULT 0,
                    threats_detected INTEGER DEFAULT 0,
                    errors_count INTEGER DEFAULT 0,
                    processing_time REAL,  -- seconds
                    FOREIGN KEY (source_id) REFERENCES data_sources (id),
                    UNIQUE(source_id, collection_date)
                )
            """)
            
            # User Sessions Table (for manual review)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS user_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL UNIQUE,
                    user_name TEXT,
                    start_time DATETIME DEFAULT CURRENT_TIMESTAMP,
                    end_time DATETIME,
                    actions_count INTEGER DEFAULT 0,
                    reviews_completed INTEGER DEFAULT 0
                )
            """)
            
            # Create indexes for performance
            conn.execute("CREATE INDEX IF NOT EXISTS idx_comments_timestamp ON social_media_comments(timestamp)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_comments_platform ON social_media_comments(source_platform)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_comments_hash ON social_media_comments(content_hash)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_threat_level ON threat_analysis(threat_level)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_threat_confidence ON threat_analysis(confidence_score)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_threat_timestamp ON threat_analysis(analysis_timestamp)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_keywords_category ON security_keywords(category)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_keywords_active ON security_keywords(is_active)")
            
            conn.commit()
            logger.info("Database schema initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing database: {e}")
            conn.rollback()
            raise
        finally:
            conn.close()
            
    def update_threat_analysis(self, analysis_id: int, review_status: str, notes: str = None, reviewed_by: str = None) -> bool:
        """Update threat analysis review status"""
        conn = self.get_connection()
        try:
            conn.execute("""
                UPDATE threat_analysis 
                SET review_status = ?, notes = ?, reviewed_by = ?
                WHERE id = ?
            """, (review_status, notes, reviewed_by, analysis_id))
            
            conn.commit()
            return True
            
        except Exception as e:
            logger.error(f"Error updating threat analysis: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
            
    def get_comment_by_id(self, comment_id: int) -> Optional[Dict]:
        """Get a specific comment by ID"""
        conn = self.get_connection()
        try:
            cursor = conn.execute("""
                SELECT c.*, t.threat_level, t.confidence_score, t.sentiment_score, 
                       t.keywords_matched, t.threat_categories, t.analysis_timestamp,
                       t.review_status, t.notes, t.reviewed_by
                FROM social_media_comments c
                LEFT JOIN threat_analysis t ON c.id = t.comment_id
                WHERE c.id = ?
            """, (comment_id,))
            
            row = cursor.fetchone()
            return dict(row) if row else None
            
        except Exception as e:
            logger.error(f"Error getting comment by ID: {e}")
            return None
        finally:
            conn.close()
            
    def insert_comment(self, comment_data: Dict[str, Any]) -> int:
        """Insert a social media comment"""
        conn = self.get_connection()
        try:
            # Generate content hash to prevent duplicates
            content_hash = hashlib.md5(
                f"{comment_data['comment_text']}{comment_data['source_platform']}{comment_data.get('user_id', '')}".encode()
            ).hexdigest()
            
            cursor = conn.execute("""
                INSERT OR IGNORE INTO social_media_comments 
                (comment_text, source_platform, source_url, timestamp, user_id, username, 
                 user_followers, user_verified, post_id, parent_comment_id, likes_count, 
                 shares_count, language, location, content_hash, raw_data)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                comment_data['comment_text'],
                comment_data['source_platform'],
                comment_data.get('source_url'),
                comment_data['timestamp'],
                comment_data.get('user_id'),
                comment_data.get('username'),
                comment_data.get('user_followers'),
                comment_data.get('user_verified', False),
                comment_data.get('post_id'),
                comment_data.get('parent_comment_id'),
                comment_data.get('likes_count', 0),
                comment_data.get('shares_count', 0),
                comment_data.get('language', 'en'),
                comment_data.get('location'),
                content_hash,
                json.dumps(comment_data.get('raw_data', {}))
            ))
            
            comment_id = cursor.lastrowid
            conn.commit()
            return comment_id
            
        except Exception as e:
            logger.error(f"Error inserting comment: {e}")
            conn.rollback()
            return None
        finally:
            conn.close()
            
    def insert_threat_analysis(self, analysis_data: Dict[str, Any]) -> int:
        """Insert threat analysis results"""
        conn = self.get_connection()
        try:
            cursor = conn.execute("""
                INSERT INTO threat_analysis 
                (comment_id, threat_level, confidence_score, sentiment_score, sentiment_label,
                 keywords_matched, threat_categories, analysis_method, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                analysis_data['comment_id'],
                analysis_data['threat_level'],
                analysis_data['confidence_score'],
                analysis_data.get('sentiment_score'),
                analysis_data.get('sentiment_label'),
                json.dumps(analysis_data.get('keywords_matched', [])),
                json.dumps(analysis_data.get('threat_categories', [])),
                analysis_data.get('analysis_method', 'keyword'),
                analysis_data.get('notes')
            ))
            
            analysis_id = cursor.lastrowid
            conn.commit()
            return analysis_id
            
        except Exception as e:
            logger.error(f"Error inserting threat analysis: {e}")
            conn.rollback()
            return None
        finally:
            conn.close()
            
    def get_threats_by_level(self, threat_level: str, limit: int = 100) -> List[Dict]:
        """Get threats by threat level"""
        conn = self.get_connection()
        try:
            cursor = conn.execute("""
                SELECT c.*, t.threat_level, t.confidence_score, t.sentiment_score, 
                       t.keywords_matched, t.threat_categories, t.analysis_timestamp
                FROM social_media_comments c
                JOIN threat_analysis t ON c.id = t.comment_id
                WHERE t.threat_level = ?
                ORDER BY t.analysis_timestamp DESC
                LIMIT ?
            """, (threat_level, limit))
            
            return [dict(row) for row in cursor.fetchall()]
            
        except Exception as e:
            logger.error(f"Error getting threats by level: {e}")
            return []
        finally:
            conn.close()
            
    def get_statistics(self):
        """Get database statistics for dashboard"""
        conn = self.get_connection()
        
        try:
            # Get total comments
            cursor = conn.execute("SELECT COUNT(*) as count FROM social_media_comments")
            total_comments = cursor.fetchone()['count']
            
            # Get threat analysis stats
            cursor = conn.execute("""
                SELECT threat_level, COUNT(*) as count 
                FROM threat_analysis 
                WHERE threat_level IS NOT NULL
                GROUP BY threat_level
            """)
            
            threat_stats = {}
            for row in cursor.fetchall():
                threat_stats[row['threat_level']] = row['count']
            
            # Get recent activity (last 24 hours)
            yesterday = (datetime.now() - timedelta(days=1)).isoformat()
            cursor = conn.execute("""
                SELECT COUNT(*) as count 
                FROM social_media_comments 
                WHERE timestamp >= ?
            """, (yesterday,))
            
            recent_activity = cursor.fetchone()['count']
            
            return {
                'total_comments': total_comments,
                'critical_threats': threat_stats.get('CRITICAL', 0),
                'high_threats': threat_stats.get('HIGH', 0),
                'medium_threats': threat_stats.get('MEDIUM', 0),
                'low_threats': threat_stats.get('LOW', 0),
                'recent_activity': recent_activity,
                'total_threats': sum(threat_stats.values())
            }
            
        except Exception as e:
            print(f"Error getting statistics: {e}")
            return {
                'total_comments': 0,
                'critical_threats': 0,
                'high_threats': 0,
                'medium_threats': 0,
                'low_threats': 0,
                'recent_activity': 0,
                'total_threats': 0
            }
        finally:
            conn.close()

    def search_comments(self, query: str, filters: Dict = None) -> List[Dict]:
        """Search comments with optional filters"""
        conn = self.get_connection()
        try:
            base_query = """
                SELECT c.*, t.threat_level, t.confidence_score, t.sentiment_score
                FROM social_media_comments c
                LEFT JOIN threat_analysis t ON c.id = t.comment_id
                WHERE c.comment_text LIKE ?
            """
            
            params = [f"%{query}%"]
            
            if filters:
                if filters.get('platform'):
                    base_query += " AND c.source_platform = ?"
                    params.append(filters['platform'])
                    
                if filters.get('threat_level'):
                    base_query += " AND t.threat_level = ?"
                    params.append(filters['threat_level'])
                    
                if filters.get('date_from'):
                    base_query += " AND DATE(c.timestamp) >= ?"
                    params.append(filters['date_from'])
                    
                if filters.get('date_to'):
                    base_query += " AND DATE(c.timestamp) <= ?"
                    params.append(filters['date_to'])
            
            base_query += " ORDER BY c.timestamp DESC LIMIT 100"
            
            cursor = conn.execute(base_query, params)
            return [dict(row) for row in cursor.fetchall()]
            
        except Exception as e:
            logger.error(f"Error searching comments: {e}")
            return []
        finally:
            conn.close()
            
    def get_active_keywords(self) -> List[Dict]:
        """Get active security keywords"""
        conn = self.get_connection()
        try:
            cursor = conn.execute("""
                SELECT keyword, category, threat_weight, language
                FROM security_keywords
                WHERE is_active = 1
                ORDER BY threat_weight DESC
            """)
            
            return [dict(row) for row in cursor.fetchall()]
            
        except Exception as e:
            logger.error(f"Error getting active keywords: {e}")
            return []
        finally:
            conn.close()
            
    def initialize_keywords(self):
        """Initialize Pakistan-specific security keywords"""
        keywords_data = [
            # Military/Security Keywords
            ('pakistan army', 'military', 2.0, 'en'),
            ('pak army', 'military', 2.0, 'en'),
            ('military operation', 'military', 1.8, 'en'),
            ('security forces', 'security', 1.5, 'en'),
            ('border security', 'security', 1.7, 'en'),
            ('terrorism', 'terrorism', 2.5, 'en'),
            ('terrorist attack', 'terrorism', 2.8, 'en'),
            ('bomb blast', 'terrorism', 2.5, 'en'),
            ('suicide bomber', 'terrorism', 2.7, 'en'),
            
            # Political Keywords
            ('government', 'political', 1.0, 'en'),
            ('prime minister', 'political', 1.2, 'en'),
            ('establishment', 'political', 1.5, 'en'),
            ('corruption', 'political', 1.3, 'en'),
            ('protest', 'political', 1.4, 'en'),
            
            # Geographic Keywords
            ('karachi', 'geographic', 1.0, 'en'),
            ('lahore', 'geographic', 1.0, 'en'),
            ('islamabad', 'geographic', 1.2, 'en'),
            ('peshawar', 'geographic', 1.1, 'en'),
            ('quetta', 'geographic', 1.1, 'en'),
            ('fata', 'geographic', 1.8, 'en'),
            ('waziristan', 'geographic', 1.9, 'en'),
            ('balochistan', 'geographic', 1.6, 'en'),
            
            # Threat Keywords
            ('threat', 'threat', 1.8, 'en'),
            ('attack', 'threat', 2.0, 'en'),
            ('violence', 'threat', 1.7, 'en'),
            ('kill', 'threat', 2.2, 'en'),
            ('destroy', 'threat', 1.9, 'en'),
            ('revenge', 'threat', 1.8, 'en'),
            
            # Urdu Keywords (transliterated)
            ('fauj', 'military', 2.0, 'ur'),
            ('sarkar', 'political', 1.0, 'ur'),
            ('hukumat', 'political', 1.0, 'ur'),
            ('dehshatgardi', 'terrorism', 2.5, 'ur'),
            ('hamla', 'threat', 2.0, 'ur'),
        ]
        
        conn = self.get_connection()
        try:
            for keyword, category, weight, language in keywords_data:
                conn.execute("""
                    INSERT OR IGNORE INTO security_keywords 
                    (keyword, category, threat_weight, language)
                    VALUES (?, ?, ?, ?)
                """, (keyword, category, weight, language))
            
            conn.commit()
            logger.info("Security keywords initialized")
            
        except Exception as e:
            logger.error(f"Error initializing keywords: {e}")
            conn.rollback()
        finally:
            conn.close()
            
    def get_active_keywords(self, category: str = None) -> List[Dict]:
        """Get active security keywords"""
        conn = self.get_connection()
        try:
            if category:
                cursor = conn.execute("""
                    SELECT * FROM security_keywords 
                    WHERE is_active = TRUE AND category = ?
                    ORDER BY threat_weight DESC
                """, (category,))
            else:
                cursor = conn.execute("""
                    SELECT * FROM security_keywords 
                    WHERE is_active = TRUE
                    ORDER BY threat_weight DESC
                """)
            
            return [dict(row) for row in cursor.fetchall()]
            
        except Exception as e:
            logger.error(f"Error getting keywords: {e}")
            return []
        finally:
            conn.close()
            
    def add_comment(self, comment_text: str, username: str, platform: str = "Manual Entry", location: str = "Unknown") -> Optional[int]:
        """Add a new comment to the database"""
        conn = self.get_connection()
        try:
            # Generate content hash to prevent duplicates
            content_hash = hashlib.md5(
                f"{comment_text}{platform}{username}".encode()
            ).hexdigest()
            
            cursor = conn.execute("""
                INSERT OR IGNORE INTO social_media_comments 
                (comment_text, username, source_platform, location, timestamp, content_hash)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (comment_text, username, platform, location, datetime.now().isoformat(), content_hash))
            
            comment_id = cursor.lastrowid
            conn.commit()
            return comment_id
            
        except Exception as e:
            logger.error(f"Error adding comment: {e}")
            conn.rollback()
            return None
        finally:
            conn.close()
            
    def delete_comment(self, comment_id: int) -> bool:
        """Delete a comment and its associated analysis"""
        conn = self.get_connection()
        try:
            # Delete threat analysis first (foreign key constraint)
            conn.execute("DELETE FROM threat_analysis WHERE comment_id = ?", (comment_id,))
            
            # Delete the comment
            conn.execute("DELETE FROM social_media_comments WHERE id = ?", (comment_id,))
            
            conn.commit()
            return True
            
        except Exception as e:
            logger.error(f"Error deleting comment: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
            
    def get_comments_with_filters(self, platform: str = None, threat_level: str = None, limit: int = 50) -> List[Dict]:
        """Get comments with optional filters"""
        conn = self.get_connection()
        try:
            base_query = """
                SELECT c.*, t.threat_level, t.confidence_score, t.sentiment_label
                FROM social_media_comments c
                LEFT JOIN threat_analysis t ON c.id = t.comment_id
                WHERE 1=1
            """
            
            params = []
            
            if platform and platform != "All":
                base_query += " AND c.source_platform = ?"
                params.append(platform)
                
            if threat_level and threat_level != "All":
                base_query += " AND t.threat_level = ?"
                params.append(threat_level)
                
            base_query += " ORDER BY c.timestamp DESC LIMIT ?"
            params.append(limit)
            
            cursor = conn.execute(base_query, params)
            return [dict(row) for row in cursor.fetchall()]
            
        except Exception as e:
            logger.error(f"Error getting filtered comments: {e}")
            return []
        finally:
            conn.close()

    def get_threat_statistics(self) -> Dict[str, int]:
        """Get threat level statistics"""
        conn = self.get_connection()
        try:
            cursor = conn.execute("""
                SELECT 
                    threat_level,
                    COUNT(*) as count
                FROM threat_analysis 
                WHERE threat_level IS NOT NULL
                GROUP BY threat_level
            """)
            
            stats = {}
            for row in cursor.fetchall():
                stats[row['threat_level']] = row['count']
                
            return stats
            
        except Exception as e:
            logger.error(f"Error getting threat statistics: {e}")
            return {}
        finally:
            conn.close()

    def get_recent_comments(self, limit: int = 10) -> List[Dict]:
        """Get recent comments for dashboard display"""
        conn = self.get_connection()
        try:
            cursor = conn.execute("""
                SELECT c.*, t.threat_level, t.confidence_score
                FROM social_media_comments c
                LEFT JOIN threat_analysis t ON c.id = t.comment_id
                ORDER BY c.timestamp DESC
                LIMIT ?
            """, (limit,))
            
            return [dict(row) for row in cursor.fetchall()]
            
        except Exception as e:
            logger.error(f"Error getting recent comments: {e}")
            return []
        finally:
            conn.close()


# Initialize database and keywords on import
def initialize_database():
    """Initialize database with default data"""
    db = SecurityDatabaseManager()
    db.initialize_keywords()
    return db