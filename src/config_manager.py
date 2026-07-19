"""
Configuration Manager for Dark Watch AI v2.0

This module provides comprehensive configuration management with support for:
- YAML configuration files
- Environment variable overrides
- Configuration validation
- Environment-specific settings
- Dynamic configuration updates
"""

import os
import yaml
import json
from typing import Dict, Any, Optional, Union, List
from pathlib import Path
from dataclasses import dataclass, field
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

@dataclass
class DatabaseConfig:
    """Database configuration settings"""
    url: str = "sqlite:///dark_watch.db"
    pool_size: int = 10
    max_overflow: int = 20
    pool_timeout: int = 30
    pool_recycle: int = 3600
    echo: bool = False
    retry_max_attempts: int = 3
    retry_backoff_factor: int = 2
    retry_max_delay: int = 60

@dataclass
class ModelConfig:
    """Model configuration settings"""
    device: str = "cpu"
    cache_dir: str = "./models"
    download_timeout: int = 300
    max_memory_usage: float = 0.8
    
    # Individual model settings
    xlm_r_enabled: bool = True
    xlm_r_model_name: str = "xlm-roberta-base"
    xlm_r_max_length: int = 512
    xlm_r_batch_size: int = 16
    xlm_r_weight: float = 0.25
    
    rules_enabled: bool = True
    rules_weight: float = 0.15
    rules_patterns_file: str = "config/threat_patterns.json"
    rules_case_sensitive: bool = False
    
    semantic_enabled: bool = True
    semantic_model_name: str = "all-MiniLM-L6-v2"
    semantic_similarity_threshold: float = 0.7
    semantic_weight: float = 0.20
    
    sentiment_enabled: bool = True
    sentiment_model_name: str = "cardiffnlp/twitter-roberta-base-sentiment-latest"
    sentiment_aggression_threshold: float = 0.6
    sentiment_weight: float = 0.15
    
    entities_enabled: bool = True
    entities_use_spacy: bool = False
    entities_spacy_model: str = "en_core_web_sm"
    entities_weight: float = 0.15
    
    anomaly_enabled: bool = True
    anomaly_contamination: float = 0.1
    anomaly_n_estimators: int = 100
    anomaly_weight: float = 0.10

@dataclass
class FusionConfig:
    """Fusion system configuration"""
    method: str = "weighted_average"
    class_a_threshold: float = 0.5
    class_b_threshold: float = 0.5
    class_c_threshold: float = 0.5
    confidence_method: str = "entropy"
    min_confidence: float = 0.1
    max_confidence: float = 0.95

@dataclass
class ProcessingConfig:
    """Data processing configuration"""
    batch_size: int = 100
    max_workers: int = 4
    chunk_size: int = 1000
    
    # Preprocessing settings
    lowercase: bool = True
    remove_urls: bool = False
    remove_mentions: bool = False
    remove_hashtags: bool = False
    normalize_unicode: bool = True
    max_length: int = 10000
    min_length: int = 10
    
    # Anonymization settings
    anonymization_enabled: bool = False
    preserve_structure: bool = True
    replacement_strategy: str = "placeholder"
    anonymize_usernames: bool = True
    anonymize_emails: bool = True
    anonymize_phone_numbers: bool = True
    anonymize_urls: bool = False
    anonymize_ip_addresses: bool = True
    anonymize_credit_cards: bool = True
    anonymize_ssn: bool = True
    anonymize_names: bool = False

