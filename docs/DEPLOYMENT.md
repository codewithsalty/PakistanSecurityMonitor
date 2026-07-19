# Deployment Guide - Pakistan Security Monitor

This guide covers deployment strategies for Dark Watch AI v2.0 across different environments, from development to enterprise production.

## 📋 Table of Contents

- [Deployment Overview](#deployment-overview)
- [Local Development](#local-development)
- [Docker Deployment](#docker-deployment)
- [Cloud Deployment](#cloud-deployment)
- [Enterprise Deployment](#enterprise-deployment)
- [Monitoring & Maintenance](#monitoring--maintenance)
- [Security Considerations](#security-considerations)
- [Troubleshooting](#troubleshooting)

## 🔧 Deployment Overview

### Architecture Components

```
┌─────────────────────────────────────────────────────────────┐
│                    Dark Watch AI v2.0                      │
├─────────────────────────────────────────────────────────────┤
│  Frontend Layer                                             │
│  ├── Streamlit Web Interface (Port 8501)                   │
│  ├── REST API Endpoints (Port 8000)                        │
│  └── WebSocket Real-time Updates                           │
├─────────────────────────────────────────────────────────────┤
│  Application Layer                                          │
│  ├── Hybrid Fusion Scorer                                  │
│  ├── 6-Model Ensemble (M1-M6)                             │
│  ├── Offline Processor                                     │
│  └── Connector Manager                                     │
├─────────────────────────────────────────────────────────────┤
│  Data Layer                                                 │
│  ├── SQLite/PostgreSQL Database                           │
│  ├── Model Cache Storage                                   │
│  ├── File System (data/, logs/)                           │
│  └── External APIs (Twitter, Reddit, etc.)                │
└─────────────────────────────────────────────────────────────┘
```

### Deployment Environments

| Environment | Use Case | Resources | Availability |
|-------------|----------|-----------|--------------|
| **Development** | Local testing | 4GB RAM, 2 CPU | Single instance |
| **Staging** | Pre-production testing | 8GB RAM, 4 CPU | Single instance |
| **Production** | Live deployment | 16GB RAM, 8 CPU | High availability |
| **Enterprise** | Large-scale deployment | 32GB+ RAM, 16+ CPU | Multi-region |

## 💻 Local Development

### Quick Start

```bash
# Clone repository
git clone https://github.com/your-org/dark-watch-ai-v2.git
cd dark-watch-ai-v2

# Setup environment
python -m venv venv
source venv/bin/activate  # Linux/macOS
# venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt

# Initialize database
python update_schema_v2.py

# Start application
streamlit run app/ui.py
```

### Development Configuration

Create `.env.development`:

```bash
# Development Environment
APP_ENVIRONMENT=development
DEBUG_MODE=true
LOG_LEVEL=DEBUG

# Database
DATABASE_URL=sqlite:///dark_watch_dev.db

# Streamlit
STREAMLIT_SERVER_PORT=8501
STREAMLIT_SERVER_RUN_ON_SAVE=true

# Models (CPU-only for development)
CUDA_VISIBLE_DEVICES=""
MODEL_CACHE_DIR=./dev_models

# Reduced batch sizes for development
DEFAULT_BATCH_SIZE=10
MAX_WORKERS=2
```

### Development Scripts

Create `scripts/dev_setup.sh`:

```bash
#!/bin/bash
# Development setup script

echo "Setting up Dark Watch AI v2.0 development environment..."

# Create directories
mkdir -p data/base data/new logs models cache

# Download sample data
curl -o data/base/sample_data.json https://example.com/sample_data.json

# Initialize database with sample data
python update_schema_v2.py --sample-data

# Download essential models
python -c "
from src.fuse.score import HybridFusionScorer
scorer = HybridFusionScorer()
print('Models downloaded successfully!')
"

echo "Development environment ready!"
echo "Run: streamlit run app/ui.py"
```

## 🐳 Docker Deployment

### Dockerfile

```dockerfile
# Multi-stage build for optimized image
FROM python:3.9-slim as builder

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

# Production stage
FROM python:3.9-slim

# Install runtime dependencies
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user
RUN useradd --create-home --shell /bin/bash darkwatch

# Set working directory
WORKDIR /app

# Copy Python packages from builder
COPY --from=builder /root/.local /home/darkwatch/.local

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p data/base data/new logs models cache && \
    chown -R darkwatch:darkwatch /app

# Switch to non-root user
USER darkwatch

# Add local Python packages to PATH
ENV PATH=/home/darkwatch/.local/bin:$PATH

# Initialize database
RUN python update_schema_v2.py

# Expose port
EXPOSE 8501

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:8501/_stcore/health || exit 1

# Start application
CMD ["streamlit", "run", "app/ui.py", "--server.address", "0.0.0.0", "--server.port", "8501"]
```

### Docker Compose

Create `docker-compose.yml`:

```yaml
version: '3.8'

services:
  darkwatch:
    build: .
    ports:
      - "8501:8501"
    environment:
      - APP_ENVIRONMENT=production
      - DATABASE_URL=postgresql://darkwatch:password@postgres:5432/darkwatch
      - REDIS_URL=redis://redis:6379/0
    volumes:
      - ./data:/app/data
      - ./logs:/app/logs
      - ./models:/app/models
    depends_on:
      - postgres
      - redis
    restart: unless-stopped
    networks:
      - darkwatch-network

  postgres:
    image: postgres:15
    environment:
      - POSTGRES_DB=darkwatch
      - POSTGRES_USER=darkwatch
      - POSTGRES_PASSWORD=password
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./scripts/init_db.sql:/docker-entrypoint-initdb.d/init.sql
    ports:
      - "5432:5432"
    restart: unless-stopped
    networks:
      - darkwatch-network

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    restart: unless-stopped
    networks:
      - darkwatch-network

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/nginx.conf
      - ./nginx/ssl:/etc/nginx/ssl
    depends_on:
      - darkwatch
    restart: unless-stopped
    networks:
      - darkwatch-network

volumes:
  postgres_data:
  redis_data:

networks:
  darkwatch-network:
    driver: bridge
```

### Production Docker Build

```bash
# Build optimized production image
docker build -t darkwatch:v2.0-prod \
  --build-arg BUILD_ENV=production \
  --target production .

# Run with docker-compose
docker-compose up -d

# Check status
docker-compose ps
docker-compose logs darkwatch
```

## ☁️ Cloud Deployment

### AWS Deployment

#### ECS Fargate Deployment

Create `aws/task-definition.json`:

```json
{
  "family": "darkwatch-v2",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "2048",
  "memory": "4096",
  "executionRoleArn": "arn:aws:iam::ACCOUNT:role/ecsTaskExecutionRole",
  "taskRoleArn": "arn:aws:iam::ACCOUNT:role/darkwatchTaskRole",
  "containerDefinitions": [
    {
      "name": "darkwatch",
      "image": "your-account.dkr.ecr.region.amazonaws.com/darkwatch:v2.0",
      "portMappings": [
        {
          "containerPort": 8501,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "APP_ENVIRONMENT",
          "value": "production"
        },
        {
          "name": "DATABASE_URL",
          "value": "postgresql://user:pass@rds-endpoint:5432/darkwatch"
        }
      ],
      "secrets": [
        {
          "name": "TWITTER_BEARER_TOKEN",
          "valueFrom": "arn:aws:secretsmanager:region:account:secret:darkwatch/twitter-token"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/darkwatch",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      },
      "healthCheck": {
        "command": ["CMD-SHELL", "curl -f http://localhost:8501/_stcore/health || exit 1"],
        "interval": 30,
        "timeout": 5,
        "retries": 3,
        "startPeriod": 60
      }
    }
  ]
}
```

#### CloudFormation Template

Create `aws/cloudformation.yaml`:

```yaml
AWSTemplateFormatVersion: '2010-09-09'
Description: 'Dark Watch AI v2.0 Infrastructure'

Parameters:
  Environment:
    Type: String
    Default: production
    AllowedValues: [development, staging, production]

Resources:
  # VPC and Networking
  VPC:
    Type: AWS::EC2::VPC
    Properties:
      CidrBlock: 10.0.0.0/16
      EnableDnsHostnames: true
      EnableDnsSupport: true
      Tags:
        - Key: Name
          Value: !Sub darkwatch-vpc-${Environment}

  # ECS Cluster
  ECSCluster:
    Type: AWS::ECS::Cluster
    Properties:
      ClusterName: !Sub darkwatch-cluster-${Environment}
      CapacityProviders:
        - FARGATE
        - FARGATE_SPOT

  # RDS Database
  DBSubnetGroup:
    Type: AWS::RDS::DBSubnetGroup
    Properties:
      DBSubnetGroupDescription: Subnet group for DarkWatch RDS
      SubnetIds:
        - !Ref PrivateSubnet1
        - !Ref PrivateSubnet2

  Database:
    Type: AWS::RDS::DBInstance
    Properties:
      DBInstanceIdentifier: !Sub darkwatch-db-${Environment}
      DBInstanceClass: db.t3.medium
      Engine: postgres
      EngineVersion: '15.3'
      AllocatedStorage: 100
      StorageType: gp2
      DBName: darkwatch
      MasterUsername: darkwatch
      MasterUserPassword: !Ref DBPassword
      DBSubnetGroupName: !Ref DBSubnetGroup
      VPCSecurityGroups:
        - !Ref DatabaseSecurityGroup

  # Application Load Balancer
  LoadBalancer:
    Type: AWS::ElasticLoadBalancingV2::LoadBalancer
    Properties:
      Name: !Sub darkwatch-alb-${Environment}
      Scheme: internet-facing
      Type: application
      Subnets:
        - !Ref PublicSubnet1
        - !Ref PublicSubnet2
      SecurityGroups:
        - !Ref LoadBalancerSecurityGroup

  # ECS Service
  ECSService:
    Type: AWS::ECS::Service
    Properties:
      ServiceName: !Sub darkwatch-service-${Environment}
      Cluster: !Ref ECSCluster
      TaskDefinition: !Ref TaskDefinition
      DesiredCount: 2
      LaunchType: FARGATE
      NetworkConfiguration:
        AwsvpcConfiguration:
          SecurityGroups:
            - !Ref ApplicationSecurityGroup
          Subnets:
            - !Ref PrivateSubnet1
            - !Ref PrivateSubnet2
          AssignPublicIp: DISABLED
      LoadBalancers:
        - ContainerName: darkwatch
          ContainerPort: 8501
          TargetGroupArn: !Ref TargetGroup

Outputs:
  LoadBalancerDNS:
    Description: DNS name of the load balancer
    Value: !GetAtt LoadBalancer.DNSName
    Export:
      Name: !Sub ${AWS::StackName}-LoadBalancerDNS
```

### Google Cloud Platform

#### Cloud Run Deployment

```bash
# Build and push to Container Registry
gcloud builds submit --tag gcr.io/PROJECT_ID/darkwatch:v2.0

# Deploy to Cloud Run
gcloud run deploy darkwatch \
  --image gcr.io/PROJECT_ID/darkwatch:v2.0 \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --memory 4Gi \
  --cpu 2 \
  --max-instances 10 \
  --set-env-vars APP_ENVIRONMENT=production \
  --set-env-vars DATABASE_URL=postgresql://user:pass@/darkwatch?host=/cloudsql/PROJECT_ID:REGION:INSTANCE
```

#### Kubernetes Deployment

Create `k8s/deployment.yaml`:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: darkwatch-deployment
  labels:
    app: darkwatch
spec:
  replicas: 3
  selector:
    matchLabels:
      app: darkwatch
  template:
    metadata:
      labels:
        app: darkwatch
    spec:
      containers:
      - name: darkwatch
        image: gcr.io/PROJECT_ID/darkwatch:v2.0
        ports:
        - containerPort: 8501
        env:
        - name: APP_ENVIRONMENT
          value: "production"
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: darkwatch-secrets
              key: database-url
        resources:
          requests:
            memory: "2Gi"
            cpu: "1000m"
          limits:
            memory: "4Gi"
            cpu: "2000m"
        livenessProbe:
          httpGet:
            path: /_stcore/health
            port: 8501
          initialDelaySeconds: 60
          periodSeconds: 30
        readinessProbe:
          httpGet:
            path: /_stcore/health
            port: 8501
          initialDelaySeconds: 30
          periodSeconds: 10
---
apiVersion: v1
kind: Service
metadata:
  name: darkwatch-service
spec:
  selector:
    app: darkwatch
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8501
  type: LoadBalancer
```

### Azure Deployment

#### Container Instances

```bash
# Create resource group
az group create --name darkwatch-rg --location eastus

# Create container instance
az container create \
  --resource-group darkwatch-rg \
  --name darkwatch-container \
  --image your-registry.azurecr.io/darkwatch:v2.0 \
  --cpu 2 \
  --memory 4 \
  --ports 8501 \
  --environment-variables \
    APP_ENVIRONMENT=production \
    DATABASE_URL=postgresql://user:pass@server.postgres.database.azure.com:5432/darkwatch \
  --secure-environment-variables \
    TWITTER_BEARER_TOKEN=your-token \
  --restart-policy Always
```

## 🏢 Enterprise Deployment

### High Availability Setup

#### Multi-Region Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Global Load Balancer                   │
├─────────────────────────────────────────────────────────────┤
│  Region 1 (Primary)          │  Region 2 (Secondary)      │
│  ├── Load Balancer           │  ├── Load Balancer         │
│  ├── App Instances (3)       │  ├── App Instances (2)     │
│  ├── Database (Primary)      │  ├── Database (Read Replica)│
│  └── Redis Cluster           │  └── Redis Cluster         │
├─────────────────────────────────────────────────────────────┤
│                    Shared Services                         │
│  ├── Model Storage (S3/GCS)                               │
│  ├── Log Aggregation (ELK)                                │
│  ├── Monitoring (Prometheus/Grafana)                      │
│  └── Secret Management (Vault/KMS)                        │
└─────────────────────────────────────────────────────────────┘
```

#### Kubernetes Production Setup

Create `k8s/production/`:

```yaml
# namespace.yaml
apiVersion: v1
kind: Namespace
metadata:
  name: darkwatch-prod

---
# configmap.yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: darkwatch-config
  namespace: darkwatch-prod
data:
  APP_ENVIRONMENT: "production"
  LOG_LEVEL: "INFO"
  DEFAULT_BATCH_SIZE: "100"
  MAX_WORKERS: "8"

---
# secret.yaml
apiVersion: v1
kind: Secret
metadata:
  name: darkwatch-secrets
  namespace: darkwatch-prod
type: Opaque
data:
  database-url: <base64-encoded-url>
  twitter-token: <base64-encoded-token>
  reddit-credentials: <base64-encoded-json>

---
# deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: darkwatch
  namespace: darkwatch-prod
spec:
  replicas: 5
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 1
      maxUnavailable: 1
  selector:
    matchLabels:
      app: darkwatch
  template:
    metadata:
      labels:
        app: darkwatch
    spec:
      affinity:
        podAntiAffinity:
          preferredDuringSchedulingIgnoredDuringExecution:
          - weight: 100
            podAffinityTerm:
              labelSelector:
                matchExpressions:
                - key: app
                  operator: In
                  values:
                  - darkwatch
              topologyKey: kubernetes.io/hostname
      containers:
      - name: darkwatch
        image: your-registry/darkwatch:v2.0
        ports:
        - containerPort: 8501
        envFrom:
        - configMapRef:
            name: darkwatch-config
        - secretRef:
            name: darkwatch-secrets
        resources:
          requests:
            memory: "4Gi"
            cpu: "2000m"
          limits:
            memory: "8Gi"
            cpu: "4000m"
        volumeMounts:
        - name: model-cache
          mountPath: /app/models
        - name: data-storage
          mountPath: /app/data
      volumes:
      - name: model-cache
        persistentVolumeClaim:
          claimName: model-cache-pvc
      - name: data-storage
        persistentVolumeClaim:
          claimName: data-storage-pvc

---
# hpa.yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: darkwatch-hpa
  namespace: darkwatch-prod
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: darkwatch
  minReplicas: 3
  maxReplicas: 20
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
```

### Database Clustering

#### PostgreSQL High Availability

```yaml
# postgresql-ha.yaml
apiVersion: postgresql.cnpg.io/v1
kind: Cluster
metadata:
  name: darkwatch-postgres
  namespace: darkwatch-prod
spec:
  instances: 3
  
  postgresql:
    parameters:
      max_connections: "200"
      shared_buffers: "256MB"
      effective_cache_size: "1GB"
      work_mem: "4MB"
      maintenance_work_mem: "64MB"
      
  bootstrap:
    initdb:
      database: darkwatch
      owner: darkwatch
      secret:
        name: postgres-credentials
        
  storage:
    size: 500Gi
    storageClass: fast-ssd
    
  monitoring:
    enabled: true
    
  backup:
    retentionPolicy: "30d"
    barmanObjectStore:
      destinationPath: "s3://darkwatch-backups/postgres"
      s3Credentials:
        accessKeyId:
          name: backup-credentials
          key: ACCESS_KEY_ID
        secretAccessKey:
          name: backup-credentials
          key: SECRET_ACCESS_KEY
```

## 📊 Monitoring & Maintenance

### Prometheus Monitoring

Create `monitoring/prometheus.yaml`:

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: prometheus-config
data:
  prometheus.yml: |
    global:
      scrape_interval: 15s
      evaluation_interval: 15s
    
    rule_files:
      - "darkwatch_rules.yml"
    
    scrape_configs:
      - job_name: 'darkwatch'
        static_configs:
          - targets: ['darkwatch-service:8501']
        metrics_path: '/metrics'
        scrape_interval: 30s
        
      - job_name: 'postgres'
        static_configs:
          - targets: ['postgres-exporter:9187']
          
      - job_name: 'redis'
        static_configs:
          - targets: ['redis-exporter:9121']

  darkwatch_rules.yml: |
    groups:
      - name: darkwatch_alerts
        rules:
          - alert: HighThreatVolume
            expr: darkwatch_threats_per_hour > 100
            for: 5m
            labels:
              severity: warning
            annotations:
              summary: "High threat volume detected"
              
          - alert: ModelPerformanceDegraded
            expr: darkwatch_model_accuracy < 0.8
            for: 10m
            labels:
              severity: critical
            annotations:
              summary: "Model performance below threshold"
              
          - alert: DatabaseConnectionFailure
            expr: darkwatch_db_connections_failed > 10
            for: 2m
            labels:
              severity: critical
            annotations:
              summary: "Database connection failures"
```

### Grafana Dashboard

```json
{
  "dashboard": {
    "title": "Dark Watch AI v2.0 Monitoring",
    "panels": [
      {
        "title": "Threat Detection Rate",
        "type": "graph",
        "targets": [
          {
            "expr": "rate(darkwatch_threats_detected_total[5m])",
            "legendFormat": "Threats per second"
          }
        ]
      },
      {
        "title": "Model Performance",
        "type": "singlestat",
        "targets": [
          {
            "expr": "darkwatch_model_accuracy",
            "legendFormat": "Accuracy"
          }
        ]
      },
      {
        "title": "Processing Time",
        "type": "graph",
        "targets": [
          {
            "expr": "histogram_quantile(0.95, darkwatch_processing_time_seconds_bucket)",
            "legendFormat": "95th percentile"
          }
        ]
      }
    ]
  }
}
```

### Automated Backups

Create `scripts/backup.sh`:

```bash
#!/bin/bash
# Automated backup script

BACKUP_DIR="/backups/$(date +%Y%m%d)"
S3_BUCKET="s3://darkwatch-backups"

# Create backup directory
mkdir -p $BACKUP_DIR

# Database backup
pg_dump $DATABASE_URL > $BACKUP_DIR/database.sql

# Model cache backup
tar -czf $BACKUP_DIR/models.tar.gz /app/models/

# Configuration backup
tar -czf $BACKUP_DIR/config.tar.gz /app/config/

# Upload to S3
aws s3 sync $BACKUP_DIR $S3_BUCKET/$(date +%Y%m%d)/

# Cleanup old backups (keep 30 days)
find /backups -type d -mtime +30 -exec rm -rf {} \;

echo "Backup completed: $(date)"
```

## 🔒 Security Considerations

### Network Security

```yaml
# network-policies.yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: darkwatch-network-policy
  namespace: darkwatch-prod
spec:
  podSelector:
    matchLabels:
      app: darkwatch
  policyTypes:
  - Ingress
  - Egress
  ingress:
  - from:
    - namespaceSelector:
        matchLabels:
          name: ingress-nginx
    ports:
    - protocol: TCP
      port: 8501
  egress:
  - to:
    - namespaceSelector:
        matchLabels:
          name: database
    ports:
    - protocol: TCP
      port: 5432
  - to: []
    ports:
    - protocol: TCP
      port: 443  # HTTPS
    - protocol: TCP
      port: 53   # DNS
    - protocol: UDP
      port: 53   # DNS
```

### SSL/TLS Configuration

```nginx
# nginx/ssl.conf
server {
    listen 443 ssl http2;
    server_name darkwatch.yourdomain.com;
    
    ssl_certificate /etc/nginx/ssl/cert.pem;
    ssl_certificate_key /etc/nginx/ssl/key.pem;
    
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512;
    ssl_prefer_server_ciphers off;
    
    add_header Strict-Transport-Security "max-age=63072000" always;
    add_header X-Frame-Options DENY;
    add_header X-Content-Type-Options nosniff;
    
    location / {
        proxy_pass http://darkwatch:8501;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## 🔧 Troubleshooting

### Common Issues

#### 1. Memory Issues

```bash
# Check memory usage
kubectl top pods -n darkwatch-prod

# Increase memory limits
kubectl patch deployment darkwatch -n darkwatch-prod -p '{"spec":{"template":{"spec":{"containers":[{"name":"darkwatch","resources":{"limits":{"memory":"8Gi"}}}]}}}}'

# Enable memory monitoring
kubectl logs -f deployment/darkwatch -n darkwatch-prod | grep -i memory
```

#### 2. Database Connection Issues

```bash
# Check database connectivity
kubectl exec -it deployment/darkwatch -n darkwatch-prod -- python -c "
import psycopg2
conn = psycopg2.connect('$DATABASE_URL')
print('Database connection successful')
"

# Check connection pool
kubectl logs deployment/darkwatch -n darkwatch-prod | grep -i "connection pool"
```

#### 3. Model Loading Issues

```bash
# Check model cache
kubectl exec -it deployment/darkwatch -n darkwatch-prod -- ls -la /app/models/

# Clear model cache
kubectl exec -it deployment/darkwatch -n darkwatch-prod -- rm -rf /app/models/*

# Restart deployment
kubectl rollout restart deployment/darkwatch -n darkwatch-prod
```

### Health Checks

```python
# health_check.py
import requests
import sys
import time

def check_health():
    """Comprehensive health check."""
    checks = {
        'web_interface': 'http://localhost:8501/_stcore/health',
        'api_endpoint': 'http://localhost:8000/health',
        'database': 'http://localhost:8501/api/health/database',
        'models': 'http://localhost:8501/api/health/models'
    }
    
    results = {}
    for name, url in checks.items():
        try:
            response = requests.get(url, timeout=10)
            results[name] = response.status_code == 200
        except Exception as e:
            results[name] = False
            print(f"Health check failed for {name}: {e}")
    
    if all(results.values()):
        print("All health checks passed")
        return 0
    else:
        print("Some health checks failed:", results)
        return 1

if __name__ == "__main__":
    sys.exit(check_health())
```

### Performance Tuning

```bash
# scripts/performance_tune.sh
#!/bin/bash

echo "Optimizing Dark Watch AI v2.0 performance..."

# CPU optimization
export OMP_NUM_THREADS=8
export MKL_NUM_THREADS=8
export TOKENIZERS_PARALLELISM=false

# Memory optimization
export PYTORCH_CUDA_ALLOC_CONF=max_split_size_mb:512
export TRANSFORMERS_CACHE=/tmp/transformers_cache

# Database optimization
psql $DATABASE_URL -c "
VACUUM ANALYZE;
REINDEX DATABASE darkwatch;
UPDATE pg_settings SET setting = '256MB' WHERE name = 'shared_buffers';
"

# Clear caches
echo 3 > /proc/sys/vm/drop_caches

echo "Performance tuning completed"
```

---

This deployment guide provides comprehensive instructions for deploying Dark Watch AI v2.0 across various environments. Choose the deployment strategy that best fits your infrastructure requirements and security policies.