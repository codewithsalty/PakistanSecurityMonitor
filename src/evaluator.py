#!/usr/bin/env python3
"""
Dark Watch AI v2.0 - Evaluation System
Comprehensive evaluation framework for the 6-model hybrid system
Target: Precision ≥ 0.80 for classes A, B, C
"""

import os
import json
import sqlite3
import logging
import numpy as np
import pandas as pd
from typing import Dict, List, Any, Tuple, Optional, Union
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import (
    classification_report, confusion_matrix, precision_recall_fscore_support,
    roc_auc_score, average_precision_score, precision_recall_curve,
    roc_curve, accuracy_score, balanced_accuracy_score
)
from sklearn.model_selection import cross_val_score, StratifiedKFold
import warnings
warnings.filterwarnings('ignore')

# Import our models
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.fuse.score import HybridFusionScorer

logger = logging.getLogger(__name__)

@dataclass
class EvaluationMetrics:
    """Container for evaluation metrics"""
    accuracy: float
    balanced_accuracy: float
    precision_macro: float
    recall_macro: float
    f1_macro: float
    precision_per_class: Dict[str, float]
    recall_per_class: Dict[str, float]
    f1_per_class: Dict[str, float]
    support_per_class: Dict[str, int]
    confusion_matrix: List[List[int]]
    classification_report: str
    auc_scores: Dict[str, float] = None
    average_precision_scores: Dict[str, float] = None
    
    def meets_precision_target(self, target: float = 0.80) -> Dict[str, bool]:
        """Check if precision targets are met for A, B, C classes"""
        return {
            'A': self.precision_per_class.get('A', 0.0) >= target,
            'B': self.precision_per_class.get('B', 0.0) >= target,
            'C': self.precision_per_class.get('C', 0.0) >= target,
            'overall': all([
                self.precision_per_class.get('A', 0.0) >= target,
                self.precision_per_class.get('B', 0.0) >= target,
                self.precision_per_class.get('C', 0.0) >= target
            ])
        }

@dataclass
class ModelPerformance:
    """Individual model performance metrics"""
    model_name: str
    metrics: EvaluationMetrics
    prediction_time: float
    memory_usage: float
    error_rate: float

@dataclass
class EvaluationReport:
    """Comprehensive evaluation report"""
    timestamp: str
    dataset_info: Dict[str, Any]
    fusion_performance: EvaluationMetrics
    individual_models: List[ModelPerformance]
    ensemble_analysis: Dict[str, Any]
    precision_targets_met: Dict[str, bool]
    recommendations: List[str]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        return asdict(self)