@dataclass
class ConnectorConfig:
    """Connector configuration settings"""
    rate_limit_requests_per_minute: int = 60
    rate_limit_burst_limit: int = 10
    rate_limit_backoff_factor: int = 2
    
    timeout_connect: int = 10
    timeout_read: int = 30
    timeout_total: int = 60
    
    retry_max_attempts: int = 3
    retry_backoff_factor: int = 2
    retry_max_delay: int = 60
    
    # Individual connector settings
    gdelt_enabled: bool = True
    gdelt_base_url: str = "https://api.gdeltproject.org/api/v2"
    gdelt_languages: List[str] = field(default_factory=lambda: ["en", "ur"])
    gdelt_max_records: int = 1000
    
    reddit_enabled: bool = False
    reddit_client_id: str = ""
    reddit_client_secret: str = ""
    reddit_user_agent: str = "DarkWatchAI/2.0"
    reddit_subreddits: List[str] = field(default_factory=lambda: ["worldnews", "news", "security"])
    reddit_include_comments: bool = True
    reddit_min_score: int = 10
    
    twitter_enabled: bool = False
    twitter_bearer_token: str = ""
    twitter_api_key: str = ""
    twitter_api_secret: str = ""
    twitter_access_token: str = ""
    twitter_access_token_secret: str = ""
    twitter_tweet_fields: List[str] = field(default_factory=lambda: ["created_at", "author_id", "public_metrics", "lang"])
    twitter_max_results: int = 100
    
    telegram_enabled: bool = False
    telegram_api_id: str = ""
    telegram_api_hash: str = ""
    telegram_bot_token: str = ""
    telegram_channels: List[str] = field(default_factory=list)
    
    mastodon_enabled: bool = False
    mastodon_instance_url: str = "https://mastodon.social"
    mastodon_access_token: str = ""
    
    hackernews_enabled: bool = True
    hackernews_base_url: str = "https://hacker-news.firebaseio.com/v0"
    hackernews_max_items: int = 500
    hackernews_include_comments: bool = True
    hackernews_security_keywords: List[str] = field(default_factory=lambda: ["security", "hack", "breach", "vulnerability"])

@dataclass
class AppConfig:
    """Main application configuration"""
    name: str = "Dark Watch AI v2.0"
    version: str = "2.0.0"
    environment: str = "development"
    debug: bool = False
    timezone: str = "UTC"
    language: str = "en"
    
    # Server settings
    host: str = "localhost"
    port: int = 8501
    max_upload_size: int = 200
    session_timeout: int = 3600
    enable_cors: bool = True
    cors_origins: List[str] = field(default_factory=lambda: ["*"])
    
    # Component configurations
    database: DatabaseConfig = field(default_factory=DatabaseConfig)
    models: ModelConfig = field(default_factory=ModelConfig)
    fusion: FusionConfig = field(default_factory=FusionConfig)
    processing: ProcessingConfig = field(default_factory=ProcessingConfig)
    connectors: ConnectorConfig = field(default_factory=ConnectorConfig)

