# 📘 Complete Setup Guide

## Quick Start (5 Minutes)

### For Testing Without API Keys

```bash
# 1. Install Python 3.8+
python --version

# 2. Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run dashboard
streamlit run app.py
```

The system will automatically use **mock data** for demonstration!

## Complete Setup with Real Data

### Step 1: Get API Keys (15-30 minutes)

#### AlienVault OTX API Key

1. Visit [https://otx.alienvault.com/](https://otx.alienvault.com/)
2. Create a free account or sign in
3. Go to Settings → API Integration
4. Copy your API key

**Benefits**: 
- Real-time threat intelligence
- Malware indicators
- Attack campaigns
- Free tier: 10,000 requests/month

#### AbuseIPDB API Key

1. Visit [https://www.abuseipdb.com/](https://www.abuseipdb.com/)
2. Register for a free account
3. Go to Account → API
4. Generate an API key

**Benefits**:
- IP reputation data
- Abuse reports
- Blacklisted IPs
- Free tier: 1,000 requests/day

#### Kaggle API Credentials

1. Visit [https://www.kaggle.com/](https://www.kaggle.com/)
2. Sign in or create account
3. Go to Account → API → Create New API Token
4. Download `kaggle.json`
5. Extract username and key from the file

**Benefits**:
- Historical attack datasets
- Multiple data sources
- Free access

### Step 2: Configure Environment

Create `.env` file in project root:

```env
# AlienVault OTX
OTX_API_KEY=your_otx_key_here

# AbuseIPDB
ABUSEIPDB_API_KEY=your_abuseipdb_key_here

# Kaggle
KAGGLE_USERNAME=your_username
KAGGLE_KEY=your_key_here

# Optional
OPENAI_API_KEY=optional_for_nlp_summaries
UPDATE_INTERVAL=6
```

### Step 3: Install Dependencies

```bash
# Core dependencies
pip install -r requirements.txt

# Optional: For Prophet forecasting (advanced)
pip install prophet
```

**Note**: Prophet is optional. If installation fails, the system will use alternative models.

### Step 4: Test Data Collection

```bash
# Test each collector individually
python data_collectors/otx_collector.py
python data_collectors/abuseipdb_collector.py
python data_collectors/kaggle_collector.py
```

You should see:
- ✅ API connections successful
- ✅ Data collected and cached
- ✅ CSV files in `data/` directory

### Step 5: Run Initial Data Pipeline

```bash
python data_pipeline.py --mode once
```

This will:
1. Collect data from all sources
2. Process and unify the data
3. Train ML models
4. Generate initial reports

**Expected time**: 5-15 minutes depending on data volume

### Step 6: Launch Dashboard

```bash
streamlit run app.py
```

Dashboard opens at: `http://localhost:8501`

## Troubleshooting

### Issue: Import Error for OTXv2

```bash
pip install OTXv2
```

### Issue: Kaggle Authentication Failed

Place `kaggle.json` in:
- **Windows**: `C:\Users\<username>\.kaggle\`
- **Linux/Mac**: `~/.kaggle/`

Or use environment variables as shown above.

### Issue: Prophet Installation Fails

The system works without Prophet! It will use Random Forest and Linear Regression instead.

To install Prophet on Windows:
```bash
pip install pystan==2.19.1.1
pip install prophet
```

### Issue: Streamlit Port Already in Use

```bash
streamlit run app.py --server.port 8502
```

### Issue: No Module Named 'config'

Ensure you're in the project root directory:
```bash
cd "Cyber Threat Intelligence & Attack Trend Dashboard"
python -c "import config; print('Config loaded successfully')"
```

## Advanced Configuration

### Custom Data Sources

Edit `config.py` to add custom Kaggle datasets:

```python
KAGGLE_DATASETS = [
    'CoralineAda/cyberattacks-on-businesses',
    'teamincribo/cyber-security-attacks',
    'your-custom-dataset/name'
]
```

### Adjust Update Frequency

In `.env`:
```env
UPDATE_INTERVAL=3  # Update every 3 hours
```

Or in `config.py`:
```python
UPDATE_INTERVAL = 3
```

### Custom Attack Types

Edit `config.py`:

```python
ATTACK_TYPES = [
    'Phishing',
    'Ransomware',
    'DDoS',
    'Malware',
    'Your Custom Type'
]
```

### Modify Prediction Parameters

Edit `config.py`:

```python
PREDICTION_DAYS = 60  # Forecast 60 days ahead
TRAIN_TEST_SPLIT = 0.8  # 80% training, 20% testing
```

## Production Deployment

### Using Systemd (Linux)

Create `/etc/systemd/system/threat-dashboard.service`:

```ini
[Unit]
Description=Cyber Threat Intelligence Dashboard
After=network.target

[Service]
Type=simple
User=your-user
WorkingDirectory=/path/to/dashboard
ExecStart=/path/to/venv/bin/streamlit run app.py
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable threat-dashboard
sudo systemctl start threat-dashboard
```

### Using PM2 (Node.js Process Manager)

```bash
npm install -g pm2
pm2 start "streamlit run app.py" --name threat-dashboard
pm2 save
pm2 startup
```

### Using Docker

Create `Dockerfile`:

```dockerfile
FROM python:3.9-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Expose Streamlit port
EXPOSE 8501

# Health check
HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health || exit 1

# Run application
CMD ["streamlit", "run", "app.py", "--server.address", "0.0.0.0"]
```

Build and run:
```bash
docker build -t threat-dashboard .
docker run -p 8501:8501 --env-file .env threat-dashboard
```

### Using Docker Compose

Create `docker-compose.yml`:

```yaml
version: '3.8'

services:
  dashboard:
    build: .
    ports:
      - "8501:8501"
    env_file:
      - .env
    volumes:
      - ./data:/app/data
      - ./cache:/app/cache
      - ./models:/app/models
    restart: unless-stopped
    
  pipeline:
    build: .
    command: python data_pipeline.py --mode schedule --interval 6
    env_file:
      - .env
    volumes:
      - ./data:/app/data
      - ./cache:/app/cache
      - ./models:/app/models
    restart: unless-stopped
```

Run:
```bash
docker-compose up -d
```

## Scheduled Data Updates

### Windows Task Scheduler

1. Open Task Scheduler
2. Create Basic Task
3. Name: "Threat Data Pipeline"
4. Trigger: Daily at specific time
5. Action: Start a program
   - Program: `C:\path\to\venv\Scripts\python.exe`
   - Arguments: `data_pipeline.py --mode once`
   - Start in: `C:\path\to\dashboard`

### Linux Cron

```bash
crontab -e
```

Add:
```bash
# Run every 6 hours
0 */6 * * * cd /path/to/dashboard && /path/to/venv/bin/python data_pipeline.py --mode once

# Run daily at 2 AM
0 2 * * * cd /path/to/dashboard && /path/to/venv/bin/python data_pipeline.py --mode once
```

### Python Scheduler (Recommended)

Just run:
```bash
python data_pipeline.py --mode schedule --interval 6
```

Keep this running in the background using systemd, PM2, or Docker.

## Performance Optimization

### For Large Datasets

Edit `config.py`:

```python
# Limit data collection
OTX_PULSE_LIMIT = 50  # Reduce from 100
ABUSEIPDB_LIMIT = 5000  # Reduce from 10000

# Increase cache age
MAX_CACHE_AGE = 48  # hours
```

### Database Storage (Optional)

For production use, consider using PostgreSQL or MongoDB instead of CSV files:

```python
# In config.py
USE_DATABASE = True
DB_CONNECTION_STRING = "postgresql://user:pass@localhost/threatdb"
```

Then modify data collectors to save to database instead of CSV.

## Monitoring and Logging

### Check Pipeline Logs

```bash
tail -f pipeline.log
```

### Monitor Dashboard

```bash
streamlit run app.py --server.port 8501 --logger.level debug
```

### Set Up Alerts

Create `alerts.py` to send notifications on critical events:

```python
import smtplib
from email.message import EmailMessage

def send_alert(subject, body):
    msg = EmailMessage()
    msg['Subject'] = subject
    msg['From'] = 'alerts@yourdomain.com'
    msg['To'] = 'soc@yourdomain.com'
    msg.set_content(body)
    
    with smtplib.SMTP('smtp.gmail.com', 587) as smtp:
        smtp.starttls()
        smtp.login('user', 'password')
        smtp.send_message(msg)
```

## Data Backup

### Backup Script

Create `backup.sh`:

```bash
#!/bin/bash
DATE=$(date +%Y%m%d)
tar -czf "backup_$DATE.tar.gz" data/ cache/ models/
# Upload to cloud storage
aws s3 cp "backup_$DATE.tar.gz" s3://your-bucket/backups/
```

### Automated Backups

Add to cron:
```bash
0 0 * * * /path/to/backup.sh
```

## Security Hardening

### Enable Authentication

Install streamlit-authenticator:
```bash
pip install streamlit-authenticator
```

Add to `app.py`:
```python
import streamlit_authenticator as stauth

# Configure authentication
authenticator = stauth.Authenticate(
    credentials,
    'dashboard',
    'auth',
    cookie_expiry_days=30
)

name, authentication_status, username = authenticator.login('Login', 'main')

if authentication_status:
    # Show dashboard
    main()
elif authentication_status == False:
    st.error('Username/password is incorrect')
```

### SSL/HTTPS

Use reverse proxy (nginx):

```nginx
server {
    listen 443 ssl;
    server_name your-domain.com;
    
    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;
    
    location / {
        proxy_pass http://localhost:8501;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

## Getting Help

1. **Check logs**: `pipeline.log`, Streamlit console output
2. **Test components**: Run individual collector scripts
3. **Verify API keys**: Check `.env` file
4. **Review documentation**: `README.md`, inline code comments
5. **Mock data mode**: Works without any API keys for testing

## Next Steps

Once setup is complete:

1. ✅ Explore all dashboard views
2. ✅ Run data pipeline in schedule mode
3. ✅ Customize configurations
4. ✅ Set up automated backups
5. ✅ Configure alerts and monitoring
6. ✅ Deploy to production environment

**Congratulations! Your Cyber Threat Intelligence Dashboard is ready! 🎉**
