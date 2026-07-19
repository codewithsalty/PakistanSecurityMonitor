#!/usr/bin/env python3
"""
Dark Watch AI v2.0 - Fusion Scoring System
Combines 6 models with weighted scoring for A/B/C/D classification
Target: Precision ≥ 0.80 for classes A/B/C
"""

import numpy as np
import json
from typing import Dict, List, Tuple, Any
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class HybridFusionScorer:
    """
    6-Model Hybrid Fusion System
    
    Models:
    m1: Multilingual classifier (XLM-R) → probs[A,B,C,D]
    m2: Rules/Aho-Corasick → rule hits per class
    m3: Semantic intent matcher → similarity per class  
    m4: Sentiment/aggression → feature to modulate A/C
    m5: Entities/patterns → flags (boost B and some A)
    m6: Anomaly detector → anomaly bonus (never decisive alone)
    """
    
    def __init__(self):
        # Model weights (tuned for precision ≥ 0.80)
        self.weights = {
            'm1_xlmr': 0.35,        # Primary classifier
            'm2_rules': 0.25,       # Rule-based detection
            'm3_embeddings': 0.20,  # Semantic similarity
            'm4_sentiment': 0.10,   # Sentiment modulation
            'm5_entities': 0.10,    # Entity/pattern detection
            'm6_anomaly': 0.05      # Anomaly bonus (never decisive)
        }
        
        # Per-class thresholds (tuned for Precision ≥ 0.80)
        self.thresholds = {
            'A': 0.75,  # Violence/Incitement - high threshold
            'B': 0.70,  # Fraud/Scam/Financial - medium-high threshold  
            'C': 0.65,  # Toxic/Hostility/Hate - medium threshold
            'D': 0.30   # Benign - low threshold (default)
        }
        
        # Confidence calculation parameters
        self.confidence_params = {
            'min_confidence': 0.1,
            'max_confidence': 0.95,
            'agreement_bonus': 0.1,
            'disagreement_penalty': 0.15
        }
        
    def fuse_scores(self, model_outputs: Dict[str, Any]) -> Tuple[str, float, Dict]:
        """
        Fuse outputs from all 6 models into final classification
        
        Args:
            model_outputs: Dictionary containing outputs from all models
            
        Returns:
            Tuple of (predicted_label, confidence, signals)
        """
        
        # Extract model scores
        m1_probs = model_outputs.get('m1_xlmr', {'A': 0, 'B': 0, 'C': 0, 'D': 0})
        m2_rules = model_outputs.get('m2_rules', {'A': 0, 'B': 0, 'C': 0, 'D': 0})
        m3_embeddings = model_outputs.get('m3_embeddings', {'A': 0, 'B': 0, 'C': 0, 'D': 0})
        m4_sentiment = model_outputs.get('m4_sentiment', 0.0)
        m5_entities = model_outputs.get('m5_entities', {'A': 0, 'B': 0, 'C': 0, 'D': 0})
        m6_anomaly = model_outputs.get('m6_anomaly', 0.0)
        
        # Calculate weighted fusion scores for each class
        fusion_scores = {}
        
        for label in ['A', 'B', 'C', 'D']:
            score = 0.0
            
            # m1: XLM-R classifier probabilities
            score += self.weights['m1_xlmr'] * m1_probs.get(label, 0)
            
            # m2: Rule-based hits
            score += self.weights['m2_rules'] * m2_rules.get(label, 0)
            
            # m3: Semantic embeddings similarity
            score += self.weights['m3_embeddings'] * m3_embeddings.get(label, 0)
            
            # m4: Sentiment modulation (affects A and C)
            if label in ['A', 'C']:
                sentiment_boost = max(0, m4_sentiment) * self.weights['m4_sentiment']
                score += sentiment_boost
            
            # m5: Entity/pattern detection
            score += self.weights['m5_entities'] * m5_entities.get(label, 0)
            
            # m6: Anomaly bonus (distributed across A/B/C)
            if label in ['A', 'B', 'C']:
                anomaly_boost = m6_anomaly * self.weights['m6_anomaly'] / 3
                score += anomaly_boost
            
            fusion_scores[label] = score
        
        # Apply class-specific thresholds
        thresholded_scores = {}
        for label, score in fusion_scores.items():
            if score >= self.thresholds[label]:
                thresholded_scores[label] = score
            else:
                thresholded_scores[label] = 0.0
        
        # Determine final prediction
        predicted_label = max(thresholded_scores, key=thresholded_scores.get)
        
        # If no class meets threshold, default to 'D' (Benign)
        if thresholded_scores[predicted_label] == 0.0:
            predicted_label = 'D'
        
        # Calculate confidence
        confidence = self._calculate_confidence(fusion_scores, thresholded_scores, model_outputs)
        
        # Generate signals for explainability
        signals = self._generate_signals(model_outputs, fusion_scores, predicted_label)
        
        logger.info(f"Fusion result: {predicted_label} (confidence: {confidence:.3f})")
        
        return predicted_label, confidence, signals
    
    def _calculate_confidence(self, fusion_scores: Dict, thresholded_scores: Dict, 
                            model_outputs: Dict) -> float:
        """Calculate confidence score based on model agreement and score distribution"""
        
        # Base confidence from winning score
        max_score = max(fusion_scores.values())
        base_confidence = min(max_score, self.confidence_params['max_confidence'])
        
        # Model agreement bonus
        agreement_count = 0
        total_models = 6
        
        # Check if models agree on top prediction
        top_label = max(fusion_scores, key=fusion_scores.get)
        
        # m1 agreement
        m1_probs = model_outputs.get('m1_xlmr', {})
        if m1_probs and max(m1_probs, key=m1_probs.get) == top_label:
            agreement_count += 1
            
        # m2 agreement  
        m2_rules = model_outputs.get('m2_rules', {})
        if m2_rules and max(m2_rules, key=m2_rules.get) == top_label:
            agreement_count += 1
            
        # m3 agreement
        m3_embeddings = model_outputs.get('m3_embeddings', {})
        if m3_embeddings and max(m3_embeddings, key=m3_embeddings.get) == top_label:
            agreement_count += 1
            
        # m4, m5, m6 contribute to agreement if they boost the prediction
        if top_label in ['A', 'C'] and model_outputs.get('m4_sentiment', 0) > 0:
            agreement_count += 0.5
            
        if model_outputs.get('m5_entities', {}).get(top_label, 0) > 0:
            agreement_count += 0.5
            
        if top_label in ['A', 'B', 'C'] and model_outputs.get('m6_anomaly', 0) > 0:
            agreement_count += 0.5
        
        # Agreement ratio
        agreement_ratio = agreement_count / total_models
        
        # Apply agreement bonus/penalty
        if agreement_ratio > 0.6:
            confidence_adjustment = self.confidence_params['agreement_bonus'] * agreement_ratio
        else:
            confidence_adjustment = -self.confidence_params['disagreement_penalty'] * (1 - agreement_ratio)
        
        final_confidence = base_confidence + confidence_adjustment
        
        # Clamp to valid range
        final_confidence = max(self.confidence_params['min_confidence'], 
                             min(self.confidence_params['max_confidence'], final_confidence))
        
        return final_confidence
    
    def _generate_signals(self, model_outputs: Dict, fusion_scores: Dict, 
                         predicted_label: str) -> Dict:
        """Generate explainable signals for the prediction"""
        
        signals = {
            'predicted_label': predicted_label,
            'fusion_scores': fusion_scores,
            'model_scores': {},
            'rule_hits': [],
            'intents': {},
            'entities': [],
            'sentiment': 0.0,
            'anomaly': 0.0,
            'explanation': []
        }
        
        # Extract model-specific signals
        
        # m1: XLM-R probabilities
        m1_probs = model_outputs.get('m1_xlmr', {})
        if m1_probs:
            signals['model_scores']['m1_xlmr'] = m1_probs.get(predicted_label, 0)
            if m1_probs.get(predicted_label, 0) > 0.5:
                signals['explanation'].append(f"Neural classifier confidence: {m1_probs.get(predicted_label, 0):.2f}")
        
        # m2: Rule hits
        m2_rules = model_outputs.get('m2_rules', {})
        rule_hits = model_outputs.get('m2_rule_hits', [])
        if rule_hits:
            signals['rule_hits'] = rule_hits
            signals['explanation'].append(f"Rule matches: {', '.join(rule_hits)}")
        
        # m3: Intent similarities
        m3_embeddings = model_outputs.get('m3_embeddings', {})
        if m3_embeddings:
            signals['intents'] = m3_embeddings
            max_intent = max(m3_embeddings, key=m3_embeddings.get)
            if m3_embeddings[max_intent] > 0.3:
                signals['explanation'].append(f"Semantic similarity to {max_intent}: {m3_embeddings[max_intent]:.2f}")
        
        # m4: Sentiment
        sentiment = model_outputs.get('m4_sentiment', 0.0)
        signals['sentiment'] = sentiment
        if abs(sentiment) > 0.3:
            sentiment_type = "negative" if sentiment < 0 else "positive"
            signals['explanation'].append(f"Strong {sentiment_type} sentiment: {sentiment:.2f}")
        
        # m5: Entities
        entities = model_outputs.get('m5_entities_detected', [])
        if entities:
            signals['entities'] = entities
            signals['explanation'].append(f"Detected entities: {', '.join(entities)}")
        
        # m6: Anomaly
        anomaly = model_outputs.get('m6_anomaly', 0.0)
        signals['anomaly'] = anomaly
        if anomaly > 0.5:
            signals['explanation'].append(f"Anomaly detected: {anomaly:.2f}")
        
        # Add threshold information
        threshold_met = fusion_scores.get(predicted_label, 0) >= self.thresholds.get(predicted_label, 0)
        signals['threshold_met'] = threshold_met
        signals['threshold_value'] = self.thresholds.get(predicted_label, 0)
        
        if not threshold_met and predicted_label != 'D':
            signals['explanation'].append(f"Below threshold ({self.thresholds.get(predicted_label, 0):.2f}), classified as Benign")
        
        return signals
    
    def update_thresholds(self, validation_results: Dict):
        """Update thresholds based on validation performance"""
        
        for label in ['A', 'B', 'C']:
            precision = validation_results.get(f'precision_{label}', 0.0)
            
            if precision < 0.80:
                # Increase threshold to improve precision
                self.thresholds[label] = min(0.95, self.thresholds[label] + 0.05)
                logger.info(f"Increased threshold for {label} to {self.thresholds[label]:.2f}")
            elif precision > 0.90:
                # Slightly decrease threshold to improve recall
                self.thresholds[label] = max(0.50, self.thresholds[label] - 0.02)
                logger.info(f"Decreased threshold for {label} to {self.thresholds[label]:.2f}")
    
    def get_model_info(self) -> Dict:
        """Return information about the fusion system"""
        
        return {
            'model_type': '6-Model Hybrid Fusion',
            'weights': self.weights,
            'thresholds': self.thresholds,
            'target_precision': 0.80,
            'labels': {
                'A': 'Violence/Incitement',
                'B': 'Fraud/Scam/Financial Crime', 
                'C': 'Toxic/Hostility/Hate',
                'D': 'Benign'
            }
        }

# Example usage and testing
if __name__ == "__main__":
    # Initialize fusion scorer
    scorer = HybridFusionScorer()
    
    # Example model outputs
    sample_outputs = {
        'm1_xlmr': {'A': 0.8, 'B': 0.1, 'C': 0.05, 'D': 0.05},
        'm2_rules': {'A': 1.0, 'B': 0.0, 'C': 0.0, 'D': 0.0},
        'm2_rule_hits': ['violence_keyword', 'threat_pattern'],
        'm3_embeddings': {'A': 0.7, 'B': 0.1, 'C': 0.1, 'D': 0.1},
        'm4_sentiment': -0.8,  # Negative sentiment
        'm5_entities': {'A': 0.5, 'B': 0.0, 'C': 0.0, 'D': 0.0},
        'm5_entities_detected': ['weapon', 'threat'],
        'm6_anomaly': 0.6
    }
    
    # Test fusion
    label, confidence, signals = scorer.fuse_scores(sample_outputs)
    
    print(f"Prediction: {label}")
    print(f"Confidence: {confidence:.3f}")
    print(f"Signals: {json.dumps(signals, indent=2)}")
    
    # Print model info
    print(f"\nModel Info: {json.dumps(scorer.get_model_info(), indent=2)}")