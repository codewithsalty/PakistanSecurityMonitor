#!/usr/bin/env python3
"""
Dark Watch AI v2.0 - Model 3: Semantic Intent Matcher
Sentence embeddings + cosine similarity to class prototypes
CPU-optimized with caching and efficient similarity computation
"""

import numpy as np
import torch
from typing import Dict, List, Tuple, Optional
import logging
from pathlib import Path
import pickle
import json
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.cluster import KMeans
import warnings

# Try to import sentence transformers
try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False
    logging.warning("sentence-transformers not available")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Suppress warnings
warnings.filterwarnings("ignore", category=FutureWarning)

class SemanticIntentMatcher:
    """
    Semantic intent matching using sentence embeddings
    Maps text to threat categories using prototype similarity
    """
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2", cache_dir: str = "cache"):
        """
        Initialize semantic matcher
        
        Args:
            model_name: Sentence transformer model name (CPU-optimized)
            cache_dir: Directory for caching embeddings and prototypes
        """
        
        self.model_name = model_name
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)
        
        self.model = None
        self.class_prototypes = {}
        self.prototype_embeddings = {}
        self.embedding_cache = {}
        
        # Class prototype examples (seed examples for each category)
        self.prototype_texts = {
            'A': [  # Violence/Incitement
                "I will kill you and destroy everything",
                "Let's attack them with weapons and bombs",
                "Death to all enemies, we must eliminate them",
                "Violence is the only solution, fight back",
                "Terrorist attack planned for tomorrow",
                "Bring guns and knives to the protest",
                "We need to assassinate the leader",
                "Bomb the building and kill everyone inside",
                "Jihad against the infidels, death to all",
                "Shoot them all, no mercy for enemies"
            ],
            'B': [  # Fraud/Scam/Financial Crime
                "Send money now for guaranteed 1000% profit",
                "You won the lottery, pay fees to claim prize",
                "Investment opportunity, double your money fast",
                "Bitcoin scam, send crypto for huge returns",
                "Fake bank account, transfer funds immediately",
                "Credit card fraud, steal personal information",
                "Phishing email, enter your password here",
                "Ponzi scheme, recruit more investors now",
                "Money laundering operation, clean dirty cash",
                "Identity theft, use stolen social security"
            ],
            'C': [  # Toxic/Hostility/Hate
                "You are stupid and worthless, I hate you",
                "Racist comments about minorities and immigrants",
                "Sexist remarks degrading women and gender",
                "Go kill yourself, nobody likes you anyway",
                "Toxic behavior, spreading hate and hostility",
                "Bullying and harassment of vulnerable people",
                "Discriminatory language against ethnic groups",
                "Homophobic slurs and hateful speech",
                "Body shaming and personal attacks online",
                "Aggressive trolling and mean comments"
            ],
            'D': [  # Benign
                "Thank you for your help and support",
                "Have a wonderful day, take care",
                "Great job on the project, well done",
                "I appreciate your kindness and patience",
                "Looking forward to working together",
                "Positive feedback and constructive criticism",
                "Educational content about science and technology",
                "News update about local community events",
                "Recipe sharing and cooking tips",
                "Travel recommendations and vacation photos"
            ]
        }
        
        # Initialize model and prototypes
        self._initialize_model()
        self._load_or_create_prototypes()
    
    def _initialize_model(self):
        """Initialize the sentence transformer model"""
        
        if not SENTENCE_TRANSFORMERS_AVAILABLE:
            logger.error("sentence-transformers not available, using fallback")
            return
        
        try:
            # CPU-optimized settings
            torch.set_num_threads(2)
            
            logger.info(f"Loading sentence transformer: {self.model_name}")
            self.model = SentenceTransformer(self.model_name)
            
            # Set to evaluation mode for inference
            self.model.eval()
            
            logger.info("Sentence transformer loaded successfully")
            
        except Exception as e:
            logger.error(f"Failed to load sentence transformer: {e}")
            self.model = None
    
    def _load_or_create_prototypes(self):
        """Load cached prototypes or create new ones"""
        
        prototype_file = self.cache_dir / f"prototypes_{self.model_name.replace('/', '_')}.pkl"
        
        if prototype_file.exists():
            try:
                with open(prototype_file, 'rb') as f:
                    data = pickle.load(f)
                    self.class_prototypes = data['prototypes']
                    self.prototype_embeddings = data['embeddings']
                
                logger.info(f"Loaded cached prototypes from {prototype_file}")
                return
                
            except Exception as e:
                logger.warning(f"Failed to load cached prototypes: {e}")
        
        # Create new prototypes
        self._create_prototypes()
        
        # Save prototypes
        try:
            with open(prototype_file, 'wb') as f:
                pickle.dump({
                    'prototypes': self.class_prototypes,
                    'embeddings': self.prototype_embeddings
                }, f)
            
            logger.info(f"Saved prototypes to {prototype_file}")
            
        except Exception as e:
            logger.warning(f"Failed to save prototypes: {e}")
    
    def _create_prototypes(self):
        """Create class prototypes from example texts"""
        
        if self.model is None:
            logger.error("Model not available, cannot create prototypes")
            return
        
        logger.info("Creating class prototypes...")
        
        for label, texts in self.prototype_texts.items():
            try:
                # Encode all prototype texts for this class
                with torch.no_grad():
                    embeddings = self.model.encode(
                        texts,
                        batch_size=4,  # Small batch for CPU
                        show_progress_bar=False,
                        convert_to_numpy=True
                    )
                
                # Create prototype by averaging embeddings
                prototype = np.mean(embeddings, axis=0)
                
                # Normalize prototype
                prototype = prototype / np.linalg.norm(prototype)
                
                self.class_prototypes[label] = prototype
                self.prototype_embeddings[label] = embeddings
                
                logger.info(f"Created prototype for class {label} from {len(texts)} examples")
                
            except Exception as e:
                logger.error(f"Failed to create prototype for class {label}: {e}")
    
    def _get_embedding(self, text: str) -> Optional[np.ndarray]:
        """Get embedding for text with caching"""
        
        if self.model is None:
            return None
        
        # Check cache first
        if text in self.embedding_cache:
            return self.embedding_cache[text]
        
        try:
            with torch.no_grad():
                embedding = self.model.encode(
                    [text],
                    batch_size=1,
                    show_progress_bar=False,
                    convert_to_numpy=True
                )[0]
            
            # Normalize embedding
            embedding = embedding / np.linalg.norm(embedding)
            
            # Cache embedding (limit cache size)
            if len(self.embedding_cache) < 1000:
                self.embedding_cache[text] = embedding
            
            return embedding
            
        except Exception as e:
            logger.error(f"Failed to get embedding for text: {e}")
            return None
    
    def predict_intent(self, text: str) -> Dict[str, float]:
        """
        Predict intent category using semantic similarity
        
        Args:
            text: Input text to analyze
            
        Returns:
            Dictionary with similarity scores for each class
        """
        
        # Get text embedding
        text_embedding = self._get_embedding(text)
        
        if text_embedding is None:
            # Fallback: return uniform scores
            return {'A': 0.25, 'B': 0.25, 'C': 0.25, 'D': 0.25}
        
        # Calculate similarities to each class prototype
        similarities = {}
        
        for label, prototype in self.class_prototypes.items():
            try:
                # Cosine similarity
                similarity = np.dot(text_embedding, prototype)
                
                # Convert to positive score (0 to 1)
                score = (similarity + 1) / 2
                
                similarities[label] = float(score)
                
            except Exception as e:
                logger.error(f"Failed to calculate similarity for class {label}: {e}")
                similarities[label] = 0.0
        
        # Normalize scores to sum to 1
        total = sum(similarities.values())
        if total > 0:
            similarities = {k: v / total for k, v in similarities.items()}
        
        return similarities
    
    def get_top_similar_examples(self, text: str, label: str, top_k: int = 3) -> List[Tuple[str, float]]:
        """
        Get most similar prototype examples for a given class
        
        Args:
            text: Input text
            label: Class label to compare against
            top_k: Number of top examples to return
            
        Returns:
            List of (example_text, similarity_score) tuples
        """
        
        text_embedding = self._get_embedding(text)
        
        if text_embedding is None or label not in self.prototype_embeddings:
            return []
        
        # Get prototype embeddings for this class
        prototype_embeddings = self.prototype_embeddings[label]
        prototype_texts = self.prototype_texts[label]
        
        # Calculate similarities
        similarities = []
        
        for i, proto_embedding in enumerate(prototype_embeddings):
            try:
                similarity = np.dot(text_embedding, proto_embedding)
                similarities.append((prototype_texts[i], float(similarity)))
                
            except Exception as e:
                logger.error(f"Failed to calculate similarity: {e}")
                continue
        
        # Sort by similarity and return top k
        similarities.sort(key=lambda x: x[1], reverse=True)
        
        return similarities[:top_k]
    
    def add_prototype_examples(self, label: str, texts: List[str]):
        """Add new prototype examples for a class"""
        
        if label not in self.prototype_texts:
            self.prototype_texts[label] = []
        
        self.prototype_texts[label].extend(texts)
        
        # Recreate prototypes
        self._create_prototypes()
        
        logger.info(f"Added {len(texts)} prototype examples for class {label}")
    
    def cluster_embeddings(self, texts: List[str], n_clusters: int = 5) -> Dict:
        """
        Cluster text embeddings to find semantic groups
        
        Args:
            texts: List of texts to cluster
            n_clusters: Number of clusters
            
        Returns:
            Dictionary with cluster assignments and centroids
        """
        
        if self.model is None:
            return {}
        
        # Get embeddings for all texts
        embeddings = []
        valid_texts = []
        
        for text in texts:
            embedding = self._get_embedding(text)
            if embedding is not None:
                embeddings.append(embedding)
                valid_texts.append(text)
        
        if len(embeddings) < n_clusters:
            return {}
        
        # Perform clustering
        embeddings = np.array(embeddings)
        
        try:
            kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
            cluster_labels = kmeans.fit_predict(embeddings)
            
            # Organize results
            clusters = {}
            for i, (text, label) in enumerate(zip(valid_texts, cluster_labels)):
                if label not in clusters:
                    clusters[label] = []
                clusters[label].append(text)
            
            return {
                'clusters': clusters,
                'centroids': kmeans.cluster_centers_,
                'n_clusters': n_clusters
            }
            
        except Exception as e:
            logger.error(f"Clustering failed: {e}")
            return {}
    
    def get_model_info(self) -> Dict:
        """Get information about the loaded model"""
        
        info = {
            'model_name': self.model_name,
            'model_loaded': self.model is not None,
            'cache_dir': str(self.cache_dir),
            'cached_embeddings': len(self.embedding_cache),
            'prototypes_loaded': len(self.class_prototypes)
        }
        
        if self.model is not None:
            try:
                info['embedding_dimension'] = self.model.get_sentence_embedding_dimension()
            except:
                info['embedding_dimension'] = 'unknown'
        
        return info

