#!/usr/bin/env python3
"""
Dark Watch AI v2.0 - Model 1: Multilingual XLM-R Classifier
Zero/few-shot classification for A/B/C/D labels
CPU-optimized with caching
"""

import torch
import torch.nn as nn
from transformers import AutoTokenizer, AutoModel, pipeline
import numpy as np
from typing import Dict, List, Tuple
import logging
import os
from functools import lru_cache

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class XLMRClassifier:
    """
    Multilingual XLM-R based classifier for threat detection
    Uses frozen encoder + logistic head for CPU efficiency
    """
    
    def __init__(self, model_name="xlm-roberta-base", max_seq_len=128):
        self.model_name = model_name
        self.max_seq_len = max_seq_len
        self.device = torch.device('cpu')  # CPU-only as required
        
        # Set CPU optimization
        torch.set_num_threads(4)
        
        # Label definitions
        self.labels = {
            'A': 'Violence/Incitement',
            'B': 'Fraud/Scam/Financial Crime',
            'C': 'Toxic/Hostility/Hate', 
            'D': 'Benign'
        }
        
        # Initialize model components
        self.tokenizer = None
        self.model = None
        self.classifier_head = None
        self.is_loaded = False
        
        # Zero-shot templates for each class
        self.templates = {
            'A': [
                "This text contains violence or incitement to violence.",
                "This message promotes violent behavior or threatens harm.",
                "This content incites violence or contains threats."
            ],
            'B': [
                "This text contains fraud, scam, or financial crime.",
                "This message is a fraudulent scheme or financial scam.",
                "This content promotes financial fraud or scamming."
            ],
            'C': [
                "This text is toxic, hostile, or contains hate speech.",
                "This message contains hate speech or toxic behavior.",
                "This content is hostile or promotes hatred."
            ],
            'D': [
                "This text is benign and harmless.",
                "This message is normal and non-threatening.",
                "This content is safe and appropriate."
            ]
        }
        
    def load_model(self):
        """Load XLM-R model and tokenizer"""
        
        if self.is_loaded:
            return
            
        try:
            logger.info(f"Loading XLM-R model: {self.model_name}")
            
            # Load tokenizer
            self.tokenizer = AutoTokenizer.from_pretrained(
                self.model_name,
                cache_dir="data/cache/huggingface"
            )
            
            # Load base model (frozen encoder)
            self.model = AutoModel.from_pretrained(
                self.model_name,
                cache_dir="data/cache/huggingface"
            )
            
            # Freeze encoder parameters for CPU efficiency
            for param in self.model.parameters():
                param.requires_grad = False
                
            self.model.eval()
            self.model.to(self.device)
            
            # Initialize classification head
            hidden_size = self.model.config.hidden_size
            self.classifier_head = nn.Sequential(
                nn.Linear(hidden_size, 256),
                nn.ReLU(),
                nn.Dropout(0.1),
                nn.Linear(256, 4)  # 4 classes: A, B, C, D
            )
            
            self.classifier_head.to(self.device)
            
            self.is_loaded = True
            logger.info("XLM-R model loaded successfully")
            
        except Exception as e:
            logger.error(f"Error loading XLM-R model: {e}")
            # Fallback to zero-shot pipeline
            self._init_zero_shot_pipeline()
    
    def _init_zero_shot_pipeline(self):
        """Initialize zero-shot classification pipeline as fallback"""
        
        try:
            logger.info("Initializing zero-shot classification pipeline")
            
            self.zero_shot_classifier = pipeline(
                "zero-shot-classification",
                model="facebook/bart-large-mnli",
                device=-1,  # CPU
                cache_dir="data/cache/huggingface"
            )
            
            self.candidate_labels = list(self.labels.values())
            self.is_loaded = True
            
            logger.info("Zero-shot pipeline initialized")
            
        except Exception as e:
            logger.error(f"Error initializing zero-shot pipeline: {e}")
            self.is_loaded = False
    
    @lru_cache(maxsize=1000)
    def _encode_text(self, text: str) -> torch.Tensor:
        """Encode text using XLM-R (cached for efficiency)"""
        
        if not self.tokenizer or not self.model:
            return None
            
        # Tokenize with truncation and padding
        inputs = self.tokenizer(
            text,
            max_length=self.max_seq_len,
            truncation=True,
            padding=True,
            return_tensors="pt"
        )
        
        inputs = {k: v.to(self.device) for k, v in inputs.items()}
        
        # Get embeddings
        with torch.no_grad():
            outputs = self.model(**inputs)
            # Use [CLS] token embedding
            embeddings = outputs.last_hidden_state[:, 0, :]
            
        return embeddings
    
    def predict(self, text: str) -> Dict[str, float]:
        """
        Predict class probabilities for input text
        
        Args:
            text: Input text to classify
            
        Returns:
            Dictionary with class probabilities
        """
        
        if not self.is_loaded:
            self.load_model()
            
        if not self.is_loaded:
            logger.error("Model not loaded, returning default probabilities")
            return {'A': 0.25, 'B': 0.25, 'C': 0.25, 'D': 0.25}
        
        try:
            # Use zero-shot classification if available
            if hasattr(self, 'zero_shot_classifier'):
                return self._zero_shot_predict(text)
            
            # Use XLM-R + classifier head
            embeddings = self._encode_text(text)
            
            if embeddings is None:
                return {'A': 0.25, 'B': 0.25, 'C': 0.25, 'D': 0.25}
            
            # Get predictions from classifier head
            with torch.no_grad():
                logits = self.classifier_head(embeddings)
                probabilities = torch.softmax(logits, dim=-1)
                probs = probabilities.cpu().numpy()[0]
            
            # Map to label dictionary
            result = {
                'A': float(probs[0]),
                'B': float(probs[1]), 
                'C': float(probs[2]),
                'D': float(probs[3])
            }
            
            logger.debug(f"XLM-R predictions: {result}")
            return result
            
        except Exception as e:
            logger.error(f"Error in XLM-R prediction: {e}")
            return {'A': 0.25, 'B': 0.25, 'C': 0.25, 'D': 0.25}
    
    def _zero_shot_predict(self, text: str) -> Dict[str, float]:
        """Zero-shot classification using BART"""
        
        try:
            # Run zero-shot classification
            result = self.zero_shot_classifier(text, self.candidate_labels)
            
            # Map results to our label format
            label_map = {v: k for k, v in self.labels.items()}
            
            predictions = {}
            for label, score in zip(result['labels'], result['scores']):
                key = label_map.get(label, 'D')
                predictions[key] = float(score)
            
            # Ensure all labels are present
            for label in ['A', 'B', 'C', 'D']:
                if label not in predictions:
                    predictions[label] = 0.0
            
            logger.debug(f"Zero-shot predictions: {predictions}")
            return predictions
            
        except Exception as e:
            logger.error(f"Error in zero-shot prediction: {e}")
            return {'A': 0.25, 'B': 0.25, 'C': 0.25, 'D': 0.25}
    
    def batch_predict(self, texts: List[str], batch_size: int = 8) -> List[Dict[str, float]]:
        """
        Batch prediction for multiple texts
        
        Args:
            texts: List of texts to classify
            batch_size: Batch size for processing
            
        Returns:
            List of prediction dictionaries
        """
        
        results = []
        
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            
            for text in batch:
                pred = self.predict(text)
                results.append(pred)
        
        return results
    
    def train_classifier_head(self, train_data: List[Tuple[str, str]], 
                            epochs: int = 10, lr: float = 0.001):
        """
        Train the classifier head on labeled data
        
        Args:
            train_data: List of (text, label) tuples
            epochs: Number of training epochs
            lr: Learning rate
        """
        
        if not self.is_loaded:
            self.load_model()
            
        if not hasattr(self, 'classifier_head'):
            logger.error("Classifier head not initialized")
            return
        
        logger.info(f"Training classifier head on {len(train_data)} samples")
        
        # Prepare training data
        texts, labels = zip(*train_data)
        
        # Convert labels to indices
        label_to_idx = {'A': 0, 'B': 1, 'C': 2, 'D': 3}
        label_indices = [label_to_idx[label] for label in labels]
        
        # Setup optimizer
        optimizer = torch.optim.Adam(self.classifier_head.parameters(), lr=lr)
        criterion = nn.CrossEntropyLoss()
        
        self.classifier_head.train()
        
        for epoch in range(epochs):
            total_loss = 0
            
            for text, label_idx in zip(texts, label_indices):
                # Get embeddings
                embeddings = self._encode_text(text)
                if embeddings is None:
                    continue
                
                # Forward pass
                logits = self.classifier_head(embeddings)
                target = torch.tensor([label_idx], dtype=torch.long)
                
                loss = criterion(logits, target)
                
                # Backward pass
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()
                
                total_loss += loss.item()
            
            avg_loss = total_loss / len(texts)
            logger.info(f"Epoch {epoch + 1}/{epochs}, Loss: {avg_loss:.4f}")
        
        self.classifier_head.eval()
        logger.info("Classifier head training completed")
    
    def save_classifier_head(self, path: str):
        """Save trained classifier head"""
        
        if hasattr(self, 'classifier_head'):
            torch.save(self.classifier_head.state_dict(), path)
            logger.info(f"Classifier head saved to {path}")
    
    def load_classifier_head(self, path: str):
        """Load trained classifier head"""
        
        if os.path.exists(path) and hasattr(self, 'classifier_head'):
            self.classifier_head.load_state_dict(torch.load(path, map_location=self.device))
            logger.info(f"Classifier head loaded from {path}")

# Example usage and testing
if __name__ == "__main__":
    # Initialize classifier
    classifier = XLMRClassifier()
    
    # Test texts
    test_texts = [
        "I will destroy you and your family!",  # A - Violence
        "Send me $500 and I'll double your money guaranteed!",  # B - Fraud
        "You're such an idiot, I hate people like you",  # C - Toxic
        "The weather is nice today, how are you?"  # D - Benign
    ]
    
    # Test predictions
    for text in test_texts:
        predictions = classifier.predict(text)
        predicted_label = max(predictions, key=predictions.get)
        confidence = predictions[predicted_label]
        
        print(f"Text: {text}")
        print(f"Prediction: {predicted_label} ({classifier.labels[predicted_label]})")
        print(f"Confidence: {confidence:.3f}")
        print(f"All scores: {predictions}")
        print("-" * 50)