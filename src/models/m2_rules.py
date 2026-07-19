#!/usr/bin/env python3
"""
Dark Watch AI v2.0 - Model 2: Rules/Aho-Corasick Pattern Matcher
Multilingual lexicon-based detection (EN/Urdu/Roman-Urdu)
Fast pattern matching for threat keywords and phrases
"""

import re
import json
from typing import Dict, List, Set, Tuple
import logging
from collections import defaultdict

# Try to import ahocorasick, fallback to regex if not available
try:
    import ahocorasick
    AHOCORASICK_AVAILABLE = True
except ImportError:
    AHOCORASICK_AVAILABLE = False
    logging.warning("ahocorasick not available, using regex fallback")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RulesBasedDetector:
    """
    Rules-based threat detection using pattern matching
    Supports English, Urdu, and Roman Urdu lexicons
    """
    
    def __init__(self):
        self.automaton = None
        self.regex_patterns = {}
        self.lexicons = {
            'A': {  # Violence/Incitement
                'en': [
                    'kill', 'murder', 'assassinate', 'destroy', 'eliminate', 'attack',
                    'bomb', 'explosive', 'weapon', 'gun', 'knife', 'violence',
                    'threat', 'harm', 'hurt', 'damage', 'fight', 'war',
                    'death', 'die', 'blood', 'shoot', 'stab', 'beat',
                    'terror', 'terrorist', 'jihad', 'extremist', 'radical'
                ],
                'urdu': [
                    'قتل', 'مار', 'حملہ', 'بم', 'ہتھیار', 'بندوق',
                    'چاقو', 'تشدد', 'دھمکی', 'نقصان', 'لڑائی', 'جنگ',
                    'موت', 'خون', 'گولی', 'مارنا', 'دہشت گرد'
                ],
                'roman_urdu': [
                    'qatal', 'maar', 'hamla', 'bam', 'hathyar', 'bandooq',
                    'chaqu', 'tashadud', 'dhamki', 'nuqsan', 'larai', 'jung',
                    'maut', 'khoon', 'goli', 'marna', 'dehshat gard'
                ]
            },
            'B': {  # Fraud/Scam/Financial Crime
                'en': [
                    'scam', 'fraud', 'money', 'cash', 'bitcoin', 'crypto',
                    'investment', 'profit', 'guarantee', 'double', 'triple',
                    'lottery', 'winner', 'prize', 'inheritance', 'million',
                    'bank', 'account', 'transfer', 'wire', 'paypal',
                    'credit card', 'cvv', 'pin', 'password', 'login',
                    'phishing', 'fake', 'counterfeit', 'stolen', 'illegal'
                ],
                'urdu': [
                    'دھوکہ', 'فراڈ', 'پیسہ', 'رقم', 'بٹ کوائن', 'کرپٹو',
                    'سرمایہ کاری', 'منافع', 'ضمانت', 'دوگنا', 'لاٹری',
                    'انعام', 'بینک', 'اکاؤنٹ', 'منتقل', 'کریڈٹ کارڈ',
                    'جعلی', 'چوری', 'غیر قانونی'
                ],
                'roman_urdu': [
                    'dhoka', 'fraud', 'paisa', 'raqam', 'bitcoin', 'crypto',
                    'sarmaya kari', 'munafa', 'zamaanat', 'doguna', 'lottery',
                    'inaam', 'bank', 'account', 'transfer', 'credit card',
                    'jaali', 'chori', 'ghair qanooni'
                ]
            },
            'C': {  # Toxic/Hostility/Hate
                'en': [
                    'hate', 'stupid', 'idiot', 'moron', 'fool', 'loser',
                    'ugly', 'disgusting', 'pathetic', 'worthless', 'trash',
                    'racist', 'sexist', 'bigot', 'nazi', 'fascist',
                    'shut up', 'go away', 'get lost', 'die', 'kys',
                    'toxic', 'hostile', 'aggressive', 'rude', 'mean'
                ],
                'urdu': [
                    'نفرت', 'بیوقوف', 'احمق', 'گندا', 'بدصورت',
                    'گھٹیا', 'فالتو', 'کوڑا', 'نسل پرست', 'چپ رہو',
                    'چلے جاؤ', 'مر جاؤ', 'زہریلا', 'دشمنی', 'بدتمیز'
                ],
                'roman_urdu': [
                    'nafrat', 'bewaqoof', 'ahmaq', 'ganda', 'badsoorat',
                    'ghatiya', 'faltu', 'koora', 'nasal parast', 'chup raho',
                    'chale jao', 'mar jao', 'zahrila', 'dushmani', 'badtameez'
                ]
            },
            'D': {  # Benign (positive indicators)
                'en': [
                    'good', 'nice', 'great', 'awesome', 'wonderful', 'excellent',
                    'thank', 'please', 'sorry', 'excuse', 'help', 'support',
                    'love', 'like', 'enjoy', 'happy', 'smile', 'laugh',
                    'peace', 'harmony', 'friendship', 'kindness', 'respect'
                ],
                'urdu': [
                    'اچھا', 'بہترین', 'شکریہ', 'برائے کرم', 'معاف کریں',
                    'مدد', 'محبت', 'پسند', 'خوش', 'مسکراہٹ', 'ہنسی',
                    'امن', 'دوستی', 'مہربانی', 'احترام'
                ],
                'roman_urdu': [
                    'achha', 'behtareen', 'shukriya', 'baraye karam', 'maaf karen',
                    'madad', 'mohabbat', 'pasand', 'khush', 'muskurahat', 'hansi',
                    'aman', 'dosti', 'mehrbani', 'ehtram'
                ]
            }
        }
        
        # Compile patterns
        self._compile_patterns()
        
        # Weight multipliers for different pattern types
        self.weights = {
            'exact_match': 1.0,
            'partial_match': 0.7,
            'context_boost': 0.3,
            'language_bonus': {
                'en': 1.0,
                'urdu': 1.2,  # Slightly higher weight for Urdu detection
                'roman_urdu': 1.1
            }
        }
    
    def _compile_patterns(self):
        """Compile all patterns for efficient matching"""
        
        if AHOCORASICK_AVAILABLE:
            self._compile_ahocorasick()
        else:
            self._compile_regex()
    
    def _compile_ahocorasick(self):
        """Compile patterns using Aho-Corasick automaton"""
        
        logger.info("Compiling Aho-Corasick automaton")
        
        self.automaton = ahocorasick.Automaton()
        
        # Add all patterns to automaton
        pattern_id = 0
        self.pattern_map = {}
        
        for label, languages in self.lexicons.items():
            for lang, patterns in languages.items():
                for pattern in patterns:
                    # Add case-insensitive patterns
                    self.automaton.add_word(pattern.lower(), (pattern_id, label, lang, pattern))
                    self.pattern_map[pattern_id] = (label, lang, pattern)
                    pattern_id += 1
        
        # Make automaton
        self.automaton.make_automaton()
        logger.info(f"Compiled {pattern_id} patterns in Aho-Corasick automaton")
    
    def _compile_regex(self):
        """Compile patterns using regex (fallback)"""
        
        logger.info("Compiling regex patterns")
        
        for label, languages in self.lexicons.items():
            self.regex_patterns[label] = {}
            
            for lang, patterns in languages.items():
                # Create regex pattern for this language/label combination
                escaped_patterns = [re.escape(p) for p in patterns]
                pattern = r'\b(?:' + '|'.join(escaped_patterns) + r')\b'
                self.regex_patterns[label][lang] = re.compile(pattern, re.IGNORECASE)
        
        logger.info("Regex patterns compiled")
    
    def detect_patterns(self, text: str) -> Dict[str, float]:
        """
        Detect threat patterns in text
        
        Args:
            text: Input text to analyze
            
        Returns:
            Dictionary with scores for each class
        """
        
        if AHOCORASICK_AVAILABLE:
            return self._detect_ahocorasick(text)
        else:
            return self._detect_regex(text)
    
    def _detect_ahocorasick(self, text: str) -> Dict[str, float]:
        """Pattern detection using Aho-Corasick"""
        
        text_lower = text.lower()
        matches = defaultdict(list)
        
        # Find all matches
        for end_index, (pattern_id, label, lang, pattern) in self.automaton.iter(text_lower):
            matches[label].append({
                'pattern': pattern,
                'language': lang,
                'position': end_index - len(pattern) + 1,
                'length': len(pattern)
            })
        
        # Calculate scores
        scores = self._calculate_scores(matches, text)
        
        return scores
    
    def _detect_regex(self, text: str) -> Dict[str, float]:
        """Pattern detection using regex"""
        
        matches = defaultdict(list)
        
        for label, lang_patterns in self.regex_patterns.items():
            for lang, pattern in lang_patterns.items():
                
                # Find all matches for this pattern
                for match in pattern.finditer(text):
                    matches[label].append({
                        'pattern': match.group(),
                        'language': lang,
                        'position': match.start(),
                        'length': len(match.group())
                    })
        
        # Calculate scores
        scores = self._calculate_scores(matches, text)
        
        return scores
    
    def _calculate_scores(self, matches: Dict, text: str) -> Dict[str, float]:
        """Calculate final scores based on pattern matches"""
        
        scores = {'A': 0.0, 'B': 0.0, 'C': 0.0, 'D': 0.0}
        text_length = len(text.split())
        
        for label, match_list in matches.items():
            if not match_list:
                continue
            
            label_score = 0.0
            unique_patterns = set()
            
            for match in match_list:
                pattern = match['pattern']
                language = match['language']
                
                # Base score for match
                base_score = self.weights['exact_match']
                
                # Language bonus
                lang_bonus = self.weights['language_bonus'].get(language, 1.0)
                
                # Unique pattern bonus (avoid double counting)
                if pattern not in unique_patterns:
                    unique_patterns.add(pattern)
                    pattern_score = base_score * lang_bonus
                else:
                    pattern_score = base_score * lang_bonus * 0.5  # Reduced for duplicates
                
                label_score += pattern_score
            
            # Normalize by text length (longer texts get slightly lower scores)
            if text_length > 0:
                length_factor = min(1.0, 10.0 / text_length)
                label_score *= length_factor
            
            # Apply context boosting
            label_score = self._apply_context_boost(label_score, match_list, text)
            
            # Cap maximum score
            scores[label] = min(1.0, label_score)
        
        # Special handling for benign class
        if scores['D'] > 0 and any(scores[label] > 0 for label in ['A', 'B', 'C']):
            # Reduce benign score if threat indicators present
            scores['D'] *= 0.5
        
        return scores
    
    def _apply_context_boost(self, base_score: float, matches: List, text: str) -> float:
        """Apply context-based score boosting"""
        
        # Check for clustering of threat words
        if len(matches) >= 2:
            positions = [m['position'] for m in matches]
            positions.sort()
            
            # If multiple threat words are close together, boost score
            for i in range(len(positions) - 1):
                distance = positions[i + 1] - positions[i]
                if distance < 50:  # Within 50 characters
                    base_score += self.weights['context_boost']
        
        # Check for intensifiers
        intensifiers = ['very', 'extremely', 'really', 'totally', 'completely']
        text_lower = text.lower()
        
        for intensifier in intensifiers:
            if intensifier in text_lower:
                base_score += self.weights['context_boost'] * 0.5
        
        return base_score
    
    def get_rule_hits(self, text: str) -> List[str]:
        """
        Get list of specific rules/patterns that matched
        
        Args:
            text: Input text to analyze
            
        Returns:
            List of matched patterns
        """
        
        hits = []
        text_lower = text.lower()
        
        if AHOCORASICK_AVAILABLE and self.automaton:
            for end_index, (pattern_id, label, lang, pattern) in self.automaton.iter(text_lower):
                hits.append(f"{pattern} ({lang})")
        else:
            # Regex fallback
            for label, lang_patterns in self.regex_patterns.items():
                for lang, pattern in lang_patterns.items():
                    for match in pattern.finditer(text):
                        hits.append(f"{match.group()} ({lang})")
        
        return list(set(hits))  # Remove duplicates
    
    def add_custom_patterns(self, label: str, language: str, patterns: List[str]):
        """Add custom patterns to the detector"""
        
        if label not in self.lexicons:
            self.lexicons[label] = {}
        
        if language not in self.lexicons[label]:
            self.lexicons[label][language] = []
        
        self.lexicons[label][language].extend(patterns)
        
        # Recompile patterns
        self._compile_patterns()
        
        logger.info(f"Added {len(patterns)} custom patterns for {label}/{language}")
    
    def get_statistics(self) -> Dict:
        """Get statistics about loaded patterns"""
        
        stats = {
            'total_patterns': 0,
            'by_label': {},
            'by_language': defaultdict(int)
        }
        
        for label, languages in self.lexicons.items():
            label_count = 0
            for lang, patterns in languages.items():
                count = len(patterns)
                label_count += count
                stats['by_language'][lang] += count
            
            stats['by_label'][label] = label_count
            stats['total_patterns'] += label_count
        
        return stats

# Example usage and testing
if __name__ == "__main__":
    # Initialize detector
    detector = RulesBasedDetector()
    
    # Print statistics
    stats = detector.get_statistics()
    print(f"Loaded patterns: {stats}")
    
    # Test texts
    test_texts = [
        "I will kill you with my gun!",  # A - Violence (English)
        "Send me money for guaranteed profit",  # B - Fraud (English)
        "You are such an idiot, I hate you",  # C - Toxic (English)
        "Thank you for your help, have a nice day",  # D - Benign (English)
        "تم کو مار دوں گا",  # A - Violence (Urdu)
        "paisa bhejo guaranteed munafa",  # B - Fraud (Roman Urdu)
        "tum bewaqoof ho",  # C - Toxic (Roman Urdu)
    ]
    
    # Test detection
    for text in test_texts:
        scores = detector.detect_patterns(text)
        hits = detector.get_rule_hits(text)
        
        predicted_label = max(scores, key=scores.get)
        confidence = scores[predicted_label]
        
        print(f"\nText: {text}")
        print(f"Prediction: {predicted_label} (confidence: {confidence:.3f})")
        print(f"All scores: {scores}")
        print(f"Rule hits: {hits}")
        print("-" * 50)