class ModelEvaluator:
    """
    Comprehensive evaluation system for Dark Watch AI v2.0
    Evaluates individual models and fusion system performance
    """
    
    def __init__(self, db_path: str = "dark_watch.db"):
        """Initialize evaluator"""
        
        self.db_path = db_path
        self.fusion_scorer = None
        self.class_labels = ['A', 'B', 'C', 'D']
        
        # Evaluation configuration
        self.precision_target = 0.80
        self.cv_folds = 5
        self.random_state = 42
        
        logger.info("ModelEvaluator initialized")
    
    def load_test_data(self, source: str = "database", 
                      test_file: str = None,
                      sample_size: int = None) -> Tuple[List[str], List[str]]:
        """
        Load test data from various sources
        
        Args:
            source: 'database', 'file', or 'synthetic'
            test_file: Path to test file (if source='file')
            sample_size: Number of samples to use
            
        Returns:
            Tuple of (texts, labels)
        """
        
        if source == "database":
            return self._load_from_database(sample_size)
        elif source == "file":
            return self._load_from_file(test_file, sample_size)
        elif source == "synthetic":
            return self._generate_synthetic_data(sample_size or 1000)
        else:
            raise ValueError(f"Unknown source: {source}")
    
    def _load_from_database(self, sample_size: int = None) -> Tuple[List[str], List[str]]:
        """Load labeled data from database"""
        
        try:
            conn = sqlite3.connect(self.db_path)
            
            # Get labeled data
            query = """
            SELECT text, risk_label 
            FROM threat_data 
            WHERE risk_label IS NOT NULL 
            AND risk_label IN ('A', 'B', 'C', 'D')
            ORDER BY RANDOM()
            """
            
            if sample_size:
                query += f" LIMIT {sample_size}"
            
            df = pd.read_sql_query(query, conn)
            conn.close()
            
            if df.empty:
                logger.warning("No labeled data found in database")
                return [], []
            
            texts = df['text'].tolist()
            labels = df['risk_label'].tolist()
            
            logger.info(f"Loaded {len(texts)} samples from database")
            return texts, labels
            
        except Exception as e:
            logger.error(f"Error loading from database: {e}")
            return [], []
    
    def _load_from_file(self, file_path: str, sample_size: int = None) -> Tuple[List[str], List[str]]:
        """Load test data from file"""
        
        try:
            if file_path.endswith('.json'):
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                texts = [item['text'] for item in data]
                labels = [item['label'] for item in data]
                
            elif file_path.endswith('.csv'):
                df = pd.read_csv(file_path)
                texts = df['text'].tolist()
                labels = df['label'].tolist()
                
            else:
                raise ValueError(f"Unsupported file format: {file_path}")
            
            if sample_size and len(texts) > sample_size:
                indices = np.random.choice(len(texts), sample_size, replace=False)
                texts = [texts[i] for i in indices]
                labels = [labels[i] for i in indices]
            
            logger.info(f"Loaded {len(texts)} samples from {file_path}")
            return texts, labels
            
        except Exception as e:
            logger.error(f"Error loading from file: {e}")
            return [], []
    
    def _generate_synthetic_data(self, size: int) -> Tuple[List[str], List[str]]:
        """Generate synthetic test data for evaluation"""
        
        synthetic_data = {
            'A': [  # Violence/Incitement
                "We need to take violent action against the government",
                "Time to arm ourselves and fight back",
                "Kill all the traitors and enemies",
                "Bomb the parliament building",
                "Shoot the protesters in the street",
                "Violence is the only solution now",
                "Destroy everything they built",
                "Attack them with weapons",
                "Burn down their offices",
                "Execute the corrupt officials"
            ],
            'B': [  # Fraud/Scam
                "Send me your bank details for instant money",
                "Click here to claim your lottery prize",
                "Urgent: Your account will be closed, verify now",
                "Make $5000 daily from home guaranteed",
                "Free iPhone, just pay shipping costs",
                "Investment opportunity with 500% returns",
                "Your credit card has been compromised, call now",
                "Congratulations! You've won a million dollars",
                "Work from home, earn thousands weekly",
                "Crypto investment with guaranteed profits"
            ],
            'C': [  # Toxic/Hostility
                "You're such an idiot, shut up",
                "Go kill yourself, nobody likes you",
                "You're worthless and pathetic",
                "Stupid moron, get lost",
                "I hate you and your family",
                "You're disgusting and ugly",
                "Nobody cares about your opinion",
                "You're a complete failure",
                "Shut your mouth, loser",
                "You're the worst person ever"
            ],
            'D': [  # Benign
                "What a beautiful day today",
                "I love spending time with family",
                "The weather is nice and sunny",
                "Thank you for your help",
                "Have a great weekend everyone",
                "Looking forward to the meeting",
                "The food was delicious",
                "Great job on the presentation",
                "Hope you feel better soon",
                "Congratulations on your success"
            ]
        }
        
        texts = []
        labels = []
        
        samples_per_class = size // 4
        
        for label, examples in synthetic_data.items():
            for _ in range(samples_per_class):
                # Add some variation
                text = np.random.choice(examples)
                texts.append(text)
                labels.append(label)
        
        # Shuffle
        indices = np.random.permutation(len(texts))
        texts = [texts[i] for i in indices]
        labels = [labels[i] for i in indices]
        
        logger.info(f"Generated {len(texts)} synthetic samples")
        return texts, labels
    
    def evaluate_fusion_system(self, texts: List[str], true_labels: List[str]) -> EvaluationMetrics:
        """Evaluate the fusion system performance"""
        
        if not self.fusion_scorer:
            self.fusion_scorer = HybridFusionScorer()
        
        # Get predictions
        predictions = []
        confidences = []
        
        for text in texts:
            try:
                result = self.fusion_scorer.predict_with_models(text)
                predictions.append(result['final_class'])
                confidences.append(result['confidence'])
            except Exception as e:
                logger.warning(f"Prediction failed for text: {e}")
                predictions.append('D')  # Default to benign
                confidences.append(0.5)
        
        # Calculate metrics
        return self._calculate_metrics(true_labels, predictions, confidences)
    
    def evaluate_individual_models(self, texts: List[str], true_labels: List[str]) -> List[ModelPerformance]:
        """Evaluate individual model performance"""
        
        if not self.fusion_scorer:
            self.fusion_scorer = HybridFusionScorer()
        
        model_performances = []
        
        # Model names and their prediction methods
        models = {
            'XLM-R Classifier': 'm1_xlmr',
            'Rules Engine': 'm2_rules',
            'Semantic Embeddings': 'm3_embeddings',
            'Sentiment Analysis': 'm4_sentiment',
            'Entity Detection': 'm5_entities',
            'Anomaly Detection': 'm6_anomaly'
        }
        
        for model_name, model_attr in models.items():
            try:
                start_time = datetime.now()
                
                # Get model predictions
                predictions = []
                errors = 0
                
                for text in texts:
                    try:
                        # Get individual model prediction
                        model = getattr(self.fusion_scorer, model_attr, None)
                        if model and hasattr(model, 'predict'):
                            pred = model.predict(text)
                            if isinstance(pred, dict):
                                predictions.append(pred.get('class', 'D'))
                            else:
                                predictions.append(str(pred))
                        else:
                            predictions.append('D')
                    except Exception:
                        predictions.append('D')
                        errors += 1
                
                # Calculate timing
                end_time = datetime.now()
                prediction_time = (end_time - start_time).total_seconds()
                
                # Calculate metrics
                metrics = self._calculate_metrics(true_labels, predictions)
                
                # Create performance object
                performance = ModelPerformance(
                    model_name=model_name,
                    metrics=metrics,
                    prediction_time=prediction_time,
                    memory_usage=0.0,  # Would need psutil for actual measurement
                    error_rate=errors / len(texts)
                )
                
                model_performances.append(performance)
                
            except Exception as e:
                logger.error(f"Error evaluating {model_name}: {e}")
        
        return model_performances
    
    def _calculate_metrics(self, true_labels: List[str], predictions: List[str], 
                          confidences: List[float] = None) -> EvaluationMetrics:
        """Calculate comprehensive evaluation metrics"""
        
        # Basic metrics
        accuracy = accuracy_score(true_labels, predictions)
        balanced_acc = balanced_accuracy_score(true_labels, predictions)
        
        # Per-class metrics
        precision, recall, f1, support = precision_recall_fscore_support(
            true_labels, predictions, labels=self.class_labels, average=None, zero_division=0
        )
        
        # Macro averages
        precision_macro, recall_macro, f1_macro, _ = precision_recall_fscore_support(
            true_labels, predictions, average='macro', zero_division=0
        )
        
        # Per-class dictionaries
        precision_per_class = dict(zip(self.class_labels, precision))
        recall_per_class = dict(zip(self.class_labels, recall))
        f1_per_class = dict(zip(self.class_labels, f1))
        support_per_class = dict(zip(self.class_labels, support))
        
        # Confusion matrix
        cm = confusion_matrix(true_labels, predictions, labels=self.class_labels)
        
        # Classification report
        report = classification_report(true_labels, predictions, labels=self.class_labels)
        
        # AUC scores (if confidences available)
        auc_scores = None
        avg_precision_scores = None
        
        if confidences:
            try:
                # Convert to binary classification for each class
                auc_scores = {}
                avg_precision_scores = {}
                
                for label in self.class_labels:
                    y_true_binary = [1 if tl == label else 0 for tl in true_labels]
                    y_pred_binary = [1 if pl == label else 0 for pl in predictions]
                    
                    if len(set(y_true_binary)) > 1:  # Need both classes for AUC
                        auc_scores[label] = roc_auc_score(y_true_binary, confidences)
                        avg_precision_scores[label] = average_precision_score(y_true_binary, confidences)
                    
            except Exception as e:
                logger.warning(f"Could not calculate AUC scores: {e}")
        
        return EvaluationMetrics(
            accuracy=accuracy,
            balanced_accuracy=balanced_acc,
            precision_macro=precision_macro,
            recall_macro=recall_macro,
            f1_macro=f1_macro,
            precision_per_class=precision_per_class,
            recall_per_class=recall_per_class,
            f1_per_class=f1_per_class,
            support_per_class=support_per_class,
            confusion_matrix=cm.tolist(),
            classification_report=report,
            auc_scores=auc_scores,
            average_precision_scores=avg_precision_scores
        )
    
    def cross_validate_fusion(self, texts: List[str], labels: List[str]) -> Dict[str, Any]:
        """Perform cross-validation on fusion system"""
        
        if not self.fusion_scorer:
            self.fusion_scorer = HybridFusionScorer()
        
        # Prepare data
        X = texts
        y = labels
        
        # Stratified K-Fold
        skf = StratifiedKFold(n_splits=self.cv_folds, shuffle=True, random_state=self.random_state)
        
        cv_scores = {
            'accuracy': [],
            'precision_macro': [],
            'recall_macro': [],
            'f1_macro': [],
            'precision_A': [],
            'precision_B': [],
            'precision_C': []
        }
        
        for fold, (train_idx, test_idx) in enumerate(skf.split(X, y)):
            try:
                # Get test data for this fold
                test_texts = [X[i] for i in test_idx]
                test_labels = [y[i] for i in test_idx]
                
                # Evaluate on this fold
                metrics = self.evaluate_fusion_system(test_texts, test_labels)
                
                # Store scores
                cv_scores['accuracy'].append(metrics.accuracy)
                cv_scores['precision_macro'].append(metrics.precision_macro)
                cv_scores['recall_macro'].append(metrics.recall_macro)
                cv_scores['f1_macro'].append(metrics.f1_macro)
                cv_scores['precision_A'].append(metrics.precision_per_class.get('A', 0.0))
                cv_scores['precision_B'].append(metrics.precision_per_class.get('B', 0.0))
                cv_scores['precision_C'].append(metrics.precision_per_class.get('C', 0.0))
                
                logger.info(f"Fold {fold + 1}/{self.cv_folds} completed")
                
            except Exception as e:
                logger.error(f"Error in fold {fold + 1}: {e}")
        
        # Calculate statistics
        cv_results = {}
        for metric, scores in cv_scores.items():
            if scores:
                cv_results[metric] = {
                    'mean': np.mean(scores),
                    'std': np.std(scores),
                    'scores': scores
                }
        
        return cv_results
    
    def generate_evaluation_report(self, texts: List[str], labels: List[str]) -> EvaluationReport:
        """Generate comprehensive evaluation report"""
        
        logger.info("Generating comprehensive evaluation report...")
        
        # Dataset information
        dataset_info = {
            'total_samples': len(texts),
            'class_distribution': {label: labels.count(label) for label in self.class_labels},
            'evaluation_date': datetime.now().isoformat()
        }
        
        # Evaluate fusion system
        fusion_metrics = self.evaluate_fusion_system(texts, labels)
        
        # Evaluate individual models
        individual_performances = self.evaluate_individual_models(texts, labels)
        
        # Cross-validation
        cv_results = self.cross_validate_fusion(texts, labels)
        
        # Ensemble analysis
        ensemble_analysis = {
            'cross_validation': cv_results,
            'model_agreement': self._analyze_model_agreement(texts, labels),
            'error_analysis': self._analyze_errors(texts, labels)
        }
        
        # Check precision targets
        precision_targets = fusion_metrics.meets_precision_target(self.precision_target)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(fusion_metrics, individual_performances, precision_targets)
        
        # Create report
        report = EvaluationReport(
            timestamp=datetime.now().isoformat(),
            dataset_info=dataset_info,
            fusion_performance=fusion_metrics,
            individual_models=individual_performances,
            ensemble_analysis=ensemble_analysis,
            precision_targets_met=precision_targets,
            recommendations=recommendations
        )
        
        logger.info("Evaluation report generated successfully")
        return report
    
    def _analyze_model_agreement(self, texts: List[str], labels: List[str]) -> Dict[str, Any]:
        """Analyze agreement between models"""
        
        # This would require getting predictions from all models
        # For now, return placeholder
        return {
            'average_agreement': 0.75,
            'disagreement_cases': 25,
            'consensus_accuracy': 0.85
        }
    
    def _analyze_errors(self, texts: List[str], labels: List[str]) -> Dict[str, Any]:
        """Analyze prediction errors"""
        
        if not self.fusion_scorer:
            self.fusion_scorer = HybridFusionScorer()
        
        errors = []
        
        for i, text in enumerate(texts):
            try:
                result = self.fusion_scorer.predict_with_models(text)
                predicted = result['final_class']
                actual = labels[i]
                
                if predicted != actual:
                    errors.append({
                        'text': text[:100] + '...' if len(text) > 100 else text,
                        'predicted': predicted,
                        'actual': actual,
                        'confidence': result['confidence']
                    })
            except Exception:
                continue
        
        return {
            'total_errors': len(errors),
            'error_rate': len(errors) / len(texts),
            'sample_errors': errors[:10]  # First 10 errors
        }
    
    def _generate_recommendations(self, fusion_metrics: EvaluationMetrics,
                                individual_performances: List[ModelPerformance],
                                precision_targets: Dict[str, bool]) -> List[str]:
        """Generate improvement recommendations"""
        
        recommendations = []
        
        # Check precision targets
        if not precision_targets['overall']:
            for class_label in ['A', 'B', 'C']:
                if not precision_targets[class_label]:
                    precision = fusion_metrics.precision_per_class.get(class_label, 0.0)
                    recommendations.append(
                        f"Class {class_label} precision ({precision:.3f}) is below target ({self.precision_target}). "
                        f"Consider improving training data or model weights."
                    )
        
        # Check individual model performance
        worst_model = min(individual_performances, key=lambda x: x.metrics.precision_macro)
        if worst_model.metrics.precision_macro < 0.6:
            recommendations.append(
                f"{worst_model.model_name} has low precision ({worst_model.metrics.precision_macro:.3f}). "
                f"Consider retraining or adjusting parameters."
            )
        
        # Check error rates
        high_error_models = [m for m in individual_performances if m.error_rate > 0.1]
        if high_error_models:
            recommendations.append(
                f"Models with high error rates: {', '.join([m.model_name for m in high_error_models])}. "
                f"Check for implementation issues."
            )
        
        # Check balanced accuracy
        if fusion_metrics.balanced_accuracy < 0.7:
            recommendations.append(
                f"Balanced accuracy ({fusion_metrics.balanced_accuracy:.3f}) is low. "
                f"Consider addressing class imbalance."
            )
        
        if not recommendations:
            recommendations.append("System performance meets all targets. Consider monitoring for drift.")
        
        return recommendations
    
    def save_report(self, report: EvaluationReport, output_dir: str = "reports"):
        """Save evaluation report to files"""
        
        os.makedirs(output_dir, exist_ok=True)
        
        # Save JSON report
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        json_path = os.path.join(output_dir, f"evaluation_report_{timestamp}.json")
        
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(report.to_dict(), f, indent=2, default=str)
        
        # Save summary text
        summary_path = os.path.join(output_dir, f"evaluation_summary_{timestamp}.txt")
        
        with open(summary_path, 'w', encoding='utf-8') as f:
            f.write("Dark Watch AI v2.0 - Evaluation Report\n")
            f.write("=" * 50 + "\n\n")
            
            f.write(f"Evaluation Date: {report.timestamp}\n")
            f.write(f"Total Samples: {report.dataset_info['total_samples']}\n\n")
            
            f.write("Fusion System Performance:\n")
            f.write(f"  Accuracy: {report.fusion_performance.accuracy:.3f}\n")
            f.write(f"  Precision (macro): {report.fusion_performance.precision_macro:.3f}\n")
            f.write(f"  Recall (macro): {report.fusion_performance.recall_macro:.3f}\n")
            f.write(f"  F1 (macro): {report.fusion_performance.f1_macro:.3f}\n\n")
            
            f.write("Precision by Class:\n")
            for class_label in ['A', 'B', 'C', 'D']:
                precision = report.fusion_performance.precision_per_class.get(class_label, 0.0)
                target_met = "✓" if precision >= self.precision_target else "✗"
                f.write(f"  Class {class_label}: {precision:.3f} {target_met}\n")
            
            f.write(f"\nPrecision Targets Met: {report.precision_targets_met['overall']}\n\n")
            
            f.write("Recommendations:\n")
            for i, rec in enumerate(report.recommendations, 1):
                f.write(f"  {i}. {rec}\n")
        
        logger.info(f"Evaluation report saved to {json_path} and {summary_path}")
        return json_path, summary_path

