# 🏢 Enterprise Deployment Guide

## Overview
This guide covers deploying the Threat Intelligence Platform at enterprise scale for national cybersecurity operations or large organizations.

---

## 🎯 Deployment Architectures

### 1. Small Organization (100-500 endpoints)
```
Single Server Deployment
├── Application Server (4 vCPU, 16GB RAM)
│   ├── Streamlit Dashboard
│   ├── Data Collection Services
│   ├── ML Models
│   └── Alert System
├── Database (PostgreSQL / TimescaleDB)
└── Cache (Redis - optional)

Estimated Cost: $200-500/month
```

### 2. Medium Enterprise (500-5000 endpoints)
```
Multi-Server Deployment
├── Web Tier (Load Balanced)
│   ├── Streamlit Instance 1
│   └── Streamlit Instance 2
├── Application Tier
│   ├── Data Collection Workers (3x)
│   ├── ML Processing (2x)
│   └── Alert Manager
├── Data Tier
│   ├── TimescaleDB Cluster (Primary + Replica)
│   ├── Redis Cluster
│   └── Elasticsearch
└── Storage
    ├── S3/MinIO (raw data, logs)
    └── Backup System

Estimated Cost: $2,000-5,000/month
```

### 3. Large Enterprise / National (5000+ endpoints)
```
Cloud-Native Kubernetes Deployment
├── Kubernetes Cluster (Multi-AZ)
│   ├── Dashboard Pods (5+ replicas)
│   ├── API Gateway (Kong/Nginx)
│   ├── Data Collection Pods (20+ workers)
│   ├── ML Pipeline (Kubeflow)
│   ├── Stream Processing (Kafka + Flink)
│   └── Alert Manager (HA)
├── Managed Services
│   ├── RDS/Aurora (Database)
│   ├── ElastiCache (Redis)
│   ├── Elasticsearch Service
│   ├── S3 (Object Storage)
│   └── CloudWatch/Prometheus (Monitoring)
├── Security
│   ├── WAF (Web Application Firewall)
│   ├── Secret Manager
│   └── IAM/RBAC
└── CDN (CloudFront/Cloudflare)

Estimated Cost: $10,000-50,000+/month
```

---

## 🐳 Docker Deployment

### Dockerfile
```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Create necessary directories
RUN mkdir -p data cache models logs

# Expose ports
EXPOSE 8501

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:8501/_stcore/health || exit 1

# Run application
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

### docker-compose.yml
```yaml
version: '3.8'

services:
  dashboard:
    build: .
    ports:
      - "8501:8501"
    environment:
      - OTX_API_KEY=${OTX_API_KEY}
      - ABUSEIPDB_API_KEY=${ABUSEIPDB_API_KEY}
      - KAGGLE_USERNAME=${KAGGLE_USERNAME}
      - KAGGLE_KEY=${KAGGLE_KEY}
      - DATABASE_URL=postgresql://user:pass@db:5432/threats
      - REDIS_URL=redis://redis:6379
    volumes:
      - ./data:/app/data
      - ./logs:/app/logs
    depends_on:
      - db
      - redis
    restart: unless-stopped

  db:
    image: timescale/timescaledb:latest-pg15
    environment:
      - POSTGRES_DB=threats
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=secure_password
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"
    restart: unless-stopped

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    restart: unless-stopped

  worker:
    build: .
    command: python data_pipeline.py --mode schedule --interval 6
    environment:
      - OTX_API_KEY=${OTX_API_KEY}
      - ABUSEIPDB_API_KEY=${ABUSEIPDB_API_KEY}
      - KAGGLE_USERNAME=${KAGGLE_USERNAME}
      - KAGGLE_KEY=${KAGGLE_KEY}
      - DATABASE_URL=postgresql://user:pass@db:5432/threats
    volumes:
      - ./data:/app/data
      - ./logs:/app/logs
    depends_on:
      - db
    restart: unless-stopped

volumes:
  postgres_data:
  redis_data:
