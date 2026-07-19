"""
Pakistan Security Monitor - API Schemas
Pydantic models for request/response validation
"""

from pydantic import BaseModel, Field, validator
from typing import List, Dict, Any, Optional, Union
from datetime import datetime
from enum import Enum

# ==================== ENUMS ====================

class ThreatLevel(str, Enum):
    NONE = "NONE"
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"

class SentimentLabel(str, Enum):
    POSITIVE = "POSITIVE"
    NEGATIVE = "NEGATIVE"
    NEUTRAL = "NEUTRAL"

class ReviewStatus(str, Enum):
    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    FALSE_POSITIVE = "FALSE_POSITIVE"
    ESCALATED = "ESCALATED"

class Platform(str, Enum):
    TWITTER = "Twitter"
    FACEBOOK = "Facebook"
    INSTAGRAM = "Instagram"
    NEWS_SITES = "News Sites"
    FORUMS = "Forums"
    OTHER = "Other"

# ==================== BASE MODELS ====================

class BaseResponse(BaseModel):
    """Base response model with common fields"""
    timestamp: datetime = Field(default_factory=datetime.now)
    success: bool = True
    message: Optional[str] = None

class HealthResponse(BaseResponse):
    """Health check response"""
    status: str
    version: str
    models_loaded: int

# ==================== REQUEST MODELS ====================

class SingleAnalysisRequest(BaseModel):
    """Request for single comment analysis"""
    text: str = Field(..., min_length=1, max_length=10000, description="Text to analyze")
    metadata: Optional[Dict[str, Any]] = Field(default=None, description="Additional metadata")
    
    @validator('text')
    def validate_text(cls, v):
        if not v.strip():
            raise ValueError('Text cannot be empty or whitespace only')
        return v.strip()

class BatchAnalysisRequest(BaseModel):
    """Request for batch comment analysis"""
    texts: List[str] = Field(..., min_items=1, max_items=100, description="List of texts to analyze")
    metadata: Optional[Dict[str, Any]] = Field(default=None, description="Common metadata for all texts")
    
    @validator('texts')
    def validate_texts(cls, v):
        if not v:
            raise ValueError('Texts list cannot be empty')
        for i, text in enumerate(v):
            if not text.strip():
                raise ValueError(f'Text at index {i} cannot be empty')
        return [text.strip() for text in v]

class ModelPredictionRequest(BaseModel):
    """Request for individual model prediction"""
    text: str = Field(..., min_length=1, max_length=10000, description="Text to analyze")
    
    @validator('text')
    def validate_text(cls, v):
        if not v.strip():
            raise ValueError('Text cannot be empty')
        return v.strip()

class CommentSubmissionRequest(BaseModel):
    """Request for submitting new comment to database"""
    comment_text: str = Field(..., min_length=1, max_length=10000)
    source_platform: Platform
    source_url: Optional[str] = None
    user_id: Optional[str] = None
    username: Optional[str] = None
    user_followers: Optional[int] = Field(default=0, ge=0)
    user_verified: bool = False
    post_id: Optional[str] = None
    parent_comment_id: Optional[str] = None
    likes_count: Optional[int] = Field(default=0, ge=0)
    shares_count: Optional[int] = Field(default=0, ge=0)
    language: str = Field(default="en")
    location: Optional[str] = None
    timestamp: Optional[datetime] = Field(default_factory=datetime.now)

class SearchRequest(BaseModel):
    """Request for searching comments"""
    query: str = Field(..., min_length=1, description="Search query")
    platform_filter: Optional[Platform] = None
    threat_level_filter: Optional[ThreatLevel] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None
    limit: int = Field(default=50, ge=1, le=1000)
    offset: int = Field(default=0, ge=0)

class KeywordManagementRequest(BaseModel):
    """Request for keyword management"""
    keyword: str = Field(..., min_length=1, max_length=100)
    category: str = Field(..., min_length=1, max_length=50)
    threat_weight: float = Field(default=1.0, ge=0.0, le=5.0)
    language: str = Field(default="en", min_length=2, max_length=5)
    is_active: bool = True

class ReviewUpdateRequest(BaseModel):
    """Request for updating threat analysis review"""
    analysis_id: int = Field(..., gt=0)
    review_status: ReviewStatus
    reviewer: str = Field(..., min_length=1, max_length=100)
    notes: Optional[str] = Field(default=None, max_length=1000)

# ==================== RESPONSE MODELS ====================

class ThreatAnalysisResponse(BaseModel):
    """Response for threat analysis"""
    text: str
    threat_level: ThreatLevel
    confidence_score: float = Field(..., ge=0.0, le=1.0)
    sentiment_score: float = Field(..., ge=-1.0, le=1.0)
    sentiment_label: SentimentLabel
    keywords_matched: List[str]
    threat_categories: List[str]
    model_predictions: Dict[str, Any] = Field(default_factory=dict)
    analysis_timestamp: datetime
    processing_time_ms: float = Field(..., ge=0.0)

class BatchAnalysisResponse(BaseResponse):
    """Response for batch analysis"""
    results: List[ThreatAnalysisResponse]
    total_processed: int = Field(..., ge=0)
    processing_time_ms: float = Field(..., ge=0.0)
    batch_timestamp: datetime

class ModelPredictionResponse(BaseModel):
    """Response for individual model prediction"""
    model_name: str
    predictions: Dict[str, float]
    predicted_label: str
    confidence: float = Field(..., ge=0.0, le=1.0)
    processing_time_ms: float = Field(..., ge=0.0)

