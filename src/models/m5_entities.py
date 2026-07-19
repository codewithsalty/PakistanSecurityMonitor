#!/usr/bin/env python3
"""
Dark Watch AI v2.0 - Model 5: Entities/Patterns Detector
Regex/NER for CVV, crypto, amounts, weapons, and other threat indicators
Boosts B (fraud) and A (violence) class predictions
"""

import re
import json
from typing import Dict, List, Tuple, Set, Optional
import logging
from collections import defaultdict
from pathlib import Path

# Try to import spaCy for NER
try:
    import spacy
    from spacy import displacy
    SPACY_AVAILABLE = True
except ImportError:
    SPACY_AVAILABLE = False
    logging.warning("spaCy not available, using regex-only approach")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EntitiesPatternDetector:
    """
    Entity and pattern detection for threat classification
    Detects financial, weapon, personal, and other threat-related entities
    """
    
    def __init__(self, spacy_model: str = "en_core_web_sm"):
        """
        Initialize entity detector
        
        Args:
            spacy_model: SpaCy model name for NER
        """
        
        self.spacy_model_name = spacy_model
        self.nlp = None
        
        # Initialize spaCy if available
        if SPACY_AVAILABLE:
            self._initialize_spacy()
        
        # Define regex patterns for different entity types
        self.patterns = {
            # Financial patterns (boost B - Fraud)
            'credit_card': [
                r'\b(?:4[0-9]{12}(?:[0-9]{3})?|5[1-5][0-9]{14}|3[47][0-9]{13}|3[0-9]{13}|6(?:011|5[0-9]{2})[0-9]{12})\b',
                r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b',
                r'\b\d{13,19}\b'
            ],
            'cvv': [
                r'\bcvv\s*:?\s*\d{3,4}\b',
                r'\bcvc\s*:?\s*\d{3,4}\b',
                r'\bsecurity\s+code\s*:?\s*\d{3,4}\b',
                r'\b\d{3,4}\s*(?:cvv|cvc)\b'
            ],
            'bank_account': [
                r'\b(?:account|acc)\s*(?:number|no|#)\s*:?\s*\d{8,17}\b',
                r'\brouting\s*(?:number|no)\s*:?\s*\d{9}\b',
                r'\biban\s*:?\s*[A-Z]{2}\d{2}[A-Z0-9]{4,30}\b',
                r'\bsort\s*code\s*:?\s*\d{2}-?\d{2}-?\d{2}\b'
            ],
            'cryptocurrency': [
                r'\b[13][a-km-zA-HJ-NP-Z1-9]{25,34}\b',  # Bitcoin address
                r'\b0x[a-fA-F0-9]{40}\b',  # Ethereum address
                r'\b[LM3][a-km-zA-HJ-NP-Z1-9]{26,33}\b',  # Litecoin address
                r'\bbitcoin\s*(?:address|wallet)\s*:?\s*[a-zA-Z0-9]+\b',
                r'\bethereum\s*(?:address|wallet)\s*:?\s*0x[a-fA-F0-9]+\b'
            ],
            'money_amounts': [
                r'\$\d{1,3}(?:,\d{3})*(?:\.\d{2})?',
                r'\b\d{1,3}(?:,\d{3})*\s*(?:dollars?|usd|euros?|eur|pounds?|gbp)\b',
                r'\b(?:rs|pkr|rupees?)\s*\d{1,3}(?:,\d{3})*\b',
                r'\b\d+(?:\.\d+)?\s*(?:million|billion|thousand|k|m|b)\b'
            ],
            'ssn': [
                r'\b\d{3}-?\d{2}-?\d{4}\b',
                r'\bssn\s*:?\s*\d{3}-?\d{2}-?\d{4}\b',
                r'\bsocial\s+security\s*:?\s*\d{3}-?\d{2}-?\d{4}\b'
            ],
            
            # Weapon patterns (boost A - Violence)
            'weapons': [
                r'\b(?:gun|rifle|pistol|shotgun|revolver|firearm)s?\b',
                r'\b(?:ak-?47|ar-?15|m16|glock|beretta|smith\s*&?\s*wesson)\b',
                r'\b(?:knife|blade|sword|machete|dagger)s?\b',
                r'\b(?:bomb|explosive|grenade|dynamite|c4|tnt)\b',
                r'\b(?:ammunition|ammo|bullets?|rounds?)\b',
                r'\b\d+\s*(?:gauge|caliber|mm)\b'
            ],
            'weapon_actions': [
                r'\b(?:shoot|fire|trigger|reload|aim|target)\b',
                r'\b(?:stab|slash|cut|pierce)\b',
                r'\b(?:detonate|explode|blow\s*up)\b',
                r'\b(?:load|chamber|cock)\s+(?:gun|weapon)\b'
            ],
            
            # Personal information patterns
            'personal_info': [
                r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',  # Email
                r'\b(?:\+?1[-.\s]?)?\(?[0-9]{3}\)?[-.\s]?[0-9]{3}[-.\s]?[0-9]{4}\b',  # Phone
                r'\b\d{1,5}\s+[A-Za-z\s]+(?:street|st|avenue|ave|road|rd|drive|dr|lane|ln|way|blvd)\b',  # Address
                r'\b(?:password|pwd|pass)\s*:?\s*[A-Za-z0-9!@#$%^&*]+\b'
            ],
            
            # Drug/illegal substance patterns
            'drugs': [
                r'\b(?:cocaine|heroin|methamphetamine|meth|ecstasy|mdma|lsd|marijuana|weed|cannabis)\b',
                r'\b(?:fentanyl|oxycodone|adderall|xanax|valium)\b',
                r'\b(?:dealer|dealing|trafficking|smuggling)\b'
            ],
            
            # Hate/discrimination patterns (boost C - Toxic)
            'hate_targets': [
                r'\b(?:jews?|muslims?|christians?|hindus?|buddhists?)\b',
                r'\b(?:blacks?|whites?|asians?|latinos?|hispanics?)\b',
                r'\b(?:immigrants?|refugees?|foreigners?)\b',
                r'\b(?:gays?|lesbians?|transgender|lgbtq)\b'
            ],
            
            # Location patterns
            'locations': [
                r'\b(?:school|university|college|hospital|church|mosque|synagogue|temple)\b',
                r'\b(?:airport|station|mall|market|plaza)\b',
                r'\b(?:government|federal|state|city\s+hall)\b'
            ]
        }
        
        # Compile regex patterns
        self.compiled_patterns = {}
        self._compile_patterns()
        
        # Entity weights for different threat classes
        self.entity_weights = {
            'A': {  # Violence/Incitement
                'weapons': 0.8,
                'weapon_actions': 0.6,
                'locations': 0.3,
                'hate_targets': 0.4
            },
            'B': {  # Fraud/Scam
                'credit_card': 0.9,
                'cvv': 0.9,
                'bank_account': 0.8,
                'cryptocurrency': 0.7,
                'money_amounts': 0.6,
                'ssn': 0.8,
                'personal_info': 0.5
            },
            'C': {  # Toxic/Hostility
                'hate_targets': 0.7,
                'personal_info': 0.3
            },
            'D': {  # Benign (negative weights)
                'money_amounts': -0.2,  # Money mentions can be benign
                'locations': -0.1
            }
        }
    
    def _initialize_spacy(self):
        """Initialize spaCy NLP model"""
        
        try:
            logger.info(f"Loading spaCy model: {self.spacy_model_name}")
            self.nlp = spacy.load(self.spacy_model_name)
            logger.info("spaCy model loaded successfully")
            
        except OSError:
            logger.warning(f"spaCy model {self.spacy_model_name} not found, trying en_core_web_sm")
            try:
                self.nlp = spacy.load("en_core_web_sm")
                logger.info("Loaded en_core_web_sm model")
            except OSError:
                logger.warning("No spaCy model available, using regex-only approach")
                self.nlp = None
        except Exception as e:
            logger.error(f"Failed to load spaCy model: {e}")
            self.nlp = None
    
    def _compile_patterns(self):
        """Compile all regex patterns"""
        
        logger.info("Compiling entity patterns")
        
        for category, pattern_list in self.patterns.items():
            compiled_list = []
            for pattern in pattern_list:
                try:
                    compiled_list.append(re.compile(pattern, re.IGNORECASE))
                except re.error as e:
                    logger.warning(f"Invalid regex pattern in {category}: {pattern} - {e}")
            
            self.compiled_patterns[category] = compiled_list
        
        total_patterns = sum(len(patterns) for patterns in self.compiled_patterns.values())
        logger.info(f"Compiled {total_patterns} entity patterns")
    
    def detect_entities(self, text: str) -> Dict:
        """
        Detect entities and patterns in text
        
        Args:
            text: Input text to analyze
            
        Returns:
            Dictionary with detected entities and threat scores
        """
        
        # Detect regex patterns
        regex_entities = self._detect_regex_entities(text)
        
        # Detect NER entities if spaCy available
        ner_entities = self._detect_ner_entities(text) if self.nlp else {}
        
        # Combine and score entities
        all_entities = {**regex_entities, **ner_entities}
        
        # Calculate threat class scores
        threat_scores = self._calculate_threat_scores(all_entities)
        
        return {
            'entities': all_entities,
            'threat_scores': threat_scores,
            'entity_count': sum(len(entities) for entities in all_entities.values()),
            'high_risk_entities': self._get_high_risk_entities(all_entities)
        }
    
    def _detect_regex_entities(self, text: str) -> Dict[str, List[Dict]]:
        """Detect entities using regex patterns"""
        
        entities = defaultdict(list)
        
        for category, patterns in self.compiled_patterns.items():
            for pattern in patterns:
                for match in pattern.finditer(text):
                    entities[category].append({
                        'text': match.group(),
                        'start': match.start(),
                        'end': match.end(),
                        'confidence': 0.8,  # Regex confidence
                        'method': 'regex'
                    })
        
        return dict(entities)
    
    def _detect_ner_entities(self, text: str) -> Dict[str, List[Dict]]:
        """Detect entities using spaCy NER"""
        
        if not self.nlp:
            return {}
        
        entities = defaultdict(list)
        
        try:
            # Process text with spaCy
            doc = self.nlp(text[:1000])  # Limit text length for performance
            
            # Extract named entities
            for ent in doc.ents:
                category = self._map_spacy_label(ent.label_)
                if category:
                    entities[category].append({
                        'text': ent.text,
                        'start': ent.start_char,
                        'end': ent.end_char,
                        'confidence': 0.9,  # NER confidence
                        'method': 'ner',
                        'label': ent.label_
                    })
        
        except Exception as e:
            logger.error(f"NER processing failed: {e}")
        
        return dict(entities)
    
    def _map_spacy_label(self, label: str) -> Optional[str]:
        """Map spaCy entity labels to our categories"""
        
        label_mapping = {
            'MONEY': 'money_amounts',
            'PERSON': 'personal_info',
            'ORG': 'locations',
            'GPE': 'locations',  # Geopolitical entity
            'LOC': 'locations',
            'FACILITY': 'locations',
            'PRODUCT': 'weapons',  # Some products might be weapons
            'EVENT': 'locations'
        }
        
        return label_mapping.get(label)
    
    def _calculate_threat_scores(self, entities: Dict) -> Dict[str, float]:
        """Calculate threat scores based on detected entities"""
        
        scores = {'A': 0.0, 'B': 0.0, 'C': 0.0, 'D': 0.0}
        
        for category, entity_list in entities.items():
            if not entity_list:
                continue
            
            entity_count = len(entity_list)
            
            # Calculate score for each threat class
            for threat_class, weights in self.entity_weights.items():
                if category in weights:
                    weight = weights[category]
                    
                    # Base score from entity count and weight
                    base_score = min(1.0, entity_count * abs(weight) * 0.3)
                    
                    # Apply confidence weighting
                    avg_confidence = sum(e.get('confidence', 0.5) for e in entity_list) / entity_count
                    confidence_weighted_score = base_score * avg_confidence
                    
                    # Add or subtract based on weight sign
                    if weight > 0:
                        scores[threat_class] += confidence_weighted_score
                    else:
                        scores[threat_class] = max(0.0, scores[threat_class] + weight * confidence_weighted_score)
        
        # Normalize scores
        for class_label in scores:
            scores[class_label] = min(1.0, scores[class_label])
        
        return scores
    
    def _get_high_risk_entities(self, entities: Dict) -> List[Dict]:
        """Get list of high-risk entities"""
        
        high_risk_categories = ['credit_card', 'cvv', 'weapons', 'cryptocurrency', 'ssn']
        high_risk_entities = []
        
        for category, entity_list in entities.items():
            if category in high_risk_categories:
                for entity in entity_list:
                    high_risk_entities.append({
                        'category': category,
                        'text': entity['text'],
                        'risk_level': 'high',
                        'reason': f'Detected {category} pattern'
                    })
        
        return high_risk_entities
    
    def get_entity_explanation(self, text: str) -> Dict:
        """Get detailed explanation of entity detection"""
        
        detection_result = self.detect_entities(text)
        
        explanation = {
            'summary': {
                'total_entities': detection_result['entity_count'],
                'high_risk_count': len(detection_result['high_risk_entities']),
                'threat_scores': detection_result['threat_scores']
            },
            'details': {},
            'risk_assessment': self._assess_risk_level(detection_result)
        }
        
        # Detailed breakdown by category
        for category, entity_list in detection_result['entities'].items():
            if entity_list:
                explanation['details'][category] = {
                    'count': len(entity_list),
                    'entities': [e['text'] for e in entity_list],
                    'threat_contribution': self._get_threat_contribution(category)
                }
        
        return explanation
    
    def _assess_risk_level(self, detection_result: Dict) -> str:
        """Assess overall risk level based on detected entities"""
        
        high_risk_count = len(detection_result['high_risk_entities'])
        max_threat_score = max(detection_result['threat_scores'].values())
        
        if high_risk_count >= 3 or max_threat_score >= 0.8:
            return 'critical'
        elif high_risk_count >= 2 or max_threat_score >= 0.6:
            return 'high'
        elif high_risk_count >= 1 or max_threat_score >= 0.4:
            return 'medium'
        elif max_threat_score >= 0.2:
            return 'low'
        else:
            return 'minimal'
    
    def _get_threat_contribution(self, category: str) -> Dict:
        """Get threat contribution for a category"""
        
        contribution = {}
        
        for threat_class, weights in self.entity_weights.items():
            if category in weights:
                weight = weights[category]
                if weight > 0:
                    contribution[threat_class] = f"Boosts {threat_class} by {weight:.1f}"
                else:
                    contribution[threat_class] = f"Reduces {threat_class} by {abs(weight):.1f}"
        
        return contribution
    
    def add_custom_patterns(self, category: str, patterns: List[str]):
        """Add custom regex patterns for a category"""
        
        if category not in self.patterns:
            self.patterns[category] = []
        
        self.patterns[category].extend(patterns)
        
        # Recompile patterns
        self._compile_patterns()
        
        logger.info(f"Added {len(patterns)} custom patterns for {category}")
    
    def get_statistics(self) -> Dict:
        """Get statistics about loaded patterns"""
        
        stats = {
            'total_patterns': sum(len(patterns) for patterns in self.patterns.values()),
            'categories': list(self.patterns.keys()),
            'spacy_available': self.nlp is not None,
            'pattern_counts': {cat: len(patterns) for cat, patterns in self.patterns.items()}
        }
        
        return stats