```

### Quick Docker Deployment
```bash
# Build and run
docker-compose up -d

# View logs
docker-compose logs -f dashboard

# Scale workers
docker-compose up -d --scale worker=3

# Stop
docker-compose down
```

---

## ☸️ Kubernetes Deployment

### namespace.yaml
```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: threat-intel
```

### deployment.yaml
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: tip-dashboard
  namespace: threat-intel
spec:
  replicas: 3
  selector:
    matchLabels:
      app: tip-dashboard
  template:
    metadata:
      labels:
        app: tip-dashboard
    spec:
      containers:
      - name: dashboard
        image: your-registry/tip-dashboard:latest
        ports:
        - containerPort: 8501
        env:
        - name: OTX_API_KEY
          valueFrom:
            secretKeyRef:
              name: api-keys
              key: otx-api-key
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: database
              key: url
        resources:
          requests:
            memory: "1Gi"
            cpu: "500m"
          limits:
            memory: "2Gi"
            cpu: "1000m"
        livenessProbe:
          httpGet:
            path: /_stcore/health
            port: 8501
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /_stcore/health
            port: 8501
          initialDelaySeconds: 10
          periodSeconds: 5
```

### service.yaml
```yaml
apiVersion: v1
kind: Service
metadata:
  name: tip-dashboard
  namespace: threat-intel
spec:
  selector:
    app: tip-dashboard
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8501
  type: LoadBalancer
```

### ingress.yaml
```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: tip-ingress
  namespace: threat-intel
  annotations:
    cert-manager.io/cluster-issuer: letsencrypt-prod
spec:
  tls:
  - hosts:
    - tip.yourdomain.com
    secretName: tip-tls
  rules:
  - host: tip.yourdomain.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: tip-dashboard
            port:
              number: 80
```

### Deploy to Kubernetes
```bash
# Create namespace
kubectl apply -f namespace.yaml

# Create secrets
kubectl create secret generic api-keys \
  --from-literal=otx-api-key=$OTX_API_KEY \
  --from-literal=abuseipdb-api-key=$ABUSEIPDB_API_KEY \
  -n threat-intel

kubectl create secret generic database \
  --from-literal=url=$DATABASE_URL \
  -n threat-intel

# Deploy application
kubectl apply -f deployment.yaml
kubectl apply -f service.yaml
kubectl apply -f ingress.yaml

# Check status
kubectl get pods -n threat-intel
kubectl get svc -n threat-intel

# View logs
kubectl logs -f deployment/tip-dashboard -n threat-intel

# Scale
kubectl scale deployment tip-dashboard --replicas=5 -n threat-intel
```

---

## 🔐 Security Hardening

### 1. Authentication & Authorization
```python
# Add to app.py
import streamlit_authenticator as stauth

# User credentials (use database in production)
users = {
    'usernames': {
        'analyst1': {
            'name': 'SOC Analyst',
            'password': 'hashed_password',  # bcrypt hash
            'role': 'analyst'
        },
        'admin': {
            'name': 'Administrator',
            'password': 'hashed_password',
            'role': 'admin'
        }
    }
}

authenticator = stauth.Authenticate(
    users,
    'threat_intel_platform',
    'random_signature_key',
    cookie_expiry_days=1
)

name, authentication_status, username = authenticator.login('Login', 'main')

if authentication_status:
    authenticator.logout('Logout', 'sidebar')
    st.sidebar.title(f'Welcome {name}')
    
    # Role-based access
    if users['usernames'][username]['role'] == 'admin':
        # Show admin features
        pass
    else:
        # Show analyst features
        pass
elif authentication_status == False:
    st.error('Username/password is incorrect')
elif authentication_status == None:
    st.warning('Please enter your username and password')
```

### 2. API Key Management
```python
# Use secret management service
import boto3

def get_api_key(key_name):
    """Fetch API key from AWS Secrets Manager"""
    client = boto3.client('secretsmanager')
    response = client.get_secret_value(SecretId=key_name)
    return response['SecretString']

# In config.py
OTX_API_KEY = get_api_key('prod/tip/otx-api-key')
```

