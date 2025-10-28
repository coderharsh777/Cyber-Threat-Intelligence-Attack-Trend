"""
Kaggle Dataset Collector
Downloads and processes cyber attack datasets from Kaggle
"""
import pandas as pd
import os
import zipfile
from pathlib import Path
from datetime import datetime
import logging
from typing import List, Optional

from config import KAGGLE_USERNAME, KAGGLE_KEY, DATA_DIR, KAGGLE_DATASETS

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class KaggleCollector:
    """Collector for Kaggle cyber attack datasets"""
    
    def __init__(self, username: Optional[str] = None, key: Optional[str] = None):
        """
        Initialize Kaggle Collector
        
        Args:
            username: Kaggle username
            key: Kaggle API key
        """
        self.username = username or KAGGLE_USERNAME
        self.key = key or KAGGLE_KEY
        self.kaggle_available = False
        
        # Set up Kaggle credentials
        if self.username and self.key:
            os.environ['KAGGLE_USERNAME'] = self.username
            os.environ['KAGGLE_KEY'] = self.key
            
            try:
                from kaggle.api.kaggle_api_extended import KaggleApi
                self.api = KaggleApi()
                self.api.authenticate()
                self.kaggle_available = True
                logger.info("Kaggle Collector initialized successfully")
            except Exception as e:
                logger.warning(f"Failed to initialize Kaggle API: {e}")
                self.api = None
        else:
            logger.warning("No Kaggle credentials provided. Using mock data mode.")
            self.api = None
    
    def download_dataset(self, dataset: str, force: bool = False) -> Path:
        """
        Download a dataset from Kaggle
        
        Args:
            dataset: Dataset identifier (e.g., 'owner/dataset-name')
            force: Force re-download even if exists
            
        Returns:
            Path to downloaded dataset directory
        """
        if not self.kaggle_available:
            logger.warning("Kaggle API not available, using mock data")
            return self._create_mock_dataset(dataset)
        
        try:
            dataset_dir = DATA_DIR / 'kaggle' / dataset.replace('/', '_')
            dataset_dir.mkdir(parents=True, exist_ok=True)
            
            # Check if already downloaded
            if not force and list(dataset_dir.glob('*.csv')):
                logger.info(f"Dataset {dataset} already exists, skipping download")
                return dataset_dir
            
            logger.info(f"Downloading dataset: {dataset}")
            self.api.dataset_download_files(dataset, path=str(dataset_dir), unzip=True)
            logger.info(f"Downloaded dataset to {dataset_dir}")
            
            return dataset_dir
            
        except Exception as e:
            logger.error(f"Error downloading dataset {dataset}: {e}")
            return self._create_mock_dataset(dataset)
    
    def collect_cyber_attacks_data(self, datasets: List[str] = None) -> pd.DataFrame:
        """
        Collect and combine cyber attack data from multiple Kaggle datasets
        
        Args:
            datasets: List of dataset identifiers
            
        Returns:
            Combined DataFrame with attack data
        """
        datasets = datasets or KAGGLE_DATASETS
        all_data = []
        
        for dataset in datasets:
            try:
                dataset_dir = self.download_dataset(dataset)
                
                # Find and read CSV files
                csv_files = list(dataset_dir.glob('*.csv'))
                
                for csv_file in csv_files:
                    logger.info(f"Reading {csv_file.name}")
                    df = pd.read_csv(csv_file)
                    df['source_dataset'] = dataset
                    df['source_file'] = csv_file.name
                    all_data.append(df)
                    
            except Exception as e:
                logger.error(f"Error processing dataset {dataset}: {e}")
                continue
        
        if all_data:
            combined_df = pd.concat(all_data, ignore_index=True)
            logger.info(f"Combined {len(combined_df)} records from {len(all_data)} files")
            
            # Save combined data
            self._save_to_cache(combined_df, 'kaggle_combined')
            
            return combined_df
        else:
            logger.warning("No data collected from Kaggle, generating mock data")
            return self._generate_mock_cyber_attacks()
    
    def _create_mock_dataset(self, dataset: str) -> Path:
        """Create mock dataset directory with sample data"""
        dataset_dir = DATA_DIR / 'kaggle_mock' / dataset.replace('/', '_')
        dataset_dir.mkdir(parents=True, exist_ok=True)
        
        # Check if mock data already exists
        mock_file = dataset_dir / 'cyber_attacks_mock.csv'
        if not mock_file.exists():
            mock_df = self._generate_mock_cyber_attacks()
            mock_df.to_csv(mock_file, index=False)
            logger.info(f"Created mock dataset at {mock_file}")
        
        return dataset_dir
    
    def _generate_mock_cyber_attacks(self) -> pd.DataFrame:
        """Generate mock cyber attack data for testing"""
        import random
        import numpy as np
        
        attack_types = ['Phishing', 'Ransomware', 'DDoS', 'Malware', 'Data Breach', 
                       'SQL Injection', 'XSS', 'Brute Force', 'Zero Day', 'APT']
        
        countries = ['United States', 'China', 'Russia', 'Brazil', 'India', 
                    'Germany', 'United Kingdom', 'France', 'Japan', 'South Korea',
                    'Iran', 'North Korea', 'Vietnam', 'Ukraine', 'Turkey']
        
        industries = ['Financial Services', 'Healthcare', 'Government', 'Technology',
                     'Retail', 'Energy', 'Manufacturing', 'Education', 
                     'Telecommunications', 'Transportation']
        
        severities = ['Low', 'Medium', 'High', 'Critical']
        
        # Generate data for 2 years with varying frequency
        start_date = datetime(2022, 1, 1)
        end_date = datetime.now()
        date_range = pd.date_range(start=start_date, end=end_date, freq='D')
        
        mock_data = []
        for date in date_range:
            # Generate multiple attacks per day
            num_attacks = random.randint(5, 30)
            
            for _ in range(num_attacks):
                # Add trend: more attacks in recent months
                month_factor = 1 + (date.month / 24)
                if random.random() < 0.7 * month_factor:
                    mock_data.append({
                        'date': date.strftime('%Y-%m-%d'),
                        'timestamp': date.strftime('%Y-%m-%d %H:%M:%S'),
                        'attack_type': random.choice(attack_types),
                        'source_country': random.choice(countries),
                        'target_country': random.choice(countries),
                        'source_ip': f'{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}',
                        'target_ip': f'{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}',
                        'target_industry': random.choice(industries),
                        'severity': random.choice(severities),
                        'impact_score': random.randint(1, 10),
                        'detected': random.choice([True, False]),
                        'mitigated': random.choice([True, False]),
                        'response_time_hours': round(random.uniform(0.1, 48), 2),
                        'estimated_loss_usd': random.randint(1000, 10000000) if random.random() < 0.3 else 0,
                        'affected_systems': random.randint(1, 1000),
                        'data_compromised_records': random.randint(0, 1000000) if random.random() < 0.4 else 0
                    })
        
        df = pd.DataFrame(mock_data)
        logger.info(f"Generated {len(df)} mock cyber attack records")
        
        self._save_to_cache(df, 'kaggle_cyber_attacks_mock')
        
        return df
    
    def _save_to_cache(self, df: pd.DataFrame, filename: str):
        """Save dataframe to cache"""
        try:
            cache_path = DATA_DIR / f'{filename}_{datetime.now().strftime("%Y%m%d")}.csv'
            df.to_csv(cache_path, index=False)
            logger.info(f"Saved data to {cache_path}")
        except Exception as e:
            logger.error(f"Error saving to cache: {e}")


if __name__ == "__main__":
    # Test the collector
    collector = KaggleCollector()
    data = collector.collect_cyber_attacks_data()
    print(f"Collected {len(data)} cyber attack records")
    print(data.head())
    print("\nColumns:", data.columns.tolist())
    print("\nAttack types:", data['attack_type'].value_counts())
