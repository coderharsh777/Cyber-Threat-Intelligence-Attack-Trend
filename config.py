"""
Configuration settings for the Cyber Threat Intelligence Dashboard
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Base paths
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / 'data'
CACHE_DIR = BASE_DIR / 'cache'
MODELS_DIR = BASE_DIR / 'models'

# Create directories if they don't exist
DATA_DIR.mkdir(exist_ok=True)
CACHE_DIR.mkdir(exist_ok=True)
MODELS_DIR.mkdir(exist_ok=True)

# API Configuration
OTX_API_KEY = os.getenv('OTX_API_KEY', '')
ABUSEIPDB_API_KEY = os.getenv('ABUSEIPDB_API_KEY', '')
KAGGLE_USERNAME = os.getenv('KAGGLE_USERNAME', '')
KAGGLE_KEY = os.getenv('KAGGLE_KEY', '')
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')

# Data Collection Settings
UPDATE_INTERVAL = int(os.getenv('UPDATE_INTERVAL', 6))  # hours
MAX_CACHE_AGE = 24  # hours

# AlienVault OTX Settings
OTX_PULSE_LIMIT = 100
OTX_INDICATORS_LIMIT = 1000

# AbuseIPDB Settings
ABUSEIPDB_LIMIT = 10000
ABUSEIPDB_CONFIDENCE_MIN = 50

# Kaggle Dataset Settings
KAGGLE_DATASETS = [
    'CoralineAda/cyberattacks-on-businesses',
    'teamincribo/cyber-security-attacks'
]

# Attack Type Categories
ATTACK_TYPES = [
    'Phishing',
    'Ransomware',
    'DDoS',
    'Malware',
    'Data Breach',
    'SQL Injection',
    'XSS',
    'Brute Force',
    'Zero Day',
    'APT'
]

# Industry Sectors
INDUSTRY_SECTORS = [
    'Financial Services',
    'Healthcare',
    'Government',
    'Technology',
    'Retail',
    'Energy',
    'Manufacturing',
    'Education',
    'Telecommunications',
    'Other'
]

# Dashboard Configuration
DASHBOARD_TITLE = "Cyber Threat Intelligence & Attack Trend Dashboard"
DASHBOARD_ICON = "🛡️"
THEME = {
    'primary_color': '#FF4B4B',
    'background_color': '#0E1117',
    'secondary_background_color': '#262730',
    'text_color': '#FAFAFA'
}

# ML Model Parameters
PREDICTION_DAYS = 30
TRAIN_TEST_SPLIT = 0.8
MODEL_RETRAIN_INTERVAL = 7  # days

# Visualization Settings
MAP_STYLE = 'carto-darkmatter'
COLOR_SCALE = 'Reds'
