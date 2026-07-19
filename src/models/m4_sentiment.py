#!/usr/bin/env python3
"""
Dark Watch AI v2.0 - Model 4: Sentiment/Aggression Analyzer
Lightweight polarity analysis to modulate A/C class predictions
CPU-optimized with multiple sentiment analysis approaches
"""

import re
import math
from typing import Dict, List, Tuple, Optional
import logging
from pathlib import Path
import json
from collections import defaultdict

# Try to import transformers for sentiment analysis
try:
    from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
    import torch
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False
    logging.warning("transformers not available, using lexicon-based fallback")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SentimentAggressionAnalyzer:
    """
    Sentiment and aggression analysis for threat detection
    Combines multiple approaches for robust sentiment scoring
    """
    
    def __init__(self, use_transformer: bool = True):
        """
        Initialize sentiment analyzer
        
        Args:
            use_transformer: Whether to use transformer-based sentiment analysis
        """
        
        self.use_transformer = use_transformer and TRANSFORMERS_AVAILABLE
        self.sentiment_pipeline = None
        
        # Sentiment lexicons
        self.positive_words = {
            'en': [
                'good', 'great', 'excellent', 'amazing', 'wonderful', 'fantastic',
                'awesome', 'brilliant', 'perfect', 'beautiful', 'love', 'like',
                'enjoy', 'happy', 'joy', 'pleased', 'satisfied', 'grateful',
                'thank', 'appreciate', 'kind', 'nice', 'sweet', 'caring',
                'helpful', 'supportive', 'friendly', 'positive', 'optimistic'
            ],
            'urdu': [
                'اچھا', 'بہترین', 'شاندار', 'خوبصورت', 'محبت', 'پسند',
                'خوش', 'خوشی', 'شکریہ', 'مہربان', 'اچھے', 'دوست'
            ],
            'roman_urdu': [
                'achha', 'behtareen', 'shandar', 'khubsurat', 'mohabbat',
                'pasand', 'khush', 'khushi', 'shukriya', 'mehrban'
            ]
        }
        
        self.negative_words = {
            'en': [
                'bad', 'terrible', 'awful', 'horrible', 'disgusting', 'hate',
                'angry', 'mad', 'furious', 'rage', 'annoyed', 'frustrated',
                'sad', 'depressed', 'upset', 'disappointed', 'worried',
                'scared', 'afraid', 'nervous', 'stressed', 'anxious'
            ],
            'urdu': [
                'برا', 'خراب', 'گھٹیا', 'نفرت', 'غصہ', 'ناراض',
                'غمگین', 'پریشان', 'ڈرا ہوا', 'خوفزدہ'
            ],
            'roman_urdu': [
                'bura', 'kharab', 'ghatiya', 'nafrat', 'gussa', 'naraz',
                'ghamgeen', 'pareshan', 'dara hua', 'khofzada'
            ]
        }
        
        self.aggression_words = {
            'en': [
                'kill', 'murder', 'destroy', 'attack', 'fight', 'beat',
                'punch', 'kick', 'hit', 'smash', 'crush', 'break',
                'violent', 'aggressive', 'hostile', 'angry', 'rage',
                'fury', 'brutal', 'savage', 'vicious', 'fierce',
                'threatening', 'menacing', 'intimidating', 'bullying'
            ],
            'urdu': [
                'قتل', 'مار', 'حملہ', 'لڑائی', 'مارنا', 'توڑنا',
                'تشدد', 'غصہ', 'غضب', 'دھمکی', 'ڈرانا'
            ],
            'roman_urdu': [
                'qatal', 'maar', 'hamla', 'larai', 'marna', 'torna',
                'tashadud', 'gussa', 'ghazab', 'dhamki', 'darana'
            ]
        }
        
        self.intensifiers = [
            'very', 'extremely', 'really', 'totally', 'completely',
            'absolutely', 'definitely', 'certainly', 'surely',
            'highly', 'deeply', 'strongly', 'seriously'
        ]
        
        self.negations = [
            'not', 'no', 'never', 'nothing', 'nobody', 'nowhere',
            'neither', 'nor', 'none', 'without', 'lack', 'absent'
        ]
        
        # Initialize transformer model if available
        if self.use_transformer:
            self._initialize_transformer()
    
    def _initialize_transformer(self):
        """Initialize transformer-based sentiment analysis"""
        
        try:
            # CPU-optimized settings
            torch.set_num_threads(2)
            
            logger.info("Loading sentiment analysis pipeline")
            
            # Use a lightweight sentiment model
            self.sentiment_pipeline = pipeline(
                "sentiment-analysis",
                model="cardiffnlp/twitter-roberta-base-sentiment-latest",
                tokenizer="cardiffnlp/twitter-roberta-base-sentiment-latest",
                device=-1,  # CPU only
                max_length=128,
                truncation=True
            )
            
            logger.info("Sentiment pipeline loaded successfully")
            
        except Exception as e:
            logger.warning(f"Failed to load transformer sentiment model: {e}")
            self.sentiment_pipeline = None
            self.use_transformer = False
    
    def analyze_sentiment(self, text: str) -> Dict[str, float]:
        """
        Analyze sentiment and aggression in text
        
        Args:
            text: Input text to analyze
            
        Returns:
            Dictionary with sentiment scores and features
        """
        
        # Get transformer-based sentiment if available
        transformer_sentiment = self._get_transformer_sentiment(text)
        
        # Get lexicon-based sentiment
        lexicon_sentiment = self._get_lexicon_sentiment(text)
        
        # Get aggression score
        aggression_score = self._get_aggression_score(text)
        
        # Get emotional intensity
        intensity_score = self._get_intensity_score(text)
        
        # Combine scores
        if transformer_sentiment and self.use_transformer:
            # Weight transformer more heavily
            polarity = 0.7 * transformer_sentiment['polarity'] + 0.3 * lexicon_sentiment['polarity']
            confidence = transformer_sentiment['confidence']
        else:
            polarity = lexicon_sentiment['polarity']
            confidence = lexicon_sentiment['confidence']
        
        # Calculate final sentiment features
        sentiment_features = {
            'polarity': polarity,  # -1 (negative) to +1 (positive)
            'confidence': confidence,  # 0 to 1
            'aggression': aggression_score,  # 0 to 1
            'intensity': intensity_score,  # 0 to 1
            'negativity': max(0, -polarity),  # 0 to 1
            'positivity': max(0, polarity),   # 0 to 1
        }
        
        # Calculate modulation scores for threat classes
        modulation_scores = self._calculate_modulation_scores(sentiment_features)
        
        return {
            **sentiment_features,
            **modulation_scores
        }
    
    def _get_transformer_sentiment(self, text: str) -> Optional[Dict]:
        """Get sentiment using transformer model"""
        
        if not self.sentiment_pipeline:
            return None
        
        try:
            # Truncate text for efficiency
            text_truncated = text[:200]
            
            result = self.sentiment_pipeline(text_truncated)[0]
            
            # Convert to polarity score
            label = result['label'].lower()
            score = result['score']
            
            if 'positive' in label:
                polarity = score
            elif 'negative' in label:
                polarity = -score
            else:  # neutral
                polarity = 0.0
            
            return {
                'polarity': polarity,
                'confidence': score
            }
            
        except Exception as e:
            logger.error(f"Transformer sentiment analysis failed: {e}")
            return None
    
    def _get_lexicon_sentiment(self, text: str) -> Dict:
        """Get sentiment using lexicon-based approach"""
        
        text_lower = text.lower()
        words = re.findall(r'\b\w+\b', text_lower)
        
        positive_count = 0
        negative_count = 0
        total_sentiment_words = 0
        
        # Count sentiment words across all languages
        for lang in ['en', 'urdu', 'roman_urdu']:
            for word in words:
                if word in self.positive_words.get(lang, []):
                    positive_count += 1
                    total_sentiment_words += 1
                elif word in self.negative_words.get(lang, []):
                    negative_count += 1
                    total_sentiment_words += 1
        
        # Apply intensifiers
        intensifier_boost = 0
        for intensifier in self.intensifiers:
            if intensifier in text_lower:
                intensifier_boost += 0.2
        
        # Apply negations
        negation_penalty = 0
        for negation in self.negations:
            if negation in text_lower:
                negation_penalty += 0.3
        
        # Calculate polarity
        if total_sentiment_words > 0:
            raw_polarity = (positive_count - negative_count) / total_sentiment_words
            
            # Apply modifiers
            if raw_polarity > 0:
                polarity = min(1.0, raw_polarity + intensifier_boost - negation_penalty)
            else:
                polarity = max(-1.0, raw_polarity - intensifier_boost + negation_penalty)
            
            confidence = min(1.0, total_sentiment_words / len(words))
        else:
            polarity = 0.0
            confidence = 0.0
        
        return {
            'polarity': polarity,
            'confidence': confidence
        }
    
    def _get_aggression_score(self, text: str) -> float:
        """Calculate aggression score"""
        
        text_lower = text.lower()
        words = re.findall(r'\b\w+\b', text_lower)
        
        aggression_count = 0
        total_words = len(words)
        
        # Count aggression words across all languages
        for lang in ['en', 'urdu', 'roman_urdu']:
            for word in words:
                if word in self.aggression_words.get(lang, []):
                    aggression_count += 1
        
        # Check for aggressive patterns
        aggressive_patterns = [
            r'!{2,}',  # Multiple exclamation marks
            r'[A-Z]{3,}',  # ALL CAPS words
            r'\b(kill|destroy|attack|fight)\s+\w+',  # Aggressive verbs with targets
        ]
        
        pattern_bonus = 0
        for pattern in aggressive_patterns:
            if re.search(pattern, text):
                pattern_bonus += 0.1
        
        # Calculate final aggression score
        if total_words > 0:
            base_score = aggression_count / total_words
            aggression_score = min(1.0, base_score + pattern_bonus)
        else:
            aggression_score = 0.0
        
        return aggression_score
    
    def _get_intensity_score(self, text: str) -> float:
        """Calculate emotional intensity score"""
        
        # Check for intensity indicators
        intensity_indicators = [
            (r'!{2,}', 0.3),  # Multiple exclamation marks
            (r'\?{2,}', 0.2),  # Multiple question marks
            (r'[A-Z]{3,}', 0.2),  # ALL CAPS
            (r'\.{3,}', 0.1),  # Multiple dots
            (r'[!?]{1}', 0.1),  # Single exclamation/question
        ]
        
        intensity_score = 0.0
        
        for pattern, weight in intensity_indicators:
            matches = len(re.findall(pattern, text))
            intensity_score += matches * weight
        
        # Check for intensifier words
        text_lower = text.lower()
        for intensifier in self.intensifiers:
            if intensifier in text_lower:
                intensity_score += 0.15
        
        return min(1.0, intensity_score)
    
    def _calculate_modulation_scores(self, sentiment_features: Dict) -> Dict:
        """Calculate modulation scores for threat classes"""
        
        polarity = sentiment_features['polarity']
        aggression = sentiment_features['aggression']
        intensity = sentiment_features['intensity']
        
        # Modulation for Violence/Incitement (A)
        # High aggression and negative sentiment boost A
        a_modulation = (
            0.4 * aggression +
            0.3 * sentiment_features['negativity'] +
            0.3 * intensity
        )
        
        # Modulation for Fraud/Scam (B)
        # Neutral to slightly positive sentiment (persuasive)
        # Low aggression (more subtle)
        b_modulation = (
            0.3 * (1 - aggression) +  # Low aggression
            0.4 * (0.5 - abs(polarity)) +  # Neutral sentiment
            0.3 * intensity
        )
        
        # Modulation for Toxic/Hostility (C)
        # High negativity and moderate aggression
        c_modulation = (
            0.5 * sentiment_features['negativity'] +
            0.3 * aggression +
            0.2 * intensity
        )
        
        # Modulation for Benign (D)
        # Positive sentiment and low aggression
        d_modulation = (
            0.5 * sentiment_features['positivity'] +
            0.3 * (1 - aggression) +
            0.2 * (1 - intensity)
        )
        
        return {
            'a_modulation': min(1.0, a_modulation),
            'b_modulation': min(1.0, b_modulation),
            'c_modulation': min(1.0, c_modulation),
            'd_modulation': min(1.0, d_modulation)
        }
    
    def get_sentiment_explanation(self, text: str) -> Dict:
        """Get detailed explanation of sentiment analysis"""
        
        analysis = self.analyze_sentiment(text)
        
        # Find contributing words
        text_lower = text.lower()
        words = re.findall(r'\b\w+\b', text_lower)
        
        contributing_words = {
            'positive': [],
            'negative': [],
            'aggressive': [],
            'intensifiers': []
        }
        
        # Find positive words
        for lang in ['en', 'urdu', 'roman_urdu']:
            for word in words:
                if word in self.positive_words.get(lang, []):
                    contributing_words['positive'].append(word)
                elif word in self.negative_words.get(lang, []):
                    contributing_words['negative'].append(word)
                elif word in self.aggression_words.get(lang, []):
                    contributing_words['aggressive'].append(word)
        
        # Find intensifiers
        for word in words:
            if word in self.intensifiers:
                contributing_words['intensifiers'].append(word)
        
        return {
            'analysis': analysis,
            'contributing_words': contributing_words,
            'patterns_detected': self._detect_patterns(text)
        }
    
    def _detect_patterns(self, text: str) -> List[str]:
        """Detect emotional/aggressive patterns in text"""
        
        patterns = []
        
        if re.search(r'!{2,}', text):
            patterns.append('Multiple exclamation marks')
        
        if re.search(r'[A-Z]{3,}', text):
            patterns.append('ALL CAPS text')
        
        if re.search(r'\?{2,}', text):
            patterns.append('Multiple question marks')
        
        if re.search(r'[!?]{3,}', text):
            patterns.append('Excessive punctuation')
        
        # Check for aggressive sentence structures
        if re.search(r'\b(i will|i\'ll|gonna)\s+(kill|destroy|hurt)', text.lower()):
            patterns.append('Threatening language structure')
        
        if re.search(r'\b(you are|you\'re)\s+(stupid|idiot|moron)', text.lower()):
            patterns.append('Direct insult pattern')
        
        return patterns