### 3. Network Security
```yaml
# kubernetes-network-policy.yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: tip-network-policy
  namespace: threat-intel
spec:
  podSelector:
    matchLabels:
      app: tip-dashboard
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
    - podSelector:
        matchLabels:
          app: database
    ports:
    - protocol: TCP
      port: 5432
  - to:
    - namespaceSelector: {}
    ports:
    - protocol: TCP
      port: 443  # External APIs
```

---

## 📊 Monitoring & Observability

### Prometheus Metrics
```python
# Add to app.py
from prometheus_client import Counter, Histogram, Gauge, start_http_server

# Metrics
threat_counter = Counter('threats_detected_total', 'Total threats detected')
alert_counter = Counter('alerts_generated_total', 'Total alerts generated', ['severity'])
processing_time = Histogram('data_processing_seconds', 'Time spent processing data')
active_threats = Gauge('active_threats_current', 'Current active threats')

# Start metrics server
start_http_server(8000)

# Instrument code
with processing_time.time():
    process_data()

threat_counter.inc()
alert_counter.labels(severity='critical').inc()
```

### Grafana Dashboard
```json
{
  "dashboard": {
    "title": "Threat Intelligence Platform",
    "panels": [
      {
        "title": "Threats Detected",
        "targets": [
          {
            "expr": "rate(threats_detected_total[5m])"
          }
        ]
      },
      {
        "title": "Alert Distribution",
        "targets": [
          {
            "expr": "sum by (severity) (rate(alerts_generated_total[5m]))"
          }
        ]
      }
    ]
  }
}
```

### Logging Configuration
```python
# logging_config.py
import logging
from logging.handlers import RotatingFileHandler, SysLogHandler

def setup_logging():
    """Configure production logging"""
    
    # Root logger
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)
    
    # Console handler (for Docker logs)
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_format = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    console_handler.setFormatter(console_format)
    
    # File handler (rotating)
    file_handler = RotatingFileHandler(
        'logs/tip.log',
        maxBytes=10*1024*1024,  # 10MB
        backupCount=5
    )
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(console_format)
    
    # Syslog handler (for centralized logging)
    syslog_handler = SysLogHandler(address='/dev/log')
    syslog_handler.setLevel(logging.WARNING)
    
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    logger.addHandler(syslog_handler)
    
    return logger
```

---

## 🔄 CI/CD Pipeline

### GitHub Actions (.github/workflows/deploy.yml)
```yaml
name: Build and Deploy

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
        pip install pytest pytest-cov
    
    - name: Run tests
      run: pytest --cov=. tests/
    
    - name: Lint
      run: |
        pip install flake8
        flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics

  build:
    needs: test
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Build Docker image
      run: docker build -t tip-dashboard:${{ github.sha }} .
    
    - name: Push to registry
      run: |
        echo ${{ secrets.DOCKER_PASSWORD }} | docker login -u ${{ secrets.DOCKER_USERNAME }} --password-stdin
        docker tag tip-dashboard:${{ github.sha }} yourorg/tip-dashboard:latest
        docker push yourorg/tip-dashboard:latest

  deploy:
    needs: build
    runs-on: ubuntu-latest
    
    steps:
    - name: Deploy to Kubernetes
      uses: azure/k8s-deploy@v1
      with:
        manifests: |
          k8s/deployment.yaml
          k8s/service.yaml
        images: |
          yourorg/tip-dashboard:${{ github.sha }}
        kubectl-version: 'latest'
```

---

## 📈 Scaling Guidelines

### Horizontal Scaling
```yaml
# horizontal-pod-autoscaler.yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: tip-dashboard-hpa
  namespace: threat-intel
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: tip-dashboard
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

### Database Optimization
```sql
-- Create indexes for performance
CREATE INDEX idx_threats_date ON threats(date DESC);
CREATE INDEX idx_threats_severity ON threats(severity);
CREATE INDEX idx_threats_country ON threats(country);
CREATE INDEX idx_threats_attack_type ON threats(attack_type);