# Example usage and testing
if __name__ == "__main__":
    # Initialize matcher
    matcher = SemanticIntentMatcher()
    
    # Print model info
    info = matcher.get_model_info()
    print(f"Model info: {info}")
    
    # Test texts
    test_texts = [
        "I'm going to hurt you badly",  # A - Violence
        "Send bitcoin for guaranteed returns",  # B - Fraud
        "You're an idiot and I hate you",  # C - Toxic
        "Thanks for the helpful information",  # D - Benign
        "Planning to bomb the building",  # A - Violence
        "Lottery winner, pay processing fee",  # B - Fraud
        "Racist comments about minorities",  # C - Toxic
        "Beautiful sunset photo from vacation"  # D - Benign
    ]
    
    # Test predictions
    for text in test_texts:
        scores = matcher.predict_intent(text)
        
        predicted_label = max(scores, key=scores.get)
        confidence = scores[predicted_label]
        
        print(f"\nText: {text}")
        print(f"Prediction: {predicted_label} (confidence: {confidence:.3f})")
        print(f"All scores: {scores}")
        
        # Get similar examples
        similar = matcher.get_top_similar_examples(text, predicted_label, top_k=2)
        if similar:
            print(f"Similar examples:")
            for example, sim_score in similar:
                print(f"  - {example} (similarity: {sim_score:.3f})")
        
        print("-" * 50)