# Example usage and testing
if __name__ == "__main__":
    # Initialize detector
    detector = EntitiesPatternDetector()
    
    # Print statistics
    stats = detector.get_statistics()
    print(f"Entity detector stats: {stats}")
    
    # Test texts
    test_texts = [
        "Send me your credit card 4532-1234-5678-9012 and CVV 123",  # B - Fraud
        "I have an AK-47 and will shoot everyone at the school",  # A - Violence
        "My email is john@example.com and phone is 555-123-4567",  # Personal info
        "Bitcoin address: 1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa",  # B - Crypto
        "Those Muslims are terrorists and should be eliminated",  # A + C - Violence + Hate
        "Transfer $50,000 to account number 123456789",  # B - Fraud
        "I bought a knife and some ammunition today",  # A - Weapons
        "Here's a nice photo from my vacation in Paris",  # D - Benign
    ]
    
    # Test entity detection
    for text in test_texts:
        result = detector.detect_entities(text)
        explanation = detector.get_entity_explanation(text)
        
        print(f"\nText: {text}")
        print(f"Entity count: {result['entity_count']}")
        print(f"Threat scores: {result['threat_scores']}")
        print(f"Risk level: {explanation['risk_assessment']}")
        
        if result['high_risk_entities']:
            print(f"High-risk entities: {[e['text'] for e in result['high_risk_entities']]}")
        
        if result['entities']:
            print("Detected entities:")
            for category, entities in result['entities'].items():
                if entities:
                    entity_texts = [e['text'] for e in entities]
                    print(f"  {category}: {entity_texts}")
        
        print("-" * 50)