# Example usage and testing
if __name__ == "__main__":
    # Initialize analyzer
    analyzer = SentimentAggressionAnalyzer()
    
    # Test texts
    test_texts = [
        "I WILL KILL YOU!!!",  # High aggression, negative
        "You are so stupid and worthless",  # Toxic, negative
        "Send money for guaranteed profit!",  # Neutral/positive (persuasive)
        "Thank you so much for your help",  # Positive, low aggression
        "I'm really angry about this situation",  # Negative, moderate intensity
        "This is absolutely amazing work!",  # Positive, high intensity
        "مجھے بہت غصہ آ رہا ہے",  # Urdu: I'm very angry
        "tum bilkul bewaqoof ho",  # Roman Urdu: You are completely stupid
    ]
    
    # Test sentiment analysis
    for text in test_texts:
        analysis = analyzer.analyze_sentiment(text)
        explanation = analyzer.get_sentiment_explanation(text)
        
        print(f"\nText: {text}")
        print(f"Polarity: {analysis['polarity']:.3f}")
        print(f"Aggression: {analysis['aggression']:.3f}")
        print(f"Intensity: {analysis['intensity']:.3f}")
        print(f"A modulation: {analysis['a_modulation']:.3f}")
        print(f"C modulation: {analysis['c_modulation']:.3f}")
        
        if explanation['contributing_words']['aggressive']:
            print(f"Aggressive words: {explanation['contributing_words']['aggressive']}")
        
        if explanation['patterns_detected']:
            print(f"Patterns: {explanation['patterns_detected']}")
        
        print("-" * 50)