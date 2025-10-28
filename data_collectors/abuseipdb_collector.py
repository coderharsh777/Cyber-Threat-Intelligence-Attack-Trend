"""
AbuseIPDB Data Collector
Collects IP abuse reports and blacklist data
"""
import pandas as pd
import requests
import json
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import logging
import time

from config import ABUSEIPDB_API_KEY, DATA_DIR, ABUSEIPDB_LIMIT, ABUSEIPDB_CONFIDENCE_MIN

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AbuseIPDBCollector:
    """Collector for AbuseIPDB threat data"""
    
    BASE_URL = "https://api.abuseipdb.com/api/v2"
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize AbuseIPDB Collector
        
        Args:
            api_key: AbuseIPDB API key
        """
        self.api_key = api_key or ABUSEIPDB_API_KEY
        self.headers = {
            'Key': self.api_key,
            'Accept': 'application/json'
        }
        
        if self.api_key:
            logger.info("AbuseIPDB Collector initialized successfully")
        else:
            logger.warning("No AbuseIPDB API key provided. Using mock data mode.")
    
    def collect_blacklist(self, confidence_minimum: int = None, limit: int = None) -> pd.DataFrame:
        """
        Collect blacklisted IPs from AbuseIPDB
        
        Args:
            confidence_minimum: Minimum confidence score (0-100)
            limit: Maximum number of IPs to retrieve
            
        Returns:
            DataFrame with blacklisted IP information
        """
        confidence_minimum = confidence_minimum or ABUSEIPDB_CONFIDENCE_MIN
        limit = limit or ABUSEIPDB_LIMIT
        
        if not self.api_key:
            logger.warning("AbuseIPDB not initialized, generating mock data")
            return self._generate_mock_blacklist(limit)
        
        try:
            endpoint = f"{self.BASE_URL}/blacklist"
            params = {
                'confidenceMinimum': confidence_minimum,
                'limit': min(limit, 10000)  # API limit
            }
            
            logger.info(f"Collecting blacklist from AbuseIPDB (confidence >= {confidence_minimum})...")
            response = requests.get(endpoint, headers=self.headers, params=params, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                blacklist = data.get('data', [])
                
                df = pd.DataFrame(blacklist)
                logger.info(f"Collected {len(df)} blacklisted IPs from AbuseIPDB")
                
                # Save to cache
                self._save_to_cache(df, 'abuseipdb_blacklist')
                
                return df
            else:
                logger.error(f"AbuseIPDB API error: {response.status_code} - {response.text}")
                return self._generate_mock_blacklist(limit)
                
        except Exception as e:
            logger.error(f"Error collecting AbuseIPDB blacklist: {e}")
            return self._generate_mock_blacklist(limit)
    
    def check_ip(self, ip_address: str, max_age_days: int = 90) -> Dict:
        """
        Check details for a specific IP address
        
        Args:
            ip_address: IP address to check
            max_age_days: Maximum age of reports to include
            
        Returns:
            Dictionary with IP information
        """
        if not self.api_key:
            return self._generate_mock_ip_info(ip_address)
        
        try:
            endpoint = f"{self.BASE_URL}/check"
            params = {
                'ipAddress': ip_address,
                'maxAgeInDays': max_age_days,
                'verbose': True
            }
            
            response = requests.get(endpoint, headers=self.headers, params=params, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                return data.get('data', {})
            else:
                logger.error(f"AbuseIPDB check IP error: {response.status_code}")
                return self._generate_mock_ip_info(ip_address)
                
        except Exception as e:
            logger.error(f"Error checking IP {ip_address}: {e}")
            return self._generate_mock_ip_info(ip_address)
    
    def collect_reports(self, days: int = 7) -> pd.DataFrame:
        """
        Collect recent abuse reports
        
        Args:
            days: Number of days to look back
            
        Returns:
            DataFrame with report information
        """
        if not self.api_key:
            return self._generate_mock_reports(days)
        
        try:
            # Note: This requires specific API access
            # For now, we'll use the blacklist as a proxy for reports
            blacklist_df = self.collect_blacklist()
            
            if not blacklist_df.empty:
                # Transform blacklist data to report-like format
                reports_data = []
                for _, row in blacklist_df.head(100).iterrows():
                    reports_data.append({
                        'ip_address': row.get('ipAddress', ''),
                        'country_code': row.get('countryCode', ''),
                        'abuse_confidence_score': row.get('abuseConfidenceScore', 0),
                        'total_reports': row.get('totalReports', 0),
                        'last_reported_at': row.get('lastReportedAt', ''),
                        'usage_type': row.get('usageType', ''),
                        'isp': row.get('isp', ''),
                        'domain': row.get('domain', '')
                    })
                
                df = pd.DataFrame(reports_data)
                logger.info(f"Collected {len(df)} reports from AbuseIPDB")
                
                self._save_to_cache(df, 'abuseipdb_reports')
                
                return df
            else:
                return self._generate_mock_reports(days)
                
        except Exception as e:
            logger.error(f"Error collecting AbuseIPDB reports: {e}")
            return self._generate_mock_reports(days)
    
    def _generate_mock_blacklist(self, limit: int) -> pd.DataFrame:
        """Generate mock blacklist data for testing"""
        import random
        
        countries = ['CN', 'RU', 'US', 'BR', 'IN', 'VN', 'KR', 'IR', 'UA', 'TH']
        usage_types = ['Data Center/Web Hosting/Transit', 'ISP', 'Corporate', 'Education', 'Government']
        
        mock_data = []
        for i in range(min(limit, 500)):
            mock_data.append({
                'ipAddress': f'{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}',
                'countryCode': random.choice(countries),
                'abuseConfidenceScore': random.randint(50, 100),
                'totalReports': random.randint(1, 100),
                'lastReportedAt': (datetime.now() - timedelta(days=random.randint(0, 30))).isoformat(),
                'usageType': random.choice(usage_types),
                'isp': f'ISP_{random.randint(1, 50)}',
                'domain': f'domain{random.randint(1, 100)}.com'
            })
        
        df = pd.DataFrame(mock_data)
        self._save_to_cache(df, 'abuseipdb_blacklist_mock')
        return df
    
    def _generate_mock_reports(self, days: int) -> pd.DataFrame:
        """Generate mock report data for testing"""
        import random
        
        countries = ['CN', 'RU', 'US', 'BR', 'IN', 'VN', 'KR', 'IR']
        
        mock_data = []
        for i in range(200):
            date = datetime.now() - timedelta(days=random.randint(0, days))
            mock_data.append({
                'ip_address': f'{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}',
                'country_code': random.choice(countries),
                'abuse_confidence_score': random.randint(50, 100),
                'total_reports': random.randint(1, 50),
                'last_reported_at': date.isoformat(),
                'usage_type': 'Data Center/Web Hosting/Transit',
                'isp': f'ISP_{random.randint(1, 30)}',
                'domain': f'domain{random.randint(1, 50)}.com'
            })
        
        df = pd.DataFrame(mock_data)
        self._save_to_cache(df, 'abuseipdb_reports_mock')
        return df
    
    def _generate_mock_ip_info(self, ip_address: str) -> Dict:
        """Generate mock IP information"""
        import random
        
        countries = ['CN', 'RU', 'US', 'BR', 'IN']
        
        return {
            'ipAddress': ip_address,
            'isPublic': True,
            'ipVersion': 4,
            'isWhitelisted': False,
            'abuseConfidenceScore': random.randint(0, 100),
            'countryCode': random.choice(countries),
            'usageType': 'Data Center/Web Hosting/Transit',
            'isp': f'ISP_{random.randint(1, 50)}',
            'domain': f'domain{random.randint(1, 100)}.com',
            'totalReports': random.randint(0, 50),
            'numDistinctUsers': random.randint(0, 20),
            'lastReportedAt': datetime.now().isoformat()
        }
    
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
    collector = AbuseIPDBCollector()
    blacklist = collector.collect_blacklist()
    print(f"Collected {len(blacklist)} blacklisted IPs")
    print(blacklist.head())
