# 🛡️ Cyber Threat Intelligence & Attack Trend Dashboard

A comprehensive, real-time cyber threat intelligence platform that collects, analyzes, and visualizes global cyber attack data from multiple authoritative sources including AlienVault OTX, AbuseIPDB, and Kaggle datasets.

![Dashboard](https://img.shields.io/badge/Dashboard-Streamlit-FF4B4B)
![Python](https://img.shields.io/badge/Python-3.8+-blue)
![License](https://img.shields.io/badge/License-MIT-green)

## 🌟 Features

### Data Collection
- **AlienVault OTX Integration**: Real-time threat intelligence from Open Threat Exchange
- **AbuseIPDB Integration**: IP abuse reports and blacklist data
- **Kaggle Datasets**: Historical cyber attack data for trend analysis
- **Auto-updating Pipeline**: Scheduled data collection and processing

### Analytics & Visualization
- **Attack Type Analysis**: Phishing, Ransomware, DDoS, Malware, and more
- **Geographic Intelligence**: Interactive world map showing attack origins
- **Industry Targeting**: Sector-specific threat analysis
- **Time Series Trends**: Daily, weekly, and monthly attack patterns
- **Severity Classification**: Critical, High, Medium, Low threat categorization

### Machine Learning
- **Predictive Models**: Random Forest and Linear Regression for attack forecasting
- **Prophet Integration**: Advanced time series forecasting (optional)
- **Anomaly Detection**: Identifies unusual attack patterns
- **30-60 Day Forecasts**: Predict future attack volumes with confidence intervals

### Dashboard Interface
- **Real-time Updates**: Auto-refreshing data display
- **Interactive Visualizations**: Plotly-powered charts and maps
- **Multiple Views**: Overview, Attack Analysis, Geographic, Industry, Predictions
- **SOC-Ready**: Designed for Security Operations Center analysts

## 📋 Prerequisites

- Python 3.8 or higher
- API Keys (optional but recommended):
  - AlienVault OTX API Key ([Get it here](https://otx.alienvault.com/))
  - AbuseIPDB API Key ([Get it here](https://www.abuseipdb.com/))
  - Kaggle API Credentials ([Get it here](https://www.kaggle.com/docs/api))

## 🚀 Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd "Cyber Threat Intelligence & Attack Trend Dashboard"
```

### 2. Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API Keys

Copy the example environment file and add your API keys:

```bash
cp .env.example .env
```

Edit `.env` file with your credentials:

```env
# AlienVault OTX API Key
OTX_API_KEY=your_otx_api_key_here

# AbuseIPDB API Key
ABUSEIPDB_API_KEY=your_abuseipdb_api_key_here

# Kaggle API Credentials
KAGGLE_USERNAME=your_kaggle_username
KAGGLE_KEY=your_kaggle_key

# Optional: OpenAI API for NLP Summaries
OPENAI_API_KEY=your_openai_api_key_here
```

**Note**: The system works with mock data if API keys are not provided, perfect for testing!

## 💻 Usage

### Running the Dashboard

```bash
streamlit run app.py
```

The dashboard will open in your browser at `http://localhost:8501`

### Running the Data Pipeline

#### One-time Run
```bash
python data_pipeline.py --mode once
```

#### Scheduled Updates
```bash
python data_pipeline.py --mode schedule --interval 6
```

This will run the pipeline every 6 hours, collecting fresh data and retraining models.

### Testing Individual Components

```bash
# Test OTX Collector
python data_collectors/otx_collector.py

# Test AbuseIPDB Collector
python data_collectors/abuseipdb_collector.py

# Test Kaggle Collector
python data_collectors/kaggle_collector.py

# Test Data Processor
python data_processing/data_processor.py

# Test ML Predictor
python ml_models/predictor.py
```

## 📊 Dashboard Views

### 1. Overview Dashboard
- **Key Metrics**: Total attacks, unique types, countries, critical threats
- **Attack Trends**: Time series with 7-day moving average
- **Severity Distribution**: Pie chart of threat levels

### 2. Attack Analysis
- **Top Attack Types**: Bar chart of most common attacks
- **Temporal Analysis**: Attack type distribution over time
- **Detailed Statistics**: Comprehensive data tables

### 3. Geographic Analysis
- **Global Threat Map**: Choropleth map showing attack origins
- **Top Countries**: Bar chart of most active attack sources
- **Regional Insights**: Country-specific threat intelligence

### 4. Industry Analysis
- **Sector Targeting**: Which industries are most attacked
- **Risk Profiles**: Industry-specific risk scores
- **Trend Analysis**: Industry targeting patterns over time

### 5. Predictive Analytics
- **ML Models**: Random Forest, Linear Regression, Prophet (optional)
- **Forecasts**: 7-60 day predictions with confidence intervals
- **Anomaly Detection**: Identifies unusual attack spikes
- **Model Performance**: RMSE, R², and accuracy metrics

## 🏗️ Project Structure

```
Cyber Threat Intelligence & Attack Trend Dashboard/
├── app.py                          # Main Streamlit dashboard
├── config.py                       # Configuration settings
├── data_pipeline.py                # Automated data pipeline
├── requirements.txt                # Python dependencies
├── .env.example                    # Environment variables template
├── README.md                       # This file
│
├── data_collectors/                # Data collection modules
│   ├── __init__.py
│   ├── otx_collector.py           # AlienVault OTX integration
│   ├── abuseipdb_collector.py     # AbuseIPDB integration
│   └── kaggle_collector.py        # Kaggle datasets integration
│
├── data_processing/                # Data processing modules
│   ├── __init__.py
│   ├── data_processor.py          # Data transformation
│   └── data_aggregator.py         # Data aggregation
│
├── ml_models/                      # Machine learning models
│   ├── __init__.py
│   └── predictor.py               # Prediction models
│
├── data/                          # Data storage (auto-created)
│   ├── kaggle/                    # Kaggle datasets
│   └── *.csv                      # Cached data files
│
├── cache/                         # Cache directory (auto-created)
└── models/                        # Trained ML models (auto-created)
```

## 🔧 Configuration

Edit `config.py` to customize:

- **Data Collection Settings**: Update intervals, limits, confidence thresholds
- **Attack Categories**: Add or modify attack type classifications
- **Industry Sectors**: Customize industry categories
- **Prediction Parameters**: Adjust forecast periods, model parameters
- **Visualization Settings**: Modify colors, themes, map styles

## 🤖 Machine Learning Models

### Random Forest Regressor
- **Best for**: Short to medium-term predictions
- **Pros**: Handles non-linear patterns, robust to outliers
- **Features**: Day of week, month, rolling averages, lag features

### Linear Regression
- **Best for**: Baseline predictions and trend analysis
- **Pros**: Fast training, interpretable
- **Features**: Time-based features and rolling statistics

### Prophet (Optional)
- **Best for**: Long-term forecasting with seasonality
- **Pros**: Handles holidays, multiple seasonality patterns
- **Requires**: `pip install prophet`

### Anomaly Detection
- **Method**: Z-score based statistical analysis
- **Threshold**: 3 standard deviations (configurable)
- **Use case**: Identifies unusual attack spikes for investigation

## 📈 Real-World Applications

### For Security Operations Centers (SOCs)
- Real-time threat monitoring
- Attack trend identification
- Resource allocation planning
- Incident response prioritization

### For Government CERT Teams
- National threat landscape visualization
- Cross-border attack tracking
- Sector-specific risk assessment
- Strategic defense planning

### For Security Researchers
- Threat intelligence analysis
- Attack pattern research
- Predictive model validation
- Academic studies and publications

### For Organizations
- Risk assessment and management
- Cybersecurity budget justification
- Compliance reporting
- Executive dashboards

## 🛠️ Troubleshooting

### No Data Appearing
- Check API keys in `.env` file
- Ensure internet connectivity
- Run data pipeline manually: `python data_pipeline.py --mode once`
- System works with mock data if APIs are unavailable

### Module Import Errors
```bash
pip install --upgrade -r requirements.txt
```

### Streamlit Port Already in Use
```bash
streamlit run app.py --server.port 8502
```

### Prophet Installation Issues (Optional)
```bash
# Windows
pip install pystan==2.19.1.1
pip install prophet

# Linux/Mac
pip install prophet
```

If Prophet fails, the system will use alternative models automatically.

## 🔒 Security Considerations

- **API Keys**: Never commit `.env` file to version control
- **Data Privacy**: Ensure compliance with data protection regulations
- **Network Security**: Use HTTPS for API communications
- **Access Control**: Implement authentication for production deployments
- **Data Retention**: Configure appropriate data retention policies

## 🚀 Deployment

### Local Development
```bash
streamlit run app.py
```

### Production Deployment

#### Using Streamlit Cloud
1. Push code to GitHub
2. Connect to [Streamlit Cloud](https://streamlit.io/cloud)
3. Add secrets in dashboard settings
4. Deploy

#### Using Docker
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8501
CMD ["streamlit", "run", "app.py"]
```

#### Using Heroku
```bash
heroku create your-app-name
git push heroku main
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit pull requests or open issues for:

- New data sources integration
- Additional visualization types
- Improved ML models
- Bug fixes
- Documentation improvements

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **AlienVault OTX**: For open threat intelligence data
- **AbuseIPDB**: For IP abuse reports and blacklist data
- **Kaggle**: For cyber attack datasets
- **Streamlit**: For the amazing dashboard framework
- **Plotly**: For interactive visualizations
- **scikit-learn**: For machine learning capabilities

## 📧 Support

For questions, issues, or suggestions:
- Open an issue on GitHub
- Check existing documentation
- Review troubleshooting section

## 🔮 Future Enhancements

- [ ] Natural Language threat summaries using GPT
- [ ] Email/Slack notifications for critical threats
- [ ] Integration with SIEM systems
- [ ] Export capabilities (PDF, Excel)
- [ ] User authentication and role-based access
- [ ] Historical data comparison
- [ ] Threat actor tracking
- [ ] Vulnerability correlation
- [ ] Custom alert rules
- [ ] Multi-language support

## 📊 Performance Metrics

- **Data Processing**: Handles 100K+ records efficiently
- **Prediction Speed**: Sub-second forecasts
- **Dashboard Response**: <2 seconds for most views
- **Update Frequency**: Configurable (default: 6 hours)
- **Data Retention**: Configurable (default: 2 years)

---

**Built with ❤️ for the cybersecurity community**

*Helping organizations visualize and understand cyber threats globally*