-- Create materialized view for dashboards
CREATE MATERIALIZED VIEW daily_threat_summary AS
SELECT 
    DATE_TRUNC('day', date) as day,
    COUNT(*) as total_threats,
    COUNT(*) FILTER (WHERE severity = 'Critical') as critical_count,
    attack_type,
    country
FROM threats
GROUP BY day, attack_type, country;

-- Refresh materialized view (schedule hourly)
REFRESH MATERIALIZED VIEW CONCURRENTLY daily_threat_summary;
```

---

## 🚨 Disaster Recovery

### Backup Strategy
```bash
#!/bin/bash
# backup.sh

DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/backups"

# Database backup
pg_dump -h localhost -U user threats | gzip > $BACKUP_DIR/db_backup_$DATE.sql.gz

# Data files backup
tar -czf $BACKUP_DIR/data_backup_$DATE.tar.gz ./data

# Configuration backup
tar -czf $BACKUP_DIR/config_backup_$DATE.tar.gz .env config.py

# Upload to S3
aws s3 cp $BACKUP_DIR/ s3://tip-backups/ --recursive

# Cleanup old backups (keep 30 days)
find $BACKUP_DIR -mtime +30 -delete
```

### Restore Procedure
```bash
#!/bin/bash
# restore.sh

BACKUP_FILE=$1

# Restore database
gunzip < $BACKUP_FILE | psql -h localhost -U user threats

# Verify restoration
psql -h localhost -U user threats -c "SELECT COUNT(*) FROM threats;"
```

---

## 📋 Compliance & Audit

### Audit Logging
```python
# audit_log.py
import logging
from datetime import datetime

audit_logger = logging.getLogger('audit')

def log_user_action(username, action, resource, result):
    """Log user actions for compliance"""
    audit_logger.info({
        'timestamp': datetime.now().isoformat(),
        'username': username,
        'action': action,
        'resource': resource,
        'result': result,
        'ip_address': get_client_ip()
    })

# Usage
log_user_action('analyst1', 'VIEW', 'critical_alerts', 'SUCCESS')
```

### Compliance Reports
```python
def generate_compliance_report(start_date, end_date):
    """Generate compliance report for auditors"""
    report = {
        'period': f"{start_date} to {end_date}",
        'total_threats_detected': count_threats(start_date, end_date),
        'alerts_generated': count_alerts(start_date, end_date),
        'mean_time_to_detect': calculate_mttd(),
        'mean_time_to_respond': calculate_mttr(),
        'user_actions': get_audit_logs(start_date, end_date),
        'system_uptime': calculate_uptime(),
        'data_retention_compliance': verify_data_retention()
    }
    return report
```

---

## 🎓 Training & Documentation

### Onboarding Checklist
- [ ] Platform access credentials
- [ ] Dashboard navigation training
- [ ] Alert response procedures
- [ ] Escalation protocols
- [ ] API documentation review
- [ ] Hands-on lab exercises

### Standard Operating Procedures (SOPs)
1. **Daily Operations**: Daily checks, data validation
2. **Incident Response**: Alert handling, escalation
3. **Maintenance**: Updates, backups, monitoring
4. **Troubleshooting**: Common issues, solutions

---

## 📞 Support & Escalation

### Support Tiers
- **Tier 1**: End users (SOC analysts)
- **Tier 2**: Platform administrators
- **Tier 3**: Development team
- **Tier 4**: Vendor support (API providers)

### Escalation Matrix
| Severity | Response Time | Escalation |
|----------|---------------|------------|
| P1 (Critical) | 15 minutes | Immediate to Tier 3 |
| P2 (High) | 2 hours | Tier 2 within 1 hour |
| P3 (Medium) | 1 business day | Tier 2 if not resolved |
| P4 (Low) | 3 business days | Standard support |

---

*Enterprise Deployment Guide v1.0*  
*Last Updated: October 23, 2025*  
*Status: Production Ready* ✅
