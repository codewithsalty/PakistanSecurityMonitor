#!/usr/bin/env python3
"""
Dark Watch AI v2.0 - Model 6: Anomaly Detector
IsolationForest/One-class SVM on simple text features
Provides anomaly bonus (never decisive alone)
"""

import numpy as np
import re
import string
from typing import Dict, List, Tuple, Optional, Union
import logging
from pathlib import Path
import pickle
import json
from collections import Counter
import warnings

# Try to import sklearn
try:
    from sklearn.ensemble import IsolationForest
    from sklearn.svm import OneClassSVM
    from sklearn.preprocessing import StandardScaler
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.decomposition import PCA
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    logging.warning("scikit-learn not available, using statistical fallback")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Suppress warnings
warnings.filterwarnings("ignore", category=FutureWarning)

class AnomalyDetector:
    """
    Anomaly detection for threat text classification
    Uses multiple approaches to detect unusual patterns
    """
    
    def __init__(self, cache_dir: str = "cache", contamination: float = 0.1):
        """
        Initialize anomaly detector
        
        Args:
            cache_dir: Directory for caching models and scalers
            contamination: Expected proportion of anomalies (0.1 = 10%)
        """
        
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)
        
        self.contamination = contamination
        self.models = {}
        self.scalers = {}
        self.is_fitted = False
        
        # Feature extractors
        self.tfidf_vectorizer = None
        self.pca = None
        
        # Statistical baselines for fallback
        self.baseline_stats = {}
        
        # Initialize models if sklearn available
        if SKLEARN_AVAILABLE:
            self._initialize_models()
    
    def _initialize_models(self):
        """Initialize anomaly detection models"""
        
        logger.info("Initializing anomaly detection models")
        
        # Isolation Forest - good for high-dimensional data
        self.models['isolation_forest'] = IsolationForest(
            contamination=self.contamination,
            random_state=42,
            n_estimators=100,
            max_samples='auto',
            n_jobs=1  # CPU-only
        )
        
        # One-Class SVM - good for complex boundaries
        self.models['one_class_svm'] = OneClassSVM(
            kernel='rbf',
            gamma='scale',
            nu=self.contamination
        )
        
        # Standard scaler for feature normalization
        self.scalers['standard'] = StandardScaler()
        
        # TF-IDF vectorizer for text features
        self.tfidf_vectorizer = TfidfVectorizer(
            max_features=1000,
            stop_words='english',
            ngram_range=(1, 2),
            max_df=0.95,
            min_df=2
        )
        
        # PCA for dimensionality reduction
        self.pca = PCA(n_components=50, random_state=42)
        
        logger.info("Anomaly detection models initialized")
    
    def extract_features(self, texts: List[str]) -> np.ndarray:
        """
        Extract features from texts for anomaly detection
        
        Args:
            texts: List of texts to extract features from
            
        Returns:
            Feature matrix
        """
        
        features_list = []
        
        for text in texts:
            # Extract various text features
            text_features = self._extract_text_features(text)
            features_list.append(text_features)
        
        # Convert to numpy array
        features = np.array(features_list)
        
        # Add TF-IDF features if sklearn available
        if SKLEARN_AVAILABLE and self.tfidf_vectorizer is not None:
            tfidf_features = self._extract_tfidf_features(texts)
            if tfidf_features is not None:
                features = np.hstack([features, tfidf_features])
        
        return features
    
    def _extract_text_features(self, text: str) -> List[float]:
        """Extract simple statistical features from text"""
        
        # Basic text statistics
        text_length = len(text)
        word_count = len(text.split())
        char_count = len(text)
        
        # Character-level features
        uppercase_ratio = sum(1 for c in text if c.isupper()) / max(1, char_count)
        lowercase_ratio = sum(1 for c in text if c.islower()) / max(1, char_count)
        digit_ratio = sum(1 for c in text if c.isdigit()) / max(1, char_count)
        punct_ratio = sum(1 for c in text if c in string.punctuation) / max(1, char_count)
        space_ratio = sum(1 for c in text if c.isspace()) / max(1, char_count)
        
        # Word-level features
        avg_word_length = np.mean([len(word) for word in text.split()]) if word_count > 0 else 0
        unique_word_ratio = len(set(text.lower().split())) / max(1, word_count)
        
        # Punctuation patterns
        exclamation_count = text.count('!')
        question_count = text.count('?')
        period_count = text.count('.')
        comma_count = text.count(',')
        
        # Special character patterns
        at_symbol_count = text.count('@')
        hash_count = text.count('#')
        dollar_count = text.count('$')
        percent_count = text.count('%')
        
        # Repetition patterns
        repeated_chars = self._count_repeated_chars(text)
        repeated_words = self._count_repeated_words(text)
        
        # Entropy (randomness measure)
        entropy = self._calculate_entropy(text)
        
        # Language patterns
        non_ascii_ratio = sum(1 for c in text if ord(c) > 127) / max(1, char_count)
        
        # Sentence patterns
        sentence_count = max(1, len(re.split(r'[.!?]+', text)))
        avg_sentence_length = word_count / sentence_count
        
        # URL/email patterns
        url_count = len(re.findall(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', text))
        email_count = len(re.findall(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', text))
        
        # Number patterns
        number_count = len(re.findall(r'\b\d+\b', text))
        large_number_count = len(re.findall(r'\b\d{4,}\b', text))
        
        # Compile all features
        features = [
            text_length, word_count, char_count,
            uppercase_ratio, lowercase_ratio, digit_ratio, punct_ratio, space_ratio,
            avg_word_length, unique_word_ratio,
            exclamation_count, question_count, period_count, comma_count,
            at_symbol_count, hash_count, dollar_count, percent_count,
            repeated_chars, repeated_words,
            entropy,
            non_ascii_ratio,
            sentence_count, avg_sentence_length,
            url_count, email_count,
            number_count, large_number_count
        ]
        
        return features
    
    def _extract_tfidf_features(self, texts: List[str]) -> Optional[np.ndarray]:
        """Extract TF-IDF features from texts"""
        
        if not SKLEARN_AVAILABLE:
            return None
        
        try:
            if not hasattr(self.tfidf_vectorizer, 'vocabulary_') or self.tfidf_vectorizer.vocabulary_ is None:
                # Fit vectorizer if not already fitted
                tfidf_matrix = self.tfidf_vectorizer.fit_transform(texts)
            else:
                # Transform using existing vocabulary
                tfidf_matrix = self.tfidf_vectorizer.transform(texts)
            
            # Apply PCA for dimensionality reduction
            if not hasattr(self.pca, 'components_') or self.pca.components_ is None:
                # Fit PCA if not already fitted
                tfidf_features = self.pca.fit_transform(tfidf_matrix.toarray())
            else:
                # Transform using existing PCA
                tfidf_features = self.pca.transform(tfidf_matrix.toarray())
            
            return tfidf_features
            
        except Exception as e:
            logger.error(f"TF-IDF feature extraction failed: {e}")
            return None
    
    def _count_repeated_chars(self, text: str) -> int:
        """Count repeated character sequences"""
        
        repeated_count = 0
        i = 0
        while i < len(text) - 1:
            if text[i] == text[i + 1]:
                count = 1
                j = i + 1
                while j < len(text) and text[j] == text[i]:
                    count += 1
                    j += 1
                if count >= 3:  # 3 or more repeated chars
                    repeated_count += 1
                i = j
            else:
                i += 1
        
        return repeated_count
    
    def _count_repeated_words(self, text: str) -> int:
        """Count repeated word sequences"""
        
        words = text.lower().split()
        word_counts = Counter(words)
        
        # Count words that appear more than twice
        repeated_count = sum(1 for count in word_counts.values() if count > 2)
        
        return repeated_count
    
    def _calculate_entropy(self, text: str) -> float:
        """Calculate Shannon entropy of text"""
        
        if not text:
            return 0.0
        
        # Count character frequencies
        char_counts = Counter(text.lower())
        text_length = len(text)
        
        # Calculate entropy
        entropy = 0.0
        for count in char_counts.values():
            probability = count / text_length
            if probability > 0:
                entropy -= probability * np.log2(probability)
        
        return entropy
    
    def fit(self, texts: List[str], labels: Optional[List[str]] = None):
        """
        Fit anomaly detection models on training data
        
        Args:
            texts: Training texts
            labels: Optional labels (not used for unsupervised learning)
        """
        
        logger.info(f"Fitting anomaly detection models on {len(texts)} texts")
        
        # Extract features
        features = self.extract_features(texts)
        
        if SKLEARN_AVAILABLE and features.shape[0] > 0:
            # Scale features
            features_scaled = self.scalers['standard'].fit_transform(features)
            
            # Fit models
            for name, model in self.models.items():
                try:
                    logger.info(f"Fitting {name}")
                    model.fit(features_scaled)
                    logger.info(f"{name} fitted successfully")
                    
                except Exception as e:
                    logger.error(f"Failed to fit {name}: {e}")
        
        # Calculate baseline statistics for fallback
        self._calculate_baseline_stats(texts)
        
        self.is_fitted = True
        logger.info("Anomaly detection models fitted")
    
    def _calculate_baseline_stats(self, texts: List[str]):
        """Calculate baseline statistics for statistical fallback"""
        
        # Extract features for all texts
        all_features = []
        for text in texts:
            features = self._extract_text_features(text)
            all_features.append(features)
        
        if all_features:
            features_array = np.array(all_features)
            
            # Calculate mean and std for each feature
            self.baseline_stats = {
                'mean': np.mean(features_array, axis=0),
                'std': np.std(features_array, axis=0),
                'min': np.min(features_array, axis=0),
                'max': np.max(features_array, axis=0)
            }
    
    def predict_anomaly(self, text: str) -> Dict[str, float]:
        """
        Predict anomaly score for a single text
        
        Args:
            text: Input text to analyze
            
        Returns:
            Dictionary with anomaly scores and features
        """
        
        if not self.is_fitted:
            logger.warning("Models not fitted, using statistical fallback")
            return self._statistical_anomaly_score(text)
        
        # Extract features
        features = self.extract_features([text])
        
        if SKLEARN_AVAILABLE and features.shape[0] > 0:
            return self._sklearn_anomaly_score(features[0], text)
        else:
            return self._statistical_anomaly_score(text)
    
    def _sklearn_anomaly_score(self, features: np.ndarray, text: str) -> Dict[str, float]:
        """Calculate anomaly score using sklearn models"""
        
        # Scale features
        features_scaled = self.scalers['standard'].transform([features])
        
        anomaly_scores = {}
        
        for name, model in self.models.items():
            try:
                # Get anomaly score
                score = model.decision_function(features_scaled)[0]
                
                # Convert to 0-1 range (higher = more anomalous)
                if name == 'isolation_forest':
                    # Isolation forest: negative scores are anomalies
                    normalized_score = max(0, -score / 2)  # Rough normalization
                else:  # one_class_svm
                    # One-class SVM: negative scores are anomalies
                    normalized_score = max(0, -score)
                
                # Cap at 1.0
                anomaly_scores[name] = min(1.0, normalized_score)
                
            except Exception as e:
                logger.error(f"Anomaly prediction failed for {name}: {e}")
                anomaly_scores[name] = 0.0
        
        # Calculate ensemble score
        if anomaly_scores:
            ensemble_score = np.mean(list(anomaly_scores.values()))
        else:
            ensemble_score = 0.0
        
        # Add statistical features
        text_features = self._extract_text_features(text)
        
        return {
            'anomaly_score': ensemble_score,
            'isolation_forest_score': anomaly_scores.get('isolation_forest', 0.0),
            'one_class_svm_score': anomaly_scores.get('one_class_svm', 0.0),
            'feature_count': len(text_features),
            'text_length': len(text),
            'entropy': text_features[-9] if len(text_features) > 9 else 0.0  # Entropy feature
        }
    
    def _statistical_anomaly_score(self, text: str) -> Dict[str, float]:
        """Calculate anomaly score using statistical methods (fallback)"""
        
        features = self._extract_text_features(text)
        
        if not self.baseline_stats:
            # No baseline, return neutral score
            return {
                'anomaly_score': 0.5,
                'statistical_score': 0.5,
                'feature_count': len(features),
                'text_length': len(text),
                'entropy': features[-9] if len(features) > 9 else 0.0
            }
        
        # Calculate z-scores for each feature
        mean = self.baseline_stats['mean']
        std = self.baseline_stats['std']
        
        z_scores = []
        for i, feature_val in enumerate(features):
            if std[i] > 0:
                z_score = abs((feature_val - mean[i]) / std[i])
                z_scores.append(z_score)
        
        if z_scores:
            # Anomaly score based on average z-score
            avg_z_score = np.mean(z_scores)
            max_z_score = np.max(z_scores)
            
            # Convert to 0-1 range
            anomaly_score = min(1.0, avg_z_score / 3.0)  # 3-sigma rule
            
        else:
            anomaly_score = 0.0
        
        return {
            'anomaly_score': anomaly_score,
            'statistical_score': anomaly_score,
            'avg_z_score': np.mean(z_scores) if z_scores else 0.0,
            'max_z_score': np.max(z_scores) if z_scores else 0.0,
            'feature_count': len(features),
            'text_length': len(text),
            'entropy': features[-9] if len(features) > 9 else 0.0
        }
    
    def get_anomaly_explanation(self, text: str) -> Dict:
        """Get detailed explanation of anomaly detection"""
        
        anomaly_result = self.predict_anomaly(text)
        features = self._extract_text_features(text)
        
        # Identify most anomalous features
        anomalous_features = []
        
        if self.baseline_stats:
            mean = self.baseline_stats['mean']
            std = self.baseline_stats['std']
            
            feature_names = [
                'text_length', 'word_count', 'char_count',
                'uppercase_ratio', 'lowercase_ratio', 'digit_ratio', 'punct_ratio', 'space_ratio',
                'avg_word_length', 'unique_word_ratio',
                'exclamation_count', 'question_count', 'period_count', 'comma_count',
                'at_symbol_count', 'hash_count', 'dollar_count', 'percent_count',
                'repeated_chars', 'repeated_words',
                'entropy',
                'non_ascii_ratio',
                'sentence_count', 'avg_sentence_length',
                'url_count', 'email_count',
                'number_count', 'large_number_count'
            ]
            
            for i, (feature_val, feature_name) in enumerate(zip(features, feature_names)):
                if i < len(mean) and std[i] > 0:
                    z_score = abs((feature_val - mean[i]) / std[i])
                    if z_score > 2.0:  # More than 2 standard deviations
                        anomalous_features.append({
                            'feature': feature_name,
                            'value': feature_val,
                            'z_score': z_score,
                            'expected_range': f"{mean[i] - 2*std[i]:.2f} - {mean[i] + 2*std[i]:.2f}"
                        })
        
        return {
            'anomaly_result': anomaly_result,
            'anomalous_features': anomalous_features,
            'risk_level': self._assess_anomaly_risk(anomaly_result['anomaly_score']),
            'explanation': self._generate_explanation(anomaly_result, anomalous_features)
        }
    
    def _assess_anomaly_risk(self, anomaly_score: float) -> str:
        """Assess risk level based on anomaly score"""
        
        if anomaly_score >= 0.8:
            return 'very_high'
        elif anomaly_score >= 0.6:
            return 'high'
        elif anomaly_score >= 0.4:
            return 'medium'
        elif anomaly_score >= 0.2:
            return 'low'
        else:
            return 'minimal'
    
    def _generate_explanation(self, anomaly_result: Dict, anomalous_features: List) -> str:
        """Generate human-readable explanation"""
        
        score = anomaly_result['anomaly_score']
        
        if score < 0.2:
            return "Text appears normal with no significant anomalies detected."
        
        explanation_parts = [f"Anomaly score: {score:.2f}"]
        
        if anomalous_features:
            top_features = sorted(anomalous_features, key=lambda x: x['z_score'], reverse=True)[:3]
            feature_descriptions = []
            
            for feature in top_features:
                feature_descriptions.append(f"{feature['feature']} (z-score: {feature['z_score']:.1f})")
            
            explanation_parts.append(f"Most anomalous features: {', '.join(feature_descriptions)}")
        
        return " ".join(explanation_parts)
    
    def save_models(self, filepath: str):
        """Save fitted models to file"""
        
        if not self.is_fitted:
            logger.warning("Models not fitted, nothing to save")
            return
        
        save_data = {
            'models': self.models if SKLEARN_AVAILABLE else {},
            'scalers': self.scalers if SKLEARN_AVAILABLE else {},
            'baseline_stats': self.baseline_stats,
            'is_fitted': self.is_fitted,
            'contamination': self.contamination
        }
        
        try:
            with open(filepath, 'wb') as f:
                pickle.dump(save_data, f)
            logger.info(f"Models saved to {filepath}")
            
        except Exception as e:
            logger.error(f"Failed to save models: {e}")
    
    def load_models(self, filepath: str):
        """Load fitted models from file"""
        
        try:
            with open(filepath, 'rb') as f:
                save_data = pickle.load(f)
            
            self.models = save_data.get('models', {})
            self.scalers = save_data.get('scalers', {})
            self.baseline_stats = save_data.get('baseline_stats', {})
            self.is_fitted = save_data.get('is_fitted', False)
            self.contamination = save_data.get('contamination', 0.1)
            
            logger.info(f"Models loaded from {filepath}")
            
        except Exception as e:
            logger.error(f"Failed to load models: {e}")

# Example usage and testing
if __name__ == "__main__":
    # Initialize detector
    detector = AnomalyDetector()
    
    # Training texts (mix of normal and anomalous)
    training_texts = [
        "This is a normal message about the weather today.",
        "I enjoyed the movie last night, it was great!",
        "Can you help me with this problem please?",
        "Thank you for your assistance yesterday.",
        "The meeting is scheduled for 3 PM tomorrow.",
        "URGENT!!! SEND MONEY NOW!!! $$$$$",  # Anomalous
        "qwerty123456789!@#$%^&*()",  # Anomalous
        "aaaaaaaaaaaaaaaaaaaaaaaaa",  # Anomalous
        "BUY NOW!!! LIMITED TIME!!! CALL 1-800-SCAM-NOW!!!",  # Anomalous
        "Normal conversation about work and projects.",
    ]
    
    # Fit models
    detector.fit(training_texts)
    
    # Test texts
    test_texts = [
        "Hello, how are you doing today?",  # Normal
        "URGENT!!! SEND $10000 NOW!!! GUARANTEED PROFIT!!!",  # Anomalous
        "xxxxxxxxxxxxxxxxxxxxxxxxx",  # Anomalous (repeated chars)
        "Meeting at 2 PM in conference room A.",  # Normal
        "!@#$%^&*()1234567890qwertyuiop",  # Anomalous (random chars)
        "I love spending time with my family.",  # Normal
    ]
    
    # Test anomaly detection
    for text in test_texts:
        result = detector.predict_anomaly(text)
        explanation = detector.get_anomaly_explanation(text)
        
        print(f"\nText: {text}")
        print(f"Anomaly score: {result['anomaly_score']:.3f}")
        print(f"Risk level: {explanation['risk_level']}")
        print(f"Explanation: {explanation['explanation']}")
        
        if explanation['anomalous_features']:
            print("Top anomalous features:")
            for feature in explanation['anomalous_features'][:3]:
                print(f"  - {feature['feature']}: {feature['value']:.2f} (z-score: {feature['z_score']:.1f})")
        
        print("-" * 50)