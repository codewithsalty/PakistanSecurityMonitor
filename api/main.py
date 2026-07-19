"""Pakistan Security Monitor - FastAPI Application
Main API server with comprehensive threat detection capabilities
"""

import sys
import os
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "src"))

from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging
import time
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional

# Import schemas
from api.schemas import *

# Import project modules
from src.data.database_manager import SecurityDatabaseManager
from src.core.threat_detection_engine import ThreatDetectionEngine
from src.models.m1_xlmr_classifier import XLMRClassifier
from src.models.m2_rules import RulesBasedDetector
from src.models.m3_embeddings import SemanticIntentMatcher
from src.models.m4_sentiment import SentimentAggressionAnalyzer
from src.models.m5_entities import EntitiesPatternDetector
from src.models.m6_anomaly import AnomalyDetector

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Pakistan Security Monitor API",
    description="Comprehensive threat detection and monitoring system for Pakistan security intelligence",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global instances
threat_engine = None
db_manager = None
models = {}

@app.on_event("startup")
async def startup_event():
    """Initialize all components on startup"""
    global threat_engine, db_manager, models
    
    logger.info("Initializing Pakistan Security Monitor API...")
    
    # Initialize database manager
    db_manager = SecurityDatabaseManager()
    
    # Initialize threat detection engine
    threat_engine = ThreatDetectionEngine()
    
    # Initialize individual models
    models = {
        'm1_classifier': XLMRClassifier(),
        'm2_rules': RulesBasedDetector(),
        'm3_embeddings': SemanticIntentMatcher(),
        'm4_sentiment': SentimentAggressionAnalyzer(),
        'm5_entities': EntitiesPatternDetector(),
        'm6_anomaly': AnomalyDetector()
    }
    
    # Load models
    try:
        models['m1_classifier'].load_model()
        logger.info("M1 XLM-R Classifier loaded")
    except Exception as e:
        logger.warning(f"M1 Classifier loading failed: {e}")
    
    try:
        models['m3_embeddings']._initialize_model()
        logger.info("M3 Embeddings model loaded")
    except Exception as e:
        logger.warning(f"M3 Embeddings loading failed: {e}")
    
    try:
        models['m4_sentiment']._initialize_transformer()
        logger.info("M4 Sentiment analyzer loaded")
    except Exception as e:
        logger.warning(f"M4 Sentiment loading failed: {e}")
    
    logger.info("Pakistan Security Monitor API initialized successfully")

# Health check endpoint
@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="ok",
        timestamp=datetime.now(),
        version="2.0.0",
        models_loaded=len([k for k, v in models.items() if v is not None])
    )

# ==================== THREAT ANALYSIS ENDPOINTS ====================

@app.post("/analyze/single", response_model=ThreatAnalysisResponse)
async def analyze_single_comment(request: SingleAnalysisRequest):
    """Analyze a single comment for threats using all models"""
    try:
        # Use threat detection engine for comprehensive analysis
        analysis = threat_engine.analyze_comment(
            comment_text=request.text,
            metadata=request.metadata
        )
        
        return ThreatAnalysisResponse(
            text=request.text,
            threat_level=analysis['threat_level'],
            confidence_score=analysis['confidence_score'],
            sentiment_score=analysis['sentiment_score'],
            sentiment_label=analysis['sentiment_label'],
            keywords_matched=analysis['keywords_matched'],
            threat_categories=analysis['threat_categories'],
            model_predictions=analysis.get('model_predictions', {}),
            analysis_timestamp=datetime.now(),
            processing_time_ms=analysis.get('processing_time_ms', 0)
        )
    except Exception as e:
        logger.error(f"Analysis error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/analyze/batch", response_model=BatchAnalysisResponse)