class SentimentAnalysisResponse(BaseModel):
    """Response for sentiment analysis (M4)"""
    polarity: float = Field(..., ge=-1.0, le=1.0)
    aggression: float = Field(..., ge=0.0, le=1.0)
    intensity: float = Field(..., ge=0.0, le=1.0)
    a_modulation: float = Field(..., ge=0.0, le=2.0)
    c_modulation: float = Field(..., ge=0.0, le=2.0)
    contributing_words: Dict[str, List[str]]
    patterns_detected: List[str]

class EntityDetectionResponse(BaseModel):
    """Response for entity detection (M5)"""
    entities: Dict[str, List[Dict[str, Any]]]
    entity_count: int = Field(..., ge=0)
    threat_scores: Dict[str, float]
    high_risk_entities: List[Dict[str, Any]]
    risk_assessment: str

class AnomalyDetectionResponse(BaseModel):
    """Response for anomaly detection (M6)"""
    anomaly_score: float = Field(..., ge=0.0, le=1.0)
    is_anomaly: bool
    risk_level: str
    explanation: str
    anomalous_features: List[Dict[str, Any]]

class CommentResponse(BaseModel):
    """Response for comment data"""
    id: int
    comment_text: str
    source_platform: str
    source_url: Optional[str]
    timestamp: datetime
    collected_at: datetime
    user_id: Optional[str]
    username: Optional[str]
    user_followers: Optional[int]
    user_verified: bool
    post_id: Optional[str]
    parent_comment_id: Optional[str]
    likes_count: int
    shares_count: int
    language: str
    location: Optional[str]

class ThreatAnalysisDetailResponse(BaseModel):
    """Detailed threat analysis response with review info"""
    id: int
    comment_id: int
    threat_level: ThreatLevel
    confidence_score: float
    sentiment_score: Optional[float]
    sentiment_label: Optional[SentimentLabel]
    keywords_matched: List[str]
    threat_categories: List[str]
    analysis_timestamp: datetime
    analysis_method: str
    reviewed_by: Optional[str]
    review_status: ReviewStatus
    notes: Optional[str]
    comment: CommentResponse

class SearchResponse(BaseResponse):
    """Response for search operations"""
    results: List[ThreatAnalysisDetailResponse]
    total_count: int = Field(..., ge=0)
    page_info: Dict[str, Any]

class KeywordResponse(BaseModel):
    """Response for keyword data"""
    id: int
    keyword: str
    category: str
    threat_weight: float
    language: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

class StatisticsResponse(BaseResponse):
    """Response for system statistics"""
    total_comments: int = Field(..., ge=0)
    total_analyses: int = Field(..., ge=0)
    threat_distribution: Dict[str, int]
    platform_distribution: Dict[str, int]
    recent_activity: Dict[str, Any]
    model_performance: Dict[str, Any]

class AlertResponse(BaseModel):
    """Response for real-time alerts"""
    id: int
    alert_type: str
    severity: ThreatLevel
    message: str
    comment_id: int
    analysis_id: int
    created_at: datetime
    is_acknowledged: bool
    acknowledged_by: Optional[str]
    acknowledged_at: Optional[datetime]

class RealTimeAlertsResponse(BaseResponse):
    """Response for real-time alerts list"""
    alerts: List[AlertResponse]
    total_count: int = Field(..., ge=0)
    unacknowledged_count: int = Field(..., ge=0)

class SystemConfigResponse(BaseModel):
    """Response for system configuration"""
    confidence_threshold: float = Field(..., ge=0.0, le=1.0)
    auto_analysis_enabled: bool
    batch_size: int = Field(..., ge=1, le=1000)
    alert_settings: Dict[str, Any]
    model_weights: Dict[str, float]

class SystemConfigUpdateRequest(BaseModel):
    """Request for updating system configuration"""
    confidence_threshold: Optional[float] = Field(None, ge=0.0, le=1.0)
    auto_analysis_enabled: Optional[bool] = None
    batch_size: Optional[int] = Field(None, ge=1, le=1000)
    alert_settings: Optional[Dict[str, Any]] = None
    model_weights: Optional[Dict[str, float]] = None

# ==================== DASHBOARD MODELS ====================

class DashboardOverviewResponse(BaseResponse):
    """Response for dashboard overview"""
    total_comments_today: int = Field(..., ge=0)
    total_threats_detected: int = Field(..., ge=0)
    critical_threats: int = Field(..., ge=0)
    pending_reviews: int = Field(..., ge=0)
    threat_trend: List[Dict[str, Any]]
    platform_activity: Dict[str, int]
    recent_critical_threats: List[ThreatAnalysisDetailResponse]

class HistoricalAnalysisRequest(BaseModel):
    """Request for historical analysis"""
    date_from: datetime
    date_to: datetime
    group_by: str = Field(default="day", pattern="^(hour|day|week|month)$")
    threat_level_filter: Optional[ThreatLevel] = None
    platform_filter: Optional[Platform] = None

class HistoricalAnalysisResponse(BaseResponse):
    """Response for historical analysis"""
    time_series_data: List[Dict[str, Any]]
    summary_statistics: Dict[str, Any]
    trend_analysis: Dict[str, Any]
    top_keywords: List[Dict[str, Any]]
    platform_breakdown: Dict[str, Any]

# ==================== ERROR MODELS ====================

class ErrorResponse(BaseModel):
    """Error response model"""
    success: bool = False
    error_code: str
    error_message: str
    details: Optional[Dict[str, Any]] = None
    timestamp: datetime = Field(default_factory=datetime.now)