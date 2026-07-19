#!/usr/bin/env python3
"""
Dark Watch AI v2.0 - Offline Mode Processor
Processes files from data/base/ and data/new/ folders
Runs 6-model hybrid analysis on batch data
"""

import os
import json
import sqlite3
import pandas as pd
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
import logging
from datetime import datetime
import hashlib
import sys

# Add src to path for imports
sys.path.append(os.path.dirname(__file__))

try:
    from fuse.score import HybridFusionScorer
    from models.m1_xlmr_classifier import XLMRClassifier
    from models.m2_rules import RulesBasedDetector as RulesClassifier
    from models.m3_embeddings import SemanticIntentMatcher
    from models.m4_sentiment import SentimentAggressionAnalyzer
    from models.m5_entities import EntitiesPatternDetector
    from models.m6_anomaly import AnomalyDetector
except ImportError as e:
    logging.error(f"Failed to import models: {e}")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class OfflineProcessor:
    """
    Offline mode processor for batch analysis of text files
    Supports multiple file formats: JSON, CSV, TXT
    """
    
    def __init__(self, 
                 base_dir: str = "data/base",
                 new_dir: str = "data/new", 
                 db_path: str = "data/dark_watch.db",
                 batch_size: int = 100):
        """
        Initialize offline processor
        
        Args:
            base_dir: Directory containing baseline/training data
            new_dir: Directory containing new data to analyze
            db_path: Path to SQLite database
            batch_size: Number of texts to process in each batch
        """
        
        self.base_dir = Path(base_dir)
        self.new_dir = Path(new_dir)
        self.db_path = db_path
        self.batch_size = batch_size
        
        # Create directories if they don't exist
        self.base_dir.mkdir(parents=True, exist_ok=True)
        self.new_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize models
        self.models = {}
        self.fusion_scorer = None
        self.models_loaded = False
        
        # Supported file formats
        self.supported_formats = {'.json', '.csv', '.txt', '.jsonl'}
        
        logger.info("OfflineProcessor initialized")
    
    def load_models(self):
        """Load all 6 models and fusion scorer"""
        
        logger.info("Loading models for offline processing...")
        
        try:
            # Initialize models
            self.models = {
                'm1': XLMRClassifier(),
                'm2': RulesClassifier(),
                'm3': SemanticIntentMatcher(),
                'm4': SentimentAggressionAnalyzer(),
                'm5': EntitiesPatternDetector(),
                'm6': AnomalyDetector()
            }
            
            # Initialize fusion scorer
            self.fusion_scorer = HybridFusionScorer()
            
            # Load any pre-trained models or fit on baseline data
            self._fit_models_on_baseline()
            
            self.models_loaded = True
            logger.info("All models loaded successfully")
            
        except Exception as e:
            logger.error(f"Failed to load models: {e}")
            self.models_loaded = False
    
    def _fit_models_on_baseline(self):
        """Fit models on baseline data from data/base/"""
        
        logger.info("Fitting models on baseline data...")
        
        # Load baseline texts
        baseline_texts = self._load_texts_from_directory(self.base_dir)
        
        if baseline_texts:
            logger.info(f"Found {len(baseline_texts)} baseline texts")
            
            # Fit models that require training
            try:
                # Fit anomaly detector
                if 'm6' in self.models:
                    texts_only = [item['text'] for item in baseline_texts]
                    self.models['m6'].fit(texts_only)
                    logger.info("Anomaly detector fitted on baseline data")
                
                # Fit semantic embeddings (create prototypes)
                if 'm3' in self.models:
                    # Group texts by label if available
                    labeled_texts = {}
                    for item in baseline_texts:
                        if 'label' in item:
                            label = item['label']
                            if label not in labeled_texts:
                                labeled_texts[label] = []
                            labeled_texts[label].append(item['text'])
                    
                    # Add prototype examples for each class
                    for label, texts in labeled_texts.items():
                        for text in texts[:5]:  # Use first 5 examples as prototypes
                            self.models['m3'].add_prototype_example(label, text)
                    
                    logger.info("Semantic embeddings fitted with prototypes")
                
            except Exception as e:
                logger.error(f"Error fitting models on baseline: {e}")
        
        else:
            logger.warning("No baseline data found, using default model configurations")
    
    def _load_texts_from_directory(self, directory: Path) -> List[Dict[str, Any]]:
        """Load texts from all supported files in directory"""
        
        texts = []
        
        for file_path in directory.rglob("*"):
            if file_path.is_file() and file_path.suffix.lower() in self.supported_formats:
                try:
                    file_texts = self._load_file(file_path)
                    texts.extend(file_texts)
                    logger.info(f"Loaded {len(file_texts)} texts from {file_path.name}")
                    
                except Exception as e:
                    logger.error(f"Failed to load {file_path}: {e}")
        
        return texts
    
    def _load_file(self, file_path: Path) -> List[Dict[str, Any]]:
        """Load texts from a single file"""
        
        texts = []
        suffix = file_path.suffix.lower()
        
        try:
            if suffix == '.json':
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    
                if isinstance(data, list):
                    for item in data:
                        if isinstance(item, dict):
                            texts.append(self._normalize_item(item, file_path))
                        elif isinstance(item, str):
                            texts.append({'text': item, 'source': str(file_path)})
                elif isinstance(data, dict):
                    texts.append(self._normalize_item(data, file_path))
            
            elif suffix == '.jsonl':
                with open(file_path, 'r', encoding='utf-8') as f:
                    for line in f:
                        if line.strip():
                            item = json.loads(line)
                            texts.append(self._normalize_item(item, file_path))
            
            elif suffix == '.csv':
                df = pd.read_csv(file_path)
                
                # Try to find text column
                text_columns = ['text', 'content', 'message', 'description', 'body']
                text_col = None
                
                for col in text_columns:
                    if col in df.columns:
                        text_col = col
                        break
                
                if text_col is None:
                    # Use first column as text
                    text_col = df.columns[0]
                
                for _, row in df.iterrows():
                    item = {
                        'text': str(row[text_col]),
                        'source': str(file_path)
                    }
                    
                    # Add other columns as metadata
                    for col in df.columns:
                        if col != text_col:
                            item[col] = row[col]
                    
                    texts.append(item)
            
            elif suffix == '.txt':
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read().strip()
                    
                # Split by lines or paragraphs
                if '\n\n' in content:
                    # Split by paragraphs
                    paragraphs = content.split('\n\n')
                    for para in paragraphs:
                        if para.strip():
                            texts.append({'text': para.strip(), 'source': str(file_path)})
                else:
                    # Split by lines
                    lines = content.split('\n')
                    for line in lines:
                        if line.strip():
                            texts.append({'text': line.strip(), 'source': str(file_path)})
        
        except Exception as e:
            logger.error(f"Error loading file {file_path}: {e}")
        
        return texts
    
    def _normalize_item(self, item: Dict[str, Any], file_path: Path) -> Dict[str, Any]:
        """Normalize item format"""
        
        # Try to find text field
        text_fields = ['text', 'content', 'message', 'description', 'body']
        text = None
        
        for field in text_fields:
            if field in item:
                text = str(item[field])
                break
        
        if text is None:
            # Use first string value
            for value in item.values():
                if isinstance(value, str) and len(value) > 10:
                    text = value
                    break
        
        if text is None:
            text = str(item)
        
        normalized = {
            'text': text,
            'source': str(file_path),
            'original_data': item
        }
        
        # Copy relevant fields
        for key in ['label', 'timestamp', 'id', 'user', 'platform']:
            if key in item:
                normalized[key] = item[key]
        
        return normalized
    
    def process_new_data(self) -> Dict[str, Any]:
        """Process all new data files and return results"""
        
        if not self.models_loaded:
            self.load_models()
        
        if not self.models_loaded:
            raise RuntimeError("Models not loaded, cannot process data")
        
        logger.info("Starting offline processing of new data...")
        
        # Load new texts
        new_texts = self._load_texts_from_directory(self.new_dir)
        
        if not new_texts:
            logger.warning("No new data found to process")
            return {'processed_count': 0, 'results': []}
        
        logger.info(f"Processing {len(new_texts)} new texts...")
        
        # Process in batches
        results = []
        processed_count = 0
        
        for i in range(0, len(new_texts), self.batch_size):
            batch = new_texts[i:i + self.batch_size]
            batch_results = self._process_batch(batch)
            results.extend(batch_results)
            processed_count += len(batch)
            
            logger.info(f"Processed batch {i//self.batch_size + 1}: {len(batch)} texts")
        
        # Save results to database
        self._save_results_to_db(results)
        
        # Generate summary
        summary = self._generate_summary(results)
        
        logger.info(f"Offline processing completed: {processed_count} texts processed")
        
        return {
            'processed_count': processed_count,
            'results': results,
            'summary': summary
        }
    
    def _process_batch(self, batch: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Process a batch of texts"""
        
        batch_results = []
        
        for item in batch:
            try:
                result = self._process_single_text(item)
                batch_results.append(result)
                
            except Exception as e:
                logger.error(f"Failed to process text: {e}")
                # Add error result
                batch_results.append({
                    'text': item['text'][:100] + '...',
                    'source': item.get('source', 'unknown'),
                    'risk_label': 'D',
                    'confidence': 0.0,
                    'error': str(e),
                    'timestamp': datetime.now().isoformat()
                })
        
        return batch_results
    
    def _process_single_text(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """Process a single text through all models"""
        
        text = item['text']
        
        # Run all models
        model_outputs = {}
        
        # m1: XLM-R classifier
        try:
            m1_result = self.models['m1'].predict(text)
            model_outputs['m1_xlmr'] = m1_result
        except Exception as e:
            logger.error(f"m1 failed: {e}")
            model_outputs['m1_xlmr'] = {'probabilities': {'A': 0.25, 'B': 0.25, 'C': 0.25, 'D': 0.25}}
        
        # m2: Rules classifier
        try:
            m2_result = self.models['m2'].classify_text(text)
            model_outputs['m2_rules'] = m2_result
        except Exception as e:
            logger.error(f"m2 failed: {e}")
            model_outputs['m2_rules'] = {'class_scores': {'A': 0.0, 'B': 0.0, 'C': 0.0, 'D': 1.0}}
        
        # m3: Semantic embeddings
        try:
            m3_result = self.models['m3'].predict_intent(text)
            model_outputs['m3_embeddings'] = m3_result
        except Exception as e:
            logger.error(f"m3 failed: {e}")
            model_outputs['m3_embeddings'] = {'class_similarities': {'A': 0.25, 'B': 0.25, 'C': 0.25, 'D': 0.25}}
        
        # m4: Sentiment analysis
        try:
            m4_result = self.models['m4'].analyze_sentiment_aggression(text)
            model_outputs['m4_sentiment'] = m4_result
        except Exception as e:
            logger.error(f"m4 failed: {e}")
            model_outputs['m4_sentiment'] = {'modulation_scores': {'A_modulation': 0.0, 'C_modulation': 0.0}}
        
        # m5: Entity detection
        try:
            m5_result = self.models['m5'].detect_threat_entities(text)
            model_outputs['m5_entities'] = m5_result
        except Exception as e:
            logger.error(f"m5 failed: {e}")
            model_outputs['m5_entities'] = {'threat_scores': {'financial_score': 0.0, 'violence_score': 0.0}}
        
        # m6: Anomaly detection
        try:
            m6_result = self.models['m6'].predict_anomaly(text)
            model_outputs['m6_anomaly'] = m6_result
        except Exception as e:
            logger.error(f"m6 failed: {e}")
            model_outputs['m6_anomaly'] = {'anomaly_score': 0.0}
        
        # Fusion - use fuse_scores method instead of predict
        risk_label, confidence, signals = self.fusion_scorer.fuse_scores(model_outputs)
        
        # Create result
        result = {
            'text': text,
            'source': item.get('source', 'unknown'),
            'risk_label': risk_label,
            'confidence': confidence,
            'signals': json.dumps(signals),
            'embed_id': self._generate_embed_id(text),
            'timestamp': datetime.now().isoformat(),
            'model_outputs': model_outputs,
            'fusion_scores': signals.get('fusion_scores', {})
        }
        
        # Add original metadata
        for key in ['label', 'user', 'platform', 'id']:
            if key in item:
                result[f'original_{key}'] = item[key]
        
        return result
    
    def _generate_embed_id(self, text: str) -> str:
        """Generate unique embedding ID for text"""
        
        # Use hash of text for consistent ID
        return hashlib.md5(text.encode('utf-8')).hexdigest()[:16]
    
    def _save_results_to_db(self, results: List[Dict[str, Any]]):
        """Save results to SQLite database"""
        
        logger.info(f"Saving {len(results)} results to database...")
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Create table if not exists
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS threat_analysis (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    text TEXT NOT NULL,
                    source TEXT,
                    risk_label TEXT,
                    confidence REAL,
                    signals TEXT,
                    embed_id TEXT,
                    timestamp TEXT,
                    model_outputs TEXT,
                    fusion_scores TEXT
                )
            ''')
            
            # Insert results
            for result in results:
                cursor.execute('''
                    INSERT INTO threat_analysis 
                    (text, source, risk_label, confidence, signals, embed_id, timestamp, model_outputs, fusion_scores)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    result['text'],
                    result.get('source', 'unknown'),
                    result['risk_label'],
                    result['confidence'],
                    result['signals'],
                    result['embed_id'],
                    result['timestamp'],
                    json.dumps(result.get('model_outputs', {})),
                    json.dumps(result.get('fusion_scores', {}))
                ))
            
            conn.commit()
            conn.close()
            
            logger.info("Results saved to database successfully")
            
        except Exception as e:
            logger.error(f"Failed to save results to database: {e}")
    
    def _generate_summary(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate processing summary"""
        
        total_count = len(results)
        
        # Count by risk label
        label_counts = {'A': 0, 'B': 0, 'C': 0, 'D': 0}
        confidence_sum = 0.0
        high_risk_count = 0
        
        for result in results:
            label = result['risk_label']
            confidence = result['confidence']
            
            label_counts[label] += 1
            confidence_sum += confidence
            
            if label in ['A', 'B', 'C'] and confidence > 0.7:
                high_risk_count += 1
        
        avg_confidence = confidence_sum / max(1, total_count)
        
        summary = {
            'total_processed': total_count,
            'label_distribution': label_counts,
            'high_risk_count': high_risk_count,
            'average_confidence': avg_confidence,
            'processing_timestamp': datetime.now().isoformat(),
            'threat_percentage': (label_counts['A'] + label_counts['B'] + label_counts['C']) / max(1, total_count) * 100
        }
        
        return summary
    
    def generate_report(self, output_path: str = "reports/offline_analysis_report.json"):
        """Generate detailed analysis report"""
        
        # Process data if not already done
        results = self.process_new_data()
        
        # Create detailed report
        report = {
            'metadata': {
                'generated_at': datetime.now().isoformat(),
                'processor_version': '2.0',
                'base_dir': str(self.base_dir),
                'new_dir': str(self.new_dir),
                'models_used': list(self.models.keys()) if self.models_loaded else []
            },
            'summary': results['summary'],
            'detailed_results': results['results'][:100],  # First 100 for report
            'statistics': self._calculate_statistics(results['results'])
        }
        
        # Save report
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Analysis report saved to {output_path}")
        
        return report
    
    def _calculate_statistics(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate detailed statistics"""
        
        if not results:
            return {}
        
        confidences = [r['confidence'] for r in results]
        
        stats = {
            'confidence_stats': {
                'mean': sum(confidences) / len(confidences),
                'min': min(confidences),
                'max': max(confidences),
                'std': pd.Series(confidences).std() if len(confidences) > 1 else 0.0
            },
            'text_length_stats': {
                'mean': sum(len(r['text']) for r in results) / len(results),
                'min': min(len(r['text']) for r in results),
                'max': max(len(r['text']) for r in results)
            },
            'source_distribution': {}
        }
        
        # Source distribution
        sources = {}
        for result in results:
            source = result.get('source', 'unknown')
            sources[source] = sources.get(source, 0) + 1
        
        stats['source_distribution'] = sources
        
        return stats

# CLI interface
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Dark Watch AI v2.0 Offline Processor")
    parser.add_argument("--base-dir", default="data/base", help="Base data directory")
    parser.add_argument("--new-dir", default="data/new", help="New data directory")
    parser.add_argument("--db-path", default="data/dark_watch.db", help="Database path")
    parser.add_argument("--batch-size", type=int, default=100, help="Batch size")
    parser.add_argument("--report", action="store_true", help="Generate detailed report")
    parser.add_argument("--output", default="reports/offline_analysis_report.json", help="Report output path")
    
    args = parser.parse_args()
    
    # Initialize processor
    processor = OfflineProcessor(
        base_dir=args.base_dir,
        new_dir=args.new_dir,
        db_path=args.db_path,
        batch_size=args.batch_size
    )
    
    if args.report:
        # Generate report
        report = processor.generate_report(args.output)
        print(f"Report generated: {args.output}")
        print(f"Processed {report['summary']['total_processed']} texts")
        print(f"High risk: {report['summary']['high_risk_count']}")
        print(f"Threat percentage: {report['summary']['threat_percentage']:.1f}%")
    else:
        # Just process data
        results = processor.process_new_data()
        print(f"Processed {results['processed_count']} texts")
        print(f"Summary: {results['summary']}")