class ConfigManager:
    """
    Configuration manager for Dark Watch AI v2.0
    
    Handles loading, validation, and management of configuration settings
    from YAML files with environment variable overrides.
    """
    
    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize configuration manager
        
        Args:
            config_path: Path to configuration file (default: config/default.yaml)
        """
        self.config_path = config_path or "config/default.yaml"
        self.config_dir = Path(self.config_path).parent
        self.config: Optional[AppConfig] = None
        self.raw_config: Dict[str, Any] = {}
        self._threat_patterns: Optional[Dict[str, Any]] = None
        
        # Ensure config directory exists
        self.config_dir.mkdir(parents=True, exist_ok=True)
        
        # Load configuration
        self.load_config()
    
    def load_config(self) -> AppConfig:
        """
        Load configuration from YAML file with environment variable overrides
        
        Returns:
            AppConfig: Loaded and validated configuration
        """
        try:
            # Load base configuration
            if os.path.exists(self.config_path):
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    self.raw_config = yaml.safe_load(f) or {}
            else:
                logger.warning(f"Configuration file not found: {self.config_path}")
                self.raw_config = {}
            
            # Apply environment-specific overrides
            environment = os.getenv('DARKWATCH_ENV', self.raw_config.get('app', {}).get('environment', 'development'))
            self._apply_environment_overrides(environment)
            
            # Apply environment variable overrides
            self._apply_env_var_overrides()
            
            # Convert to structured configuration
            self.config = self._create_app_config()
            
            logger.info(f"Configuration loaded successfully from {self.config_path}")
            logger.info(f"Environment: {self.config.environment}")
            
            return self.config
            
        except Exception as e:
            logger.error(f"Failed to load configuration: {e}")
            # Return default configuration
            self.config = AppConfig()
            return self.config
    
    def _apply_environment_overrides(self, environment: str):
        """Apply environment-specific configuration overrides"""
        env_overrides = self.raw_config.get('environments', {}).get(environment, {})
        if env_overrides:
            self._deep_merge(self.raw_config, env_overrides)
            logger.info(f"Applied {environment} environment overrides")
    
    def _apply_env_var_overrides(self):
        """Apply environment variable overrides"""
        env_mappings = {
            # Database
            'DATABASE_URL': 'database.url',
            'DB_POOL_SIZE': 'database.pool_size',
            'DB_ECHO': 'database.echo',
            
            # Models
            'MODEL_DEVICE': 'models.device',
            'MODEL_CACHE_DIR': 'models.cache_dir',
            'XLM_R_MODEL': 'models.xlm_r.model_name',
            'SEMANTIC_MODEL': 'models.semantic.model_name',
            
            # Server
            'SERVER_HOST': 'server.host',
            'SERVER_PORT': 'server.port',
            'DEBUG': 'app.debug',
            
            # Connectors
            'REDDIT_CLIENT_ID': 'connectors.reddit.client_id',
            'REDDIT_CLIENT_SECRET': 'connectors.reddit.client_secret',
            'TWITTER_BEARER_TOKEN': 'connectors.twitter.bearer_token',
            'TWITTER_API_KEY': 'connectors.twitter.api_key',
            'TWITTER_API_SECRET': 'connectors.twitter.api_secret',
            'TELEGRAM_API_ID': 'connectors.telegram.api_id',
            'TELEGRAM_API_HASH': 'connectors.telegram.api_hash',
            'TELEGRAM_BOT_TOKEN': 'connectors.telegram.bot_token',
            'MASTODON_ACCESS_TOKEN': 'connectors.mastodon.access_token',
            
            # Security
            'JWT_SECRET': 'security.api.jwt_secret',
            'ENCRYPTION_KEY': 'security.encryption.key',
            
            # Logging
            'LOG_LEVEL': 'logging.level',
            'LOG_FILE': 'logging.file.path',
        }
        
        for env_var, config_path in env_mappings.items():
            value = os.getenv(env_var)
            if value is not None:
                self._set_nested_value(self.raw_config, config_path, self._convert_env_value(value))
    
    def _convert_env_value(self, value: str) -> Union[str, int, float, bool]:
        """Convert environment variable string to appropriate type"""
        # Boolean conversion
        if value.lower() in ('true', 'false'):
            return value.lower() == 'true'
        
        # Integer conversion
        try:
            if '.' not in value:
                return int(value)
        except ValueError:
            pass
        
        # Float conversion
        try:
            return float(value)
        except ValueError:
            pass
        
        # Return as string
        return value
    
    def _set_nested_value(self, config: Dict[str, Any], path: str, value: Any):
        """Set nested configuration value using dot notation"""
        keys = path.split('.')
        current = config
        
        for key in keys[:-1]:
            if key not in current:
                current[key] = {}
            current = current[key]
        
        current[keys[-1]] = value
    
    def _deep_merge(self, base: Dict[str, Any], override: Dict[str, Any]):
        """Deep merge two dictionaries"""
        for key, value in override.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._deep_merge(base[key], value)
            else:
                base[key] = value
    
    def _create_app_config(self) -> AppConfig:
        """Create AppConfig from raw configuration dictionary"""
        app_data = self.raw_config.get('app', {})
        server_data = self.raw_config.get('server', {})
        
        # Database configuration
        db_data = self.raw_config.get('database', {})
        db_retry = db_data.get('retry', {})
        database_config = DatabaseConfig(
            url=db_data.get('url', "sqlite:///dark_watch.db"),
            pool_size=db_data.get('pool_size', 10),
            max_overflow=db_data.get('max_overflow', 20),
            pool_timeout=db_data.get('pool_timeout', 30),
            pool_recycle=db_data.get('pool_recycle', 3600),
            echo=db_data.get('echo', False),
            retry_max_attempts=db_retry.get('max_attempts', 3),
            retry_backoff_factor=db_retry.get('backoff_factor', 2),
            retry_max_delay=db_retry.get('max_delay', 60)
        )
        
        # Model configuration
        models_data = self.raw_config.get('models', {})
        xlm_r_data = models_data.get('xlm_r', {})
        rules_data = models_data.get('rules', {})
        semantic_data = models_data.get('semantic', {})
        sentiment_data = models_data.get('sentiment', {})
        entities_data = models_data.get('entities', {})
        anomaly_data = models_data.get('anomaly', {})
        
        model_config = ModelConfig(
            device=models_data.get('device', 'cpu'),
            cache_dir=models_data.get('cache_dir', './models'),
            download_timeout=models_data.get('download_timeout', 300),
            max_memory_usage=models_data.get('max_memory_usage', 0.8),
            
            xlm_r_enabled=xlm_r_data.get('enabled', True),
            xlm_r_model_name=xlm_r_data.get('model_name', 'xlm-roberta-base'),
            xlm_r_max_length=xlm_r_data.get('max_length', 512),
            xlm_r_batch_size=xlm_r_data.get('batch_size', 16),
            xlm_r_weight=xlm_r_data.get('weight', 0.25),
            
            rules_enabled=rules_data.get('enabled', True),
            rules_weight=rules_data.get('weight', 0.15),
            rules_patterns_file=rules_data.get('patterns_file', 'config/threat_patterns.json'),
            rules_case_sensitive=rules_data.get('case_sensitive', False),
            
            semantic_enabled=semantic_data.get('enabled', True),
            semantic_model_name=semantic_data.get('model_name', 'all-MiniLM-L6-v2'),
            semantic_similarity_threshold=semantic_data.get('similarity_threshold', 0.7),
            semantic_weight=semantic_data.get('weight', 0.20),
            
            sentiment_enabled=sentiment_data.get('enabled', True),
            sentiment_model_name=sentiment_data.get('model_name', 'cardiffnlp/twitter-roberta-base-sentiment-latest'),
            sentiment_aggression_threshold=sentiment_data.get('aggression_threshold', 0.6),
            sentiment_weight=sentiment_data.get('weight', 0.15),
            
            entities_enabled=entities_data.get('enabled', True),
            entities_use_spacy=entities_data.get('use_spacy', False),
            entities_spacy_model=entities_data.get('spacy_model', 'en_core_web_sm'),
            entities_weight=entities_data.get('weight', 0.15),
            
            anomaly_enabled=anomaly_data.get('enabled', True),
            anomaly_contamination=anomaly_data.get('contamination', 0.1),
            anomaly_n_estimators=anomaly_data.get('n_estimators', 100),
            anomaly_weight=anomaly_data.get('weight', 0.10)
        )
        
        # Fusion configuration
        fusion_data = self.raw_config.get('fusion', {})
        thresholds = fusion_data.get('thresholds', {})
        confidence_data = fusion_data.get('confidence', {})
        
        fusion_config = FusionConfig(
            method=fusion_data.get('method', 'weighted_average'),
            class_a_threshold=thresholds.get('class_a', 0.5),
            class_b_threshold=thresholds.get('class_b', 0.5),
            class_c_threshold=thresholds.get('class_c', 0.5),
            confidence_method=confidence_data.get('method', 'entropy'),
            min_confidence=confidence_data.get('min_confidence', 0.1),
            max_confidence=confidence_data.get('max_confidence', 0.95)
        )
        
        # Processing configuration
        processing_data = self.raw_config.get('processing', {})
        preprocessing_data = processing_data.get('preprocessing', {})
        anonymization_data = processing_data.get('anonymization', {})
        pii_types = anonymization_data.get('pii_types', {})
        
        processing_config = ProcessingConfig(
            batch_size=processing_data.get('batch_size', 100),
            max_workers=processing_data.get('max_workers', 4),
            chunk_size=processing_data.get('chunk_size', 1000),
            
            lowercase=preprocessing_data.get('lowercase', True),
            remove_urls=preprocessing_data.get('remove_urls', False),
            remove_mentions=preprocessing_data.get('remove_mentions', False),
            remove_hashtags=preprocessing_data.get('remove_hashtags', False),
            normalize_unicode=preprocessing_data.get('normalize_unicode', True),
            max_length=preprocessing_data.get('max_length', 10000),
            min_length=preprocessing_data.get('min_length', 10),
            
            anonymization_enabled=anonymization_data.get('enabled', False),
            preserve_structure=anonymization_data.get('preserve_structure', True),
            replacement_strategy=anonymization_data.get('replacement_strategy', 'placeholder'),
            anonymize_usernames=pii_types.get('usernames', True),
            anonymize_emails=pii_types.get('emails', True),
            anonymize_phone_numbers=pii_types.get('phone_numbers', True),
            anonymize_urls=pii_types.get('urls', False),
            anonymize_ip_addresses=pii_types.get('ip_addresses', True),
            anonymize_credit_cards=pii_types.get('credit_cards', True),
            anonymize_ssn=pii_types.get('ssn', True),
            anonymize_names=pii_types.get('names', False)
        )
        
        # Connector configuration
        connectors_data = self.raw_config.get('connectors', {})
        rate_limit = connectors_data.get('rate_limit', {})
        timeout_data = connectors_data.get('timeout', {})
        retry_data = connectors_data.get('retry', {})
        
        gdelt_data = connectors_data.get('gdelt', {})
        reddit_data = connectors_data.get('reddit', {})
        twitter_data = connectors_data.get('twitter', {})
        telegram_data = connectors_data.get('telegram', {})
        mastodon_data = connectors_data.get('mastodon', {})
        hackernews_data = connectors_data.get('hackernews', {})
        
        connector_config = ConnectorConfig(
            rate_limit_requests_per_minute=rate_limit.get('requests_per_minute', 60),
            rate_limit_burst_limit=rate_limit.get('burst_limit', 10),
            rate_limit_backoff_factor=rate_limit.get('backoff_factor', 2),
            
            timeout_connect=timeout_data.get('connect', 10),
            timeout_read=timeout_data.get('read', 30),
            timeout_total=timeout_data.get('total', 60),
            
            retry_max_attempts=retry_data.get('max_attempts', 3),
            retry_backoff_factor=retry_data.get('backoff_factor', 2),
            retry_max_delay=retry_data.get('max_delay', 60),
            
            gdelt_enabled=gdelt_data.get('enabled', True),
            gdelt_base_url=gdelt_data.get('base_url', 'https://api.gdeltproject.org/api/v2'),
            gdelt_languages=gdelt_data.get('languages', ['en', 'ur']),
            gdelt_max_records=gdelt_data.get('max_records', 1000),
            
            reddit_enabled=reddit_data.get('enabled', False),
            reddit_client_id=reddit_data.get('client_id', ''),
            reddit_client_secret=reddit_data.get('client_secret', ''),
            reddit_user_agent=reddit_data.get('user_agent', 'DarkWatchAI/2.0'),
            reddit_subreddits=reddit_data.get('subreddits', ['worldnews', 'news', 'security']),
            reddit_include_comments=reddit_data.get('include_comments', True),
            reddit_min_score=reddit_data.get('min_score', 10),
            
            twitter_enabled=twitter_data.get('enabled', False),
            twitter_bearer_token=twitter_data.get('bearer_token', ''),
            twitter_api_key=twitter_data.get('api_key', ''),
            twitter_api_secret=twitter_data.get('api_secret', ''),
            twitter_access_token=twitter_data.get('access_token', ''),
            twitter_access_token_secret=twitter_data.get('access_token_secret', ''),
            twitter_tweet_fields=twitter_data.get('tweet_fields', ['created_at', 'author_id', 'public_metrics', 'lang']),
            twitter_max_results=twitter_data.get('max_results', 100),
            
            telegram_enabled=telegram_data.get('enabled', False),
            telegram_api_id=telegram_data.get('api_id', ''),
            telegram_api_hash=telegram_data.get('api_hash', ''),
            telegram_bot_token=telegram_data.get('bot_token', ''),
            telegram_channels=telegram_data.get('channels', []),
            
            mastodon_enabled=mastodon_data.get('enabled', False),
            mastodon_instance_url=mastodon_data.get('instance_url', 'https://mastodon.social'),
            mastodon_access_token=mastodon_data.get('access_token', ''),
            
            hackernews_enabled=hackernews_data.get('enabled', True),
            hackernews_base_url=hackernews_data.get('base_url', 'https://hacker-news.firebaseio.com/v0'),
            hackernews_max_items=hackernews_data.get('max_items', 500),
            hackernews_include_comments=hackernews_data.get('include_comments', True),
            hackernews_security_keywords=hackernews_data.get('security_keywords', ['security', 'hack', 'breach', 'vulnerability'])
        )
        
        # Create main app configuration
        return AppConfig(
            name=app_data.get('name', 'Dark Watch AI v2.0'),
            version=app_data.get('version', '2.0.0'),
            environment=app_data.get('environment', 'development'),
            debug=app_data.get('debug', False),
            timezone=app_data.get('timezone', 'UTC'),
            language=app_data.get('language', 'en'),
            
            host=server_data.get('host', 'localhost'),
            port=server_data.get('port', 8501),
            max_upload_size=server_data.get('max_upload_size', 200),
            session_timeout=server_data.get('session_timeout', 3600),
            enable_cors=server_data.get('enable_cors', True),
            cors_origins=server_data.get('cors_origins', ['*']),
            
            database=database_config,
            models=model_config,
            fusion=fusion_config,
            processing=processing_config,
            connectors=connector_config
        )
    
    def get_threat_patterns(self) -> Dict[str, Any]:
        """
        Load threat patterns from JSON file
        
        Returns:
            Dict containing threat patterns configuration
        """
        if self._threat_patterns is None:
            patterns_file = self.config.models.rules_patterns_file
            if not os.path.isabs(patterns_file):
                patterns_file = os.path.join(os.path.dirname(self.config_path), patterns_file)
            
            try:
                with open(patterns_file, 'r', encoding='utf-8') as f:
                    self._threat_patterns = json.load(f)
                logger.info(f"Threat patterns loaded from {patterns_file}")
            except Exception as e:
                logger.error(f"Failed to load threat patterns: {e}")
                self._threat_patterns = {"patterns": {}, "modifiers": {}, "scoring": {}}
        
        return self._threat_patterns
    
    def validate_config(self) -> List[str]:
        """
        Validate configuration settings
        
        Returns:
            List of validation errors (empty if valid)
        """
        errors = []
        
        if not self.config:
            errors.append("Configuration not loaded")
            return errors
        
        # Validate model weights sum to 1.0
        total_weight = (
            self.config.models.xlm_r_weight +
            self.config.models.rules_weight +
            self.config.models.semantic_weight +
            self.config.models.sentiment_weight +
            self.config.models.entities_weight +
            self.config.models.anomaly_weight
        )
        
        if abs(total_weight - 1.0) > 0.01:
            errors.append(f"Model weights sum to {total_weight:.3f}, should be 1.0")
        
        # Validate thresholds
        for threshold_name, threshold_value in [
            ("class_a_threshold", self.config.fusion.class_a_threshold),
            ("class_b_threshold", self.config.fusion.class_b_threshold),
            ("class_c_threshold", self.config.fusion.class_c_threshold)
        ]:
            if not 0.0 <= threshold_value <= 1.0:
                errors.append(f"{threshold_name} must be between 0.0 and 1.0")
        
        # Validate confidence bounds
        if self.config.fusion.min_confidence >= self.config.fusion.max_confidence:
            errors.append("min_confidence must be less than max_confidence")
        
        # Validate processing settings
        if self.config.processing.min_length >= self.config.processing.max_length:
            errors.append("min_length must be less than max_length")
        
        if self.config.processing.batch_size <= 0:
            errors.append("batch_size must be positive")
        
        if self.config.processing.max_workers <= 0:
            errors.append("max_workers must be positive")
        
        # Validate server settings
        if not 1 <= self.config.port <= 65535:
            errors.append("port must be between 1 and 65535")
        
        # Validate paths
        patterns_file = self.config.models.rules_patterns_file
        if not os.path.isabs(patterns_file):
            patterns_file = os.path.join(os.path.dirname(self.config_path), patterns_file)
        
        if not os.path.exists(patterns_file):
            errors.append(f"Threat patterns file not found: {patterns_file}")
        
        return errors
    
    def get_config(self) -> AppConfig:
        """Get current configuration"""
        if self.config is None:
            self.load_config()
        return self.config
    
    def reload_config(self) -> AppConfig:
        """Reload configuration from file"""
        self._threat_patterns = None  # Clear cached patterns
        return self.load_config()
    
    def save_config(self, config_path: Optional[str] = None) -> bool:
        """
        Save current configuration to YAML file
        
        Args:
            config_path: Path to save configuration (default: current config path)
            
        Returns:
            bool: True if saved successfully
        """
        try:
            save_path = config_path or self.config_path
            
            # Add metadata
            self.raw_config['_metadata'] = {
                'generated_by': 'Dark Watch AI v2.0 ConfigManager',
                'generated_at': datetime.now().isoformat(),
                'version': self.config.version if self.config else '2.0.0'
            }
            
            with open(save_path, 'w', encoding='utf-8') as f:
                yaml.dump(self.raw_config, f, default_flow_style=False, indent=2)
            
            logger.info(f"Configuration saved to {save_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save configuration: {e}")
            return False
    
    def get_connector_config(self, connector_name: str) -> Dict[str, Any]:
        """
        Get configuration for specific connector
        
        Args:
            connector_name: Name of the connector (e.g., 'reddit', 'twitter')
            
        Returns:
            Dict containing connector configuration
        """
        connector_configs = {
            'reddit': {
                'enabled': self.config.connectors.reddit_enabled,
                'client_id': self.config.connectors.reddit_client_id,
                'client_secret': self.config.connectors.reddit_client_secret,
                'user_agent': self.config.connectors.reddit_user_agent,
                'subreddits': self.config.connectors.reddit_subreddits,
                'include_comments': self.config.connectors.reddit_include_comments,
                'min_score': self.config.connectors.reddit_min_score
            },
            'twitter': {
                'enabled': self.config.connectors.twitter_enabled,
                'bearer_token': self.config.connectors.twitter_bearer_token,
                'api_key': self.config.connectors.twitter_api_key,
                'api_secret': self.config.connectors.twitter_api_secret,
                'access_token': self.config.connectors.twitter_access_token,
                'access_token_secret': self.config.connectors.twitter_access_token_secret,
                'tweet_fields': self.config.connectors.twitter_tweet_fields,
                'max_results': self.config.connectors.twitter_max_results
            },
            'telegram': {
                'enabled': self.config.connectors.telegram_enabled,
                'api_id': self.config.connectors.telegram_api_id,
                'api_hash': self.config.connectors.telegram_api_hash,
                'bot_token': self.config.connectors.telegram_bot_token,
                'channels': self.config.connectors.telegram_channels
            },
            'mastodon': {
                'enabled': self.config.connectors.mastodon_enabled,
                'instance_url': self.config.connectors.mastodon_instance_url,
                'access_token': self.config.connectors.mastodon_access_token
            },
            'gdelt': {
                'enabled': self.config.connectors.gdelt_enabled,
                'base_url': self.config.connectors.gdelt_base_url,
                'languages': self.config.connectors.gdelt_languages,
                'max_records': self.config.connectors.gdelt_max_records
            },
            'hackernews': {
                'enabled': self.config.connectors.hackernews_enabled,
                'base_url': self.config.connectors.hackernews_base_url,
                'max_items': self.config.connectors.hackernews_max_items,
                'include_comments': self.config.connectors.hackernews_include_comments,
                'security_keywords': self.config.connectors.hackernews_security_keywords
            }
        }
        
        return connector_configs.get(connector_name, {})

# Global configuration manager instance
config_manager = ConfigManager()

def get_config() -> AppConfig:
    """Get global configuration instance"""
    return config_manager.get_config()

def reload_config() -> AppConfig:
    """Reload global configuration"""
    return config_manager.reload_config()

def get_threat_patterns() -> Dict[str, Any]:
    """Get threat patterns configuration"""
    return config_manager.get_threat_patterns()

def get_connector_config(connector_name: str) -> Dict[str, Any]:
    """Get connector-specific configuration"""
    return config_manager.get_connector_config(connector_name)