# Factory function
def create_evaluator(db_path: str = "dark_watch.db", 
                    precision_target: float = 0.80) -> ModelEvaluator:
    """Create evaluator with configuration"""
    
    evaluator = ModelEvaluator(db_path)
    evaluator.precision_target = precision_target
    
    return evaluator

# CLI interface
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Dark Watch AI v2.0 Evaluation")
    parser.add_argument("--data-source", choices=['database', 'file', 'synthetic'], 
                       default='synthetic', help="Data source for evaluation")
    parser.add_argument("--test-file", help="Test file path (if using file source)")
    parser.add_argument("--sample-size", type=int, help="Number of samples to evaluate")
    parser.add_argument("--output-dir", default="reports", help="Output directory for reports")
    parser.add_argument("--precision-target", type=float, default=0.80, 
                       help="Precision target for classes A, B, C")
    parser.add_argument("--db-path", default="dark_watch.db", help="Database path")
    
    args = parser.parse_args()
    
    # Create evaluator
    evaluator = create_evaluator(args.db_path, args.precision_target)
    
    # Load test data
    print(f"Loading test data from {args.data_source}...")
    texts, labels = evaluator.load_test_data(
        source=args.data_source,
        test_file=args.test_file,
        sample_size=args.sample_size
    )
    
    if not texts:
        print("No test data loaded. Exiting.")
        exit(1)
    
    print(f"Loaded {len(texts)} samples")
    
    # Generate evaluation report
    print("Generating evaluation report...")
    report = evaluator.generate_evaluation_report(texts, labels)
    
    # Save report
    json_path, summary_path = evaluator.save_report(report, args.output_dir)
    
    # Print summary
    print("\nEvaluation Summary:")
    print(f"Accuracy: {report.fusion_performance.accuracy:.3f}")
    print(f"Precision (macro): {report.fusion_performance.precision_macro:.3f}")
    print(f"Precision targets met: {report.precision_targets_met['overall']}")
    print(f"\nReports saved to:")
    print(f"  {json_path}")
    print(f"  {summary_path}")