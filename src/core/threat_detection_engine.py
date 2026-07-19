"""
Pakistan Security Monitor - Threat Detection Engine
AI-powered threat detection with keyword filtering and pattern recognition
"""

import re
import json
import logging
from typing import Dict, List, Any, Tuple, Optional
from datetime import datetime, timedelta
import sqlite3
from src.data.database_manager import SecurityDatabaseManager
import math

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ThreatDetectionEngine:
    """Advanced threat detection engine for Pakistan security monitoring"""
    
    def __init__(self):
        self.db_manager = SecurityDatabaseManager()
        
        # Pakistan-specific threat patterns
        self.threat_patterns = {
            'violence_threats': {
                'keywords': ['kill', 'murder', 'attack', 'bomb', 'destroy', 'eliminate', 'death'],
                'patterns': [
                    r'\b(kill|murder|attack|bomb|destroy|eliminate)\s+(army|military|government|politician)',
                    r'\b(death\s+to|down\s+with)\s+(army|establishment|government)',
                    r'\b(time\s+to\s+attack|should\s+be\s+killed|must\s+be\s+destroyed)',
                ],
                'weight': 3.0,
                'min_confidence': 0.8
            },
            'anti_military': {
                'keywords': ['pakistan army', 'pak army', 'military', 'generals', 'establishment'],
                'negative_modifiers': ['corrupt', 'traitor', 'enemy', 'terrorist', 'coward', 'murderer'],
                'patterns': [
                    r'\b(pakistan\s+army|pak\s+army|military)\s+is\s+(corrupt|terrorist|enemy|traitor)',
                    r'\b(generals|establishment)\s+(are|is)\s+(corrupt|traitor|enemy)',
                    r'\b(army|military)\s+(has\s+failed|failed|betrayed)',
                ],
                'weight': 2.5,
                'min_confidence': 0.7
            },
            'anti_government': {
                'keywords': ['government', 'politicians', 'prime minister', 'ministers'],
                'negative_modifiers': ['corrupt', 'traitor', 'liar', 'thief', 'criminal'],
                'patterns': [
                    r'\b(government|politicians)\s+(are|is)\s+(corrupt|criminal|traitor)',
                    r'\b(prime\s+minister|minister)\s+is\s+(corrupt|liar|thief)',
                    r'\b(down\s+with|death\s+to)\s+(government|politicians)',
                ],
                'weight': 2.0,
                'min_confidence': 0.6
            },
            'separatist_content': {
                'keywords': ['balochistan', 'sindh', 'punjab', 'kpk', 'independence', 'freedom'],
                'patterns': [
                    r'\b(balochistan|sindh|punjab|kpk)\s+(independence|freedom|separate)',
                    r'\b(free\s+balochistan|azad\s+balochistan)',
                    r'\b(break\s+pakistan|divide\s+pakistan)',
                ],
                'weight': 2.8,
                'min_confidence': 0.75
            },
            'terrorism_support': {
                'keywords': ['taliban', 'isis', 'al-qaeda', 'terrorist', 'jihad', 'martyrdom'],
                'patterns': [
                    r'\b(support|join|help)\s+(taliban|isis|al-qaeda)',
                    r'\b(proud\s+of|support)\s+(terrorist|terrorism)',
                    r'\b(jihad|martyrdom)\s+(against|for)\s+(pakistan|army)',
                ],
                'weight': 3.5,
                'min_confidence': 0.9
            }
        }
        
        # Sentiment indicators
        self.negative_indicators = [
            'hate', 'angry', 'disgusted', 'furious', 'outraged', 'betrayed',
            'disappointed', 'frustrated', 'fed up', 'sick of', 'tired of'
        ]
        
        self.positive_indicators = [
            'love', 'respect', 'proud', 'support', 'appreciate', 'grateful',
            'thankful', 'admire', 'honor', 'salute', 'praise'
        ]
        
    def analyze_comment(self, comment_text: str, metadata: Dict = None) -> Dict[str, Any]:
        """Comprehensive threat analysis of a comment"""
        analysis_result = {
            'threat_level': 'NONE',
            'confidence_score': 0.0,
            'sentiment_score': 0.0,
            'sentiment_label': 'NEUTRAL',
            'keywords_matched': [],
            'threat_categories': [],
            'patterns_matched': [],
            'risk_factors': [],
            'analysis_details': {}
        }
        
        try:
            # Normalize text
            normalized_text = self._normalize_text(comment_text)
            
            # Keyword analysis
            keyword_analysis = self._analyze_keywords(normalized_text)
            analysis_result['keywords_matched'] = keyword_analysis['matched_keywords']
            
            # Pattern matching
            pattern_analysis = self._analyze_patterns(normalized_text)
            analysis_result['patterns_matched'] = pattern_analysis['matched_patterns']
            analysis_result['threat_categories'] = pattern_analysis['threat_categories']
            
            # Sentiment analysis
            sentiment_analysis = self._analyze_sentiment(normalized_text)
            analysis_result['sentiment_score'] = sentiment_analysis['score']
            analysis_result['sentiment_label'] = sentiment_analysis['label']
            
            # Risk factor analysis
            risk_analysis = self._analyze_risk_factors(normalized_text, metadata)
            analysis_result['risk_factors'] = risk_analysis['factors']
            
            # Calculate overall threat level and confidence
            threat_assessment = self._calculate_threat_level(
                keyword_analysis, pattern_analysis, sentiment_analysis, risk_analysis
            )
            analysis_result['threat_level'] = threat_assessment['level']
            analysis_result['confidence_score'] = threat_assessment['confidence']
            
            # Store analysis details
            analysis_result['analysis_details'] = {
                'keyword_score': keyword_analysis['score'],
                'pattern_score': pattern_analysis['score'],
                'sentiment_impact': sentiment_analysis['impact'],
                'risk_multiplier': risk_analysis['multiplier'],
                'final_score': threat_assessment['final_score']
            }
            
        except Exception as e:
            logger.error(f"Error analyzing comment: {e}")
            analysis_result['error'] = str(e)
            
        return analysis_result
        
    def _normalize_text(self, text: str) -> str:
        """Normalize text for analysis"""
        # Convert to lowercase
        text = text.lower()
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        # Handle common abbreviations and variations
        replacements = {
            'pak army': 'pakistan army',
            'pak govt': 'pakistan government',
            'govt': 'government',
            'pm': 'prime minister',
            'pti': 'pakistan tehreek insaf',
            'pmln': 'pakistan muslim league nawaz',
            'ppp': 'pakistan peoples party'
        }
        
        for old, new in replacements.items():
            text = text.replace(old, new)
            
        return text
        
    def _analyze_keywords(self, text: str) -> Dict[str, Any]:
        """Analyze keywords in the text"""
        keywords = self.db_manager.get_active_keywords()
        matched_keywords = []
        total_score = 0.0
        
        for keyword_data in keywords:
            keyword = keyword_data['keyword'].lower()
            if keyword in text:
                matched_keywords.append({
                    'keyword': keyword_data['keyword'],
                    'category': keyword_data['category'],
                    'weight': keyword_data['threat_weight']
                })
                total_score += keyword_data['threat_weight']
                
        # Normalize score
        normalized_score = min(total_score / 10.0, 1.0)  # Cap at 1.0
        
        return {
            'matched_keywords': [k['keyword'] for k in matched_keywords],
            'keyword_details': matched_keywords,
            'score': normalized_score,
            'raw_score': total_score
        }
        
    def _analyze_patterns(self, text: str) -> Dict[str, Any]:
        """Analyze threat patterns in the text"""
        matched_patterns = []
        threat_categories = []
        total_score = 0.0
        
        for category, pattern_data in self.threat_patterns.items():
            category_matched = False
            
            # Check keyword combinations
            if 'keywords' in pattern_data and 'negative_modifiers' in pattern_data:
                for keyword in pattern_data['keywords']:
                    if keyword in text:
                        for modifier in pattern_data['negative_modifiers']:
                            if modifier in text:
                                matched_patterns.append(f"{category}: {keyword} + {modifier}")
                                total_score += pattern_data['weight']
                                category_matched = True
                                break
                        if category_matched:
                            break
            
            # Check regex patterns
            if 'patterns' in pattern_data:
                for pattern in pattern_data['patterns']:
                    if re.search(pattern, text, re.IGNORECASE):
                        matched_patterns.append(f"{category}: regex match")
                        total_score += pattern_data['weight']
                        category_matched = True
                        break
                        
            if category_matched:
                threat_categories.append(category)
                
        # Normalize score
        normalized_score = min(total_score / 15.0, 1.0)  # Cap at 1.0
        
        return {
            'matched_patterns': matched_patterns,
            'threat_categories': threat_categories,
            'score': normalized_score,
            'raw_score': total_score
        }
        
    def _analyze_sentiment(self, text: str) -> Dict[str, Any]:
        """Analyze sentiment of the text"""
        positive_count = sum(1 for indicator in self.positive_indicators if indicator in text)
        negative_count = sum(1 for indicator in self.negative_indicators if indicator in text)
        
        # Calculate sentiment score (-1 to 1)
        if positive_count + negative_count == 0:
            sentiment_score = 0.0
            sentiment_label = 'NEUTRAL'
            impact = 1.0
        else:
            sentiment_score = (positive_count - negative_count) / (positive_count + negative_count)
            
            if sentiment_score > 0.3:
                sentiment_label = 'POSITIVE'
                impact = 0.7  # Reduce threat impact for positive sentiment
            elif sentiment_score < -0.3:
                sentiment_label = 'NEGATIVE'
                impact = 1.3  # Increase threat impact for negative sentiment
            else:
                sentiment_label = 'NEUTRAL'
                impact = 1.0
                
        return {
            'score': sentiment_score,
            'label': sentiment_label,
            'impact': impact,
            'positive_indicators': positive_count,
            'negative_indicators': negative_count
        }
        
    def _analyze_risk_factors(self, text: str, metadata: Dict = None) -> Dict[str, Any]:
        """Analyze additional risk factors"""
        risk_factors = []
        risk_multiplier = 1.0
        
        # Text-based risk factors
        if len(text) > 500:  # Very long posts might be more serious
            risk_factors.append('long_content')
            risk_multiplier *= 1.1
            
        # Check for multiple threat categories in single comment
        threat_keywords = ['army', 'government', 'attack', 'kill', 'bomb']
        threat_count = sum(1 for keyword in threat_keywords if keyword in text)
        if threat_count >= 3:
            risk_factors.append('multiple_threats')
            risk_multiplier *= 1.2
            
        # Check for urgency indicators
        urgency_words = ['now', 'today', 'immediately', 'urgent', 'time has come']
        if any(word in text for word in urgency_words):
            risk_factors.append('urgency_indicators')
            risk_multiplier *= 1.15
            
        # Metadata-based risk factors (if available)
        if metadata:
            # High follower count might amplify reach
            if metadata.get('user_followers', 0) > 10000:
                risk_factors.append('high_reach_user')
                risk_multiplier *= 1.1
                
            # Verified users carry more weight
            if metadata.get('user_verified', False):
                risk_factors.append('verified_user')
                risk_multiplier *= 1.2
                
            # High engagement suggests viral potential
            if metadata.get('likes_count', 0) > 100 or metadata.get('shares_count', 0) > 50:
                risk_factors.append('high_engagement')
                risk_multiplier *= 1.15
                
        return {
            'factors': risk_factors,
            'multiplier': min(risk_multiplier, 2.0)  # Cap multiplier at 2.0
        }
        
    def _calculate_threat_level(self, keyword_analysis: Dict, pattern_analysis: Dict, 
                              sentiment_analysis: Dict, risk_analysis: Dict) -> Dict[str, Any]:
        """Calculate overall threat level and confidence"""
        
        # Base score calculation
        base_score = (
            keyword_analysis['score'] * 0.3 +
            pattern_analysis['score'] * 0.4 +
            abs(sentiment_analysis['score']) * 0.3
        )
        
        # Apply sentiment impact
        adjusted_score = base_score * sentiment_analysis['impact']
        
        # Apply risk multiplier
        final_score = adjusted_score * risk_analysis['multiplier']
        
        # Cap final score at 1.0
        final_score = min(final_score, 1.0)
        
        # Determine threat level
        if final_score >= 0.8:
            threat_level = 'CRITICAL'
            confidence = min(0.85 + (final_score - 0.8) * 0.75, 0.98)
        elif final_score >= 0.6:
            threat_level = 'HIGH'
            confidence = min(0.70 + (final_score - 0.6) * 0.75, 0.89)
        elif final_score >= 0.4:
            threat_level = 'MEDIUM'
            confidence = min(0.50 + (final_score - 0.4) * 1.0, 0.74)
        elif final_score >= 0.2:
            threat_level = 'LOW'
            confidence = min(0.30 + (final_score - 0.2) * 1.0, 0.54)
        else:
            threat_level = 'NONE'
            confidence = min(0.05 + final_score * 1.25, 0.35)
            
        return {
            'level': threat_level,
            'confidence': confidence,
            'final_score': final_score
        }
        
    def batch_analyze_comments(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Analyze a batch of unanalyzed comments"""
        conn = self.db_manager.get_connection()
        results = []
        
        try:
            # Get comments without threat analysis
            cursor = conn.execute("""
                SELECT c.* FROM social_media_comments c
                LEFT JOIN threat_analysis t ON c.id = t.comment_id
                WHERE t.id IS NULL
                ORDER BY c.collected_at DESC
                LIMIT ?
            """, (limit,))
            
            comments = cursor.fetchall()
            
            for comment in comments:
                comment_dict = dict(comment)
                
                # Prepare metadata
                metadata = {
                    'user_followers': comment_dict.get('user_followers'),
                    'user_verified': comment_dict.get('user_verified'),
                    'likes_count': comment_dict.get('likes_count'),
                    'shares_count': comment_dict.get('shares_count')
                }
                
                # Analyze comment
                analysis = self.analyze_comment(comment_dict['comment_text'], metadata)
                
                # Store analysis in database
                analysis_data = {
                    'comment_id': comment_dict['id'],
                    'threat_level': analysis['threat_level'],
                    'confidence_score': analysis['confidence_score'],
                    'sentiment_score': analysis['sentiment_score'],
                    'sentiment_label': analysis['sentiment_label'],
                    'keywords_matched': analysis['keywords_matched'],
                    'threat_categories': analysis['threat_categories'],
                    'analysis_method': 'ai_engine',
                    'notes': f"Patterns: {', '.join(analysis['patterns_matched'][:3])}"  # Limit notes length
                }
                
                analysis_id = self.db_manager.insert_threat_analysis(analysis_data)
                
                if analysis_id:
                    results.append({
                        'comment_id': comment_dict['id'],
                        'analysis_id': analysis_id,
                        'threat_level': analysis['threat_level'],
                        'confidence': analysis['confidence_score']
                    })
                    
        except Exception as e:
            logger.error(f"Error in batch analysis: {e}")
        finally:
            conn.close()
            
        return results
        
    def search_similar_threats(self, comment_text: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Find similar threat patterns"""
        # Analyze the input comment
        analysis = self.analyze_comment(comment_text)
        matched_keywords = analysis['keywords_matched']
        threat_categories = analysis['threat_categories']
        
        if not matched_keywords and not threat_categories:
            return []
            
        conn = self.db_manager.get_connection()
        similar_threats = []
        
        try:
            # Build search query for similar patterns
            keyword_conditions = []
            params = []
            
            for keyword in matched_keywords[:5]:  # Limit to top 5 keywords
                keyword_conditions.append("c.comment_text LIKE ?")
                params.append(f"%{keyword}%")
                
            if keyword_conditions:
                query = f"""
                    SELECT c.*, t.threat_level, t.confidence_score, t.keywords_matched
                    FROM social_media_comments c
                    JOIN threat_analysis t ON c.id = t.comment_id
                    WHERE ({' OR '.join(keyword_conditions)})
                    AND t.threat_level IN ('CRITICAL', 'HIGH', 'MEDIUM')
                    ORDER BY t.confidence_score DESC, c.timestamp DESC
                    LIMIT ?
                """
                params.append(limit)
                
                cursor = conn.execute(query, params)
                similar_threats = [dict(row) for row in cursor.fetchall()]
                
        except Exception as e:
            logger.error(f"Error finding similar threats: {e}")
        finally:
            conn.close()
            
        return similar_threats
        
    def get_real_time_alerts(self, hours: Optional[int] = 24) -> List[Dict[str, Any]]:
        """Get real-time threat alerts"""
        conn = self.db_manager.get_connection()
        alerts = []
        
        try:
            time_clause = ""
            if hours is not None and hours > 0:
                # Use comment event timestamp for time filtering to include all records
                time_clause = "AND c.timestamp >= datetime('now', '-{} hours')".format(hours)

            query = """
                SELECT c.*, t.threat_level, t.confidence_score, t.threat_categories
                FROM social_media_comments c
                JOIN threat_analysis t ON c.id = t.comment_id
                WHERE 1=1
                {time_clause}
                ORDER BY t.confidence_score DESC, c.timestamp DESC
            """.format(time_clause=time_clause)

            cursor = conn.execute(query)
            
            alerts = [dict(row) for row in cursor.fetchall()]
            
        except Exception as e:
            logger.error(f"Error getting real-time alerts: {e}")
        finally:
            conn.close()
            
        return alerts

    def analyze_comment_batch(self, comments):
        """Analyze a batch of comments for threats"""
        results = []
        
        for comment in comments:
            try:
                analysis = self.analyze_comment(comment['comment_text'])
                
                # Store analysis in database
                analysis_data = {
                    'comment_id': comment['id'],
                    'threat_level': analysis['threat_level'],
                    'confidence_score': analysis['confidence_score'],
                    'sentiment_label': analysis['sentiment']['label'],
                    'sentiment_score': analysis['sentiment']['score'],
                    'keywords_matched': json.dumps(analysis['keywords_matched']),
                    'threat_categories': json.dumps(analysis['threat_categories']),
                    'analysis_timestamp': datetime.now().isoformat(),
                    'review_status': 'PENDING' if analysis['threat_level'] in ['CRITICAL', 'HIGH'] else 'AUTO_APPROVED'
                }
                
                self.db_manager.insert_threat_analysis(analysis_data)
                results.append(analysis)
                
            except Exception as e:
                print(f"Error analyzing comment {comment.get('id', 'unknown')}: {e}")
                continue
                
        return results

    def get_threat_trends(self, days=30):
        """Get threat trends over the specified number of days"""
        conn = self.db_manager.get_connection()
        
        try:
            # Calculate date range
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days)
            
            cursor = conn.execute("""
                SELECT 
                    DATE(c.timestamp) as date,
                    t.threat_level,
                    COUNT(*) as count
                FROM social_media_comments c
                JOIN threat_analysis t ON c.id = t.comment_id
                WHERE c.timestamp >= ? AND c.timestamp <= ?
                AND t.threat_level IS NOT NULL
                GROUP BY DATE(c.timestamp), t.threat_level
                ORDER BY date DESC
            """, (start_date.isoformat(), end_date.isoformat()))
            
            trends = {}
            for row in cursor.fetchall():
                date = row['date']
                if date not in trends:
                    trends[date] = {'CRITICAL': 0, 'HIGH': 0, 'MEDIUM': 0, 'LOW': 0}
                trends[date][row['threat_level']] = row['count']
                
            return trends
            
        except Exception as e:
            print(f"Error getting threat trends: {e}")
            return {}
        finally:
            conn.close()

    def highlight_critical_keywords(self, text, keywords=None):
        """Highlight critical keywords in text"""
        if not keywords:
            # Get critical keywords from database
            conn = self.db_manager.get_connection()
            try:
                cursor = conn.execute("""
                    SELECT keyword FROM security_keywords 
                    WHERE threat_weight >= 2.0 AND is_active = 1
                """)
                keywords = [row['keyword'] for row in cursor.fetchall()]
            except Exception as e:
                print(f"Error getting keywords: {e}")
                keywords = []
            finally:
                conn.close()
        
        highlighted_text = text
        for keyword in keywords:
            # Case-insensitive highlighting
            pattern = re.compile(re.escape(keyword), re.IGNORECASE)
            highlighted_text = pattern.sub(
                f'<mark style="background-color: #ff6b6b; color: white; padding: 2px 4px; border-radius: 3px;">{keyword}</mark>',
                highlighted_text
            )
            
        return highlighted_text

    def get_keyword_matches(self, text):
        """Get all keyword matches for a given text"""
        conn = self.db_manager.get_connection()
        
        try:
            cursor = conn.execute("""
                SELECT keyword, category, threat_weight 
                FROM security_keywords 
                WHERE is_active = 1
            """)
            
            keywords = cursor.fetchall()
            matches = []
            
            text_lower = text.lower()
            
            for keyword_row in keywords:
                keyword = keyword_row['keyword'].lower()
                if keyword in text_lower:
                    matches.append({
                        'keyword': keyword_row['keyword'],
                        'category': keyword_row['category'],
                        'threat_weight': keyword_row['threat_weight']
                    })
                    
            return matches
            
        except Exception as e:
            print(f"Error getting keyword matches: {e}")
            return []
        finally:
            conn.close()

if __name__ == "__main__":
    # Test the threat detection engine
    engine = ThreatDetectionEngine()
    
    test_comments = [
        "Pakistan army is corrupt and should be destroyed",
        "I love Pakistan army and respect their sacrifices",
        "The government needs to improve healthcare system",
        "Time to attack these corrupt politicians and generals"
    ]
    
    for comment in test_comments:
        result = engine.analyze_comment(comment)
        print(f"\nComment: {comment}")
        print(f"Threat Level: {result['threat_level']}")
        print(f"Confidence: {result['confidence_score']:.2f}")
        print(f"Keywords: {result['keywords_matched']}")
        print(f"Categories: {result['threat_categories']}")