async def analyze_batch_comments(request: BatchAnalysisRequest):
    """Analyze multiple comments in batch"""
    try:
        results = []
        start_time = datetime.now()
        
        for text in request.texts:
            analysis = threat_engine.analyze_comment(
                comment_text=text,
                metadata=request.metadata
            )
            
            results.append(ThreatAnalysisResponse(
                text=text,
                threat_level=analysis['threat_level'],
                confidence_score=analysis['confidence_score'],
                sentiment_score=analysis['sentiment_score'],
                sentiment_label=analysis['sentiment_label'],
                keywords_matched=analysis['keywords_matched'],
                threat_categories=analysis['threat_categories'],
                model_predictions=analysis.get('model_predictions', {}),
                analysis_timestamp=datetime.now(),
                processing_time_ms=analysis.get('processing_time_ms', 0)
            ))
        
        processing_time = (datetime.now() - start_time).total_seconds() * 1000
        
        return BatchAnalysisResponse(
            results=results,
            total_processed=len(results),
            processing_time_ms=processing_time,
            batch_timestamp=datetime.now()
        )
    except Exception as e:
        logger.error(f"Batch analysis error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ==================== INDIVIDUAL MODEL ENDPOINTS ====================

@app.post("/models/m1/predict", response_model=ModelPredictionResponse)
async def m1_classifier_predict(request: ModelPredictionRequest):
    """XLM-R Multilingual Classifier prediction"""
    try:
        predictions = models['m1_classifier'].predict(request.text)
        return ModelPredictionResponse(
            model_name="M1_XLM-R_Classifier",
            predictions=predictions,
            predicted_label=max(predictions, key=predictions.get),
            confidence=max(predictions.values()),
            processing_time_ms=0  # Add timing if needed
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"M1 prediction error: {e}")

@app.post("/models/m2/predict", response_model=ModelPredictionResponse)
async def m2_rules_predict(request: ModelPredictionRequest):
    """Rules-based Pattern Matcher prediction"""
    try:
        predictions = models['m2_rules'].detect_patterns(request.text)
        return ModelPredictionResponse(
            model_name="M2_Rules_Matcher",
            predictions=predictions,
            predicted_label=max(predictions, key=predictions.get),
            confidence=max(predictions.values()),
            processing_time_ms=0
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"M2 prediction error: {e}")

@app.post("/models/m3/predict", response_model=ModelPredictionResponse)
async def m3_embeddings_predict(request: ModelPredictionRequest):
    """Semantic Intent Matcher prediction"""
    try:
        predictions = models['m3_embeddings'].predict_intent(request.text)
        return ModelPredictionResponse(
            model_name="M3_Semantic_Matcher",
            predictions=predictions,
            predicted_label=max(predictions, key=predictions.get),
            confidence=max(predictions.values()),
            processing_time_ms=0
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"M3 prediction error: {e}")

@app.post("/models/m4/analyze", response_model=SentimentAnalysisResponse)
async def m4_sentiment_analyze(request: ModelPredictionRequest):
    """Sentiment and Aggression Analysis"""
    try:
        analysis = models['m4_sentiment'].analyze_sentiment(request.text)
        explanation = models['m4_sentiment'].get_sentiment_explanation(request.text)
        
        return SentimentAnalysisResponse(
            polarity=analysis['polarity'],
            aggression=analysis['aggression'],
            intensity=analysis['intensity'],
            a_modulation=analysis['a_modulation'],
            c_modulation=analysis['c_modulation'],
            contributing_words=explanation['contributing_words'],
            patterns_detected=explanation['patterns_detected']
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"M4 analysis error: {e}")

@app.post("/models/m5/detect", response_model=EntityDetectionResponse)
async def m5_entities_detect(request: ModelPredictionRequest):
    """Entity and Pattern Detection"""
    try:
        detection = models['m5_entities'].detect_entities(request.text)
        explanation = models['m5_entities'].get_entity_explanation(request.text)
        
        return EntityDetectionResponse(
            entities=detection['entities'],
            entity_count=detection['entity_count'],
            threat_scores=detection['threat_scores'],
            high_risk_entities=detection['high_risk_entities'],
            risk_assessment=explanation['risk_assessment']
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"M5 detection error: {e}")

@app.post("/models/m6/anomaly", response_model=AnomalyDetectionResponse)
async def m6_anomaly_detect(request: ModelPredictionRequest):
    """Anomaly Detection Analysis"""
    try:
        anomaly = models['m6_anomaly'].predict_anomaly(request.text)
        explanation = models['m6_anomaly'].get_anomaly_explanation(request.text)
        
        return AnomalyDetectionResponse(
            anomaly_score=anomaly['anomaly_score'],
            is_anomaly=anomaly['is_anomaly'],
            risk_level=explanation['risk_level'],
            explanation=explanation['explanation'],
            anomalous_features=explanation['anomalous_features']
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"M6 detection error: {e}")

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8002,
        reload=True,
        log_level="info"
    )