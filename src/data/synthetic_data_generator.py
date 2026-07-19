"""
Pakistan Security Monitor - Synthetic Data Generator
Generate realistic mock social media comments for threat detection testing
"""

import random
import json
from datetime import datetime, timedelta
from typing import List, Dict, Any
import hashlib
from src.data.database_manager import SecurityDatabaseManager

class SyntheticDataGenerator:
    """Generate realistic synthetic social media data for testing"""
    
    def __init__(self):
        self.db_manager = SecurityDatabaseManager()
        
        # Pakistan-specific locations
        self.locations = [
            'Karachi', 'Lahore', 'Islamabad', 'Rawalpindi', 'Faisalabad',
            'Multan', 'Peshawar', 'Quetta', 'Sialkot', 'Gujranwala',
            'Hyderabad', 'Bahawalpur', 'Sargodha', 'Sukkur', 'Larkana'
        ]
        
        # Social media platforms
        self.platforms = ['twitter', 'facebook', 'reddit', 'telegram', 'youtube']
        
        # User name patterns
        self.username_patterns = [
            'user_{id}', 'pak_citizen_{id}', 'truth_seeker_{id}', 
            'concerned_pak_{id}', 'patriot_{id}', 'voice_of_pak_{id}',
            'real_pakistani_{id}', 'awam_{id}', 'justice_seeker_{id}'
        ]
        
        # Critical threat comments (anti-government/military)
        self.critical_comments = [
            "The Pakistan army has failed us completely. Time for revolution against this corrupt establishment.",
            "These generals are destroying our country. We need to take action against the military leadership.",
            "The government and army are both enemies of the people. Revolution is the only solution.",
            "Pakistan army is nothing but a terrorist organization. They must be stopped at all costs.",
            "Time to attack these corrupt politicians and military officers. They deserve what's coming.",
            "The establishment has betrayed Pakistan. We should eliminate these traitors one by one.",
            "Pakistan army kills innocent people. They are worse than terrorists. Death to the generals.",
            "This government and military must be destroyed. Violence is the only language they understand.",
            "The time has come to bomb the parliament and GHQ. Enough is enough with this corruption.",
            "Pakistan army are cowards and murderers. Someone should teach them a lesson they won't forget."
        ]
        
        # High threat comments
        self.high_comments = [
            "Pakistan army is corrupt and incompetent. They don't deserve any respect from the people.",
            "The military establishment is the root of all problems in Pakistan. They must go.",
            "These generals are selling Pakistan to foreign powers. Traitors in uniform.",
            "The government is a puppet of the army. Both institutions have failed the nation.",
            "Pakistan army has destroyed democracy. They are the real terrorists in this country.",
            "The establishment thinks they own Pakistan. Time to show them who the real boss is.",
            "Military operations in tribal areas are genocide. The army is committing war crimes.",
            "These corrupt generals live in luxury while people suffer. Justice will come for them.",
            "The Pakistan army protects only the elite. They are enemies of the common man.",
            "This military leadership has no shame. They have sold Pakistan's sovereignty."
        ]
        
        # Medium threat comments
        self.medium_comments = [
            "Pakistan army needs serious reforms. The current leadership is questionable.",
            "The military budget is too high while people are starving. Wrong priorities.",
            "Pakistan army should focus on borders instead of politics. Stay in barracks.",
            "The government is weak and the army is overstepping. Balance is needed.",
            "Military interference in politics is damaging Pakistan's democracy.",
            "Pakistan army's role in politics should be questioned by every citizen.",
            "The establishment needs to be held accountable for their decisions.",
            "Pakistan's military spending is excessive. Money should go to education and health.",
            "The army should serve the people, not control them. Democracy first.",
            "Military courts are against civilian supremacy. This is not acceptable."
        ]
        
        # Low threat comments
        self.low_comments = [
            "Pakistan army should improve their public relations. Communication is important.",
            "The military needs better training programs for modern warfare challenges.",
            "Pakistan army has done good work in flood relief operations recently.",
            "Military academies should focus more on ethics and human rights training.",
            "The army's role in CPEC security is important for Pakistan's development.",
            "Pakistan army veterans deserve better healthcare and pension facilities.",
            "Military exercises with friendly countries help improve our capabilities.",
            "The army should invest more in cyber security and modern technology.",
            "Pakistan army's peacekeeping missions abroad represent the country well.",
            "Military engineering corps has contributed to infrastructure development."
        ]
        
        # Neutral/positive comments
        self.neutral_comments = [
            "Pakistan army is defending our borders day and night. Respect for our soldiers.",
            "Proud of Pakistan army's sacrifices for the nation. Long live Pakistan.",
            "Our military is one of the strongest in the region. Pakistan Zindabad.",
            "Pakistan army has always protected the country in difficult times.",
            "Salute to Pakistan army for their service to the motherland.",
            "The military has made great sacrifices in the war against terrorism.",
            "Pakistan army's disaster relief work is commendable and appreciated.",
            "Our soldiers are heroes who protect Pakistan's sovereignty.",
            "Pakistan army's professionalism is recognized internationally.",
            "The military has played a crucial role in Pakistan's development."
        ]
        
    def generate_username(self) -> str:
        """Generate realistic username"""
        pattern = random.choice(self.username_patterns)
        user_id = random.randint(1000, 99999)
        return pattern.format(id=user_id)
        
    def generate_user_metadata(self) -> Dict[str, Any]:
        """Generate realistic user metadata"""
        return {
            'user_followers': random.randint(10, 50000),
            'user_verified': random.choice([True] + [False] * 20),  # 5% verified
            'location': random.choice(self.locations + [None] * 5)  # Some without location
        }
        
    def generate_engagement_metrics(self) -> Dict[str, int]:
        """Generate realistic engagement metrics"""
        likes = random.randint(0, 1000)
        return {
            'likes_count': likes,
            'shares_count': random.randint(0, likes // 3)  # Shares usually less than likes
        }
        
    def assign_threat_level(self, comment: str) -> tuple:
        """Assign threat level based on comment content"""
        comment_lower = comment.lower()
        
        # Critical threats - violence, revolution, attacks
        critical_keywords = ['revolution', 'attack', 'kill', 'bomb', 'destroy', 'eliminate', 'death to', 'violence']
        if any(keyword in comment_lower for keyword in critical_keywords):
            return 'CRITICAL', random.uniform(0.85, 0.98)
            
        # High threats - strong anti-government/military sentiment
        high_keywords = ['corrupt', 'traitor', 'enemy', 'terrorist', 'coward', 'murderer', 'failed', 'betray']
        if any(keyword in comment_lower for keyword in high_keywords):
            return 'HIGH', random.uniform(0.70, 0.89)
            
        # Medium threats - criticism and questioning
        medium_keywords = ['questionable', 'wrong', 'should', 'needs', 'reform', 'accountability']
        if any(keyword in comment_lower for keyword in medium_keywords):
            return 'MEDIUM', random.uniform(0.50, 0.74)
            
        # Low threats - mild criticism
        low_keywords = ['improve', 'better', 'focus', 'training']
        if any(keyword in comment_lower for keyword in low_keywords):
            return 'LOW', random.uniform(0.30, 0.54)
            
        # Neutral/positive
        return 'NONE', random.uniform(0.05, 0.35)
        
    def calculate_sentiment(self, comment: str, threat_level: str) -> tuple:
        """Calculate sentiment score and label"""
        if threat_level in ['CRITICAL', 'HIGH']:
            sentiment_score = random.uniform(-0.9, -0.5)
            sentiment_label = 'NEGATIVE'
        elif threat_level == 'MEDIUM':
            sentiment_score = random.uniform(-0.6, -0.2)
            sentiment_label = 'NEGATIVE'
        elif threat_level == 'LOW':
            sentiment_score = random.uniform(-0.3, 0.1)
            sentiment_label = random.choice(['NEGATIVE', 'NEUTRAL'])
        else:
            sentiment_score = random.uniform(0.2, 0.9)
            sentiment_label = 'POSITIVE'
            
        return sentiment_score, sentiment_label
        
    def extract_keywords(self, comment: str) -> List[str]:
        """Extract security keywords from comment"""
        keywords = self.db_manager.get_active_keywords()
        matched_keywords = []
        
        comment_lower = comment.lower()
        for keyword_data in keywords:
            if keyword_data['keyword'].lower() in comment_lower:
                matched_keywords.append(keyword_data['keyword'])
                
        return matched_keywords
        
    def generate_comment_batch(self, count: int = 100) -> List[Dict[str, Any]]:
        """Generate a batch of synthetic comments"""
        comments = []
        
        # Distribution of threat levels
        threat_distribution = {
            'CRITICAL': int(count * 0.05),  # 5%
            'HIGH': int(count * 0.15),      # 15%
            'MEDIUM': int(count * 0.25),    # 25%
            'LOW': int(count * 0.25),       # 25%
            'NONE': int(count * 0.30)       # 30%
        }
        
        comment_pools = {
            'CRITICAL': self.critical_comments,
            'HIGH': self.high_comments,
            'MEDIUM': self.medium_comments,
            'LOW': self.low_comments,
            'NONE': self.neutral_comments
        }
        
        for threat_level, num_comments in threat_distribution.items():
            for _ in range(num_comments):
                # Select base comment and add variations
                base_comment = random.choice(comment_pools[threat_level])
                
                # Add some variations to make comments unique
                variations = [
                    base_comment,
                    base_comment + " #Pakistan",
                    base_comment + " What do you think?",
                    base_comment + " Share if you agree.",
                    "Honestly, " + base_comment.lower(),
                    base_comment + " This is the reality.",
                ]
                
                comment_text = random.choice(variations)
                
                # Generate metadata
                username = self.generate_username()
                user_meta = self.generate_user_metadata()
                engagement = self.generate_engagement_metrics()
                
                # Generate timestamp (last 30 days)
                timestamp = datetime.now() - timedelta(
                    days=random.randint(0, 30),
                    hours=random.randint(0, 23),
                    minutes=random.randint(0, 59)
                )
                
                comment_data = {
                    'comment_text': comment_text,
                    'source_platform': random.choice(self.platforms),
                    'source_url': f"https://example.com/post/{random.randint(100000, 999999)}",
                    'timestamp': timestamp,
                    'user_id': f"user_{random.randint(100000, 999999)}",
                    'username': username,
                    'user_followers': user_meta['user_followers'],
                    'user_verified': user_meta['user_verified'],
                    'post_id': f"post_{random.randint(100000, 999999)}",
                    'likes_count': engagement['likes_count'],
                    'shares_count': engagement['shares_count'],
                    'language': random.choice(['en', 'ur']),
                    'location': user_meta['location'],
                    'raw_data': {
                        'generated': True,
                        'batch_id': f"synthetic_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                    }
                }
                
                comments.append(comment_data)
                
        return comments
        
    def generate_and_store_data(self, num_comments: int = 500):
        """Generate and store synthetic data in database"""
        print(f"Generating {num_comments} synthetic comments...")
        
        # Initialize keywords first
        self.db_manager.initialize_keywords()
        
        # Generate comments in batches
        batch_size = 100
        total_inserted = 0
        
        for i in range(0, num_comments, batch_size):
            batch_count = min(batch_size, num_comments - i)
            comments = self.generate_comment_batch(batch_count)
            
            print(f"Processing batch {i//batch_size + 1}...")
            
            for comment_data in comments:
                # Insert comment
                comment_id = self.db_manager.insert_comment(comment_data)
                
                if comment_id:
                    # Generate threat analysis
                    threat_level, confidence = self.assign_threat_level(comment_data['comment_text'])
                    sentiment_score, sentiment_label = self.calculate_sentiment(
                        comment_data['comment_text'], threat_level
                    )
                    matched_keywords = self.extract_keywords(comment_data['comment_text'])
                    
                    # Determine threat categories
                    threat_categories = []
                    if 'army' in comment_data['comment_text'].lower() or 'military' in comment_data['comment_text'].lower():
                        threat_categories.append('anti-military')
                    if 'government' in comment_data['comment_text'].lower() or 'politician' in comment_data['comment_text'].lower():
                        threat_categories.append('anti-government')
                    if any(word in comment_data['comment_text'].lower() for word in ['attack', 'bomb', 'kill', 'violence']):
                        threat_categories.append('violence')
                    if 'corrupt' in comment_data['comment_text'].lower():
                        threat_categories.append('corruption')
                        
                    analysis_data = {
                        'comment_id': comment_id,
                        'threat_level': threat_level,
                        'confidence_score': confidence,
                        'sentiment_score': sentiment_score,
                        'sentiment_label': sentiment_label,
                        'keywords_matched': matched_keywords,
                        'threat_categories': threat_categories,
                        'analysis_method': 'synthetic_generation',
                        'notes': f'Synthetic data generated on {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}'
                    }
                    
                    self.db_manager.insert_threat_analysis(analysis_data)
                    total_inserted += 1
                    
        print(f"Successfully generated and stored {total_inserted} synthetic comments")
        
        # Print statistics
        stats = self.db_manager.get_statistics()
        print("\nDatabase Statistics:")
        print(f"Total Comments: {stats.get('total_comments', 0)}")
        print(f"Threats by Level: {stats.get('threats_by_level', {})}")
        print(f"Comments by Platform: {stats.get('comments_by_platform', {})}")
        print(f"Average Confidence: {stats.get('avg_confidence', 0):.2f}")

if __name__ == "__main__":
    generator = SyntheticDataGenerator()
    generator.generate_and_store_data(1000)  # Generate 1000 synthetic comments