"""
AlienVault OTX (Open Threat Exchange) Data Collector
Collects threat intelligence data from AlienVault OTX API
"""
import pandas as pd
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Optional
import logging

try:
    from OTXv2 import OTXv2, IndicatorTypes
except ImportError:
    logging.warning("OTXv2 not installed. Some features may not work.")
    OTXv2 = None

from config import OTX_API_KEY, DATA_DIR, OTX_PULSE_LIMIT

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class OTXCollector:
    """Collector for AlienVault OTX threat intelligence data"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize OTX Collector
        
        Args:
            api_key: AlienVault OTX API key
        """
        self.api_key = api_key or OTX_API_KEY
        self.otx = None
        
        if self.api_key:
            try:
                self.otx = OTXv2(self.api_key)
                logger.info("OTX Collector initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize OTX: {e}")
        else:
            logger.warning("No OTX API key provided. Using mock data mode.")
    
    def collect_pulses(self, days: int = 7, limit: int = None) -> pd.DataFrame:
        """
        Collect threat pulses from OTX
        
        Args:
            days: Number of days to look back
            limit: Maximum number of pulses to collect
            
        Returns:
            DataFrame with pulse information
        """
        limit = limit or OTX_PULSE_LIMIT
        
        if not self.otx:
            logger.warning("OTX not initialized, generating mock data")
            return self._generate_mock_pulses(days, limit)
        
        try:
            pulses_data = []
            modified_since = (datetime.now() - timedelta(days=days)).isoformat()
            
            logger.info(f"Collecting pulses from last {days} days...")
            pulses = self.otx.getall(modified_since=modified_since, limit=limit)
            
            for pulse in pulses:
                pulse_info = {
                    'pulse_id': pulse.get('id', ''),
                    'name': pulse.get('name', ''),
                    'description': pulse.get('description', ''),
                    'created': pulse.get('created', ''),
                    'modified': pulse.get('modified', ''),
                    'author_name': pulse.get('author_name', ''),
                    'tags': ','.join(pulse.get('tags', [])),
                    'references': ','.join(pulse.get('references', [])),
                    'targeted_countries': ','.join(pulse.get('targeted_countries', [])),
                    'industries': ','.join(pulse.get('industries', [])),
                    'attack_ids': ','.join([a.get('id', '') for a in pulse.get('attack_ids', [])]),
                    'malware_families': ','.join([m.get('display_name', '') for m in pulse.get('malware_families', [])]),
                    'indicator_count': pulse.get('indicator_count', 0)
                }
                pulses_data.append(pulse_info)
            
            df = pd.DataFrame(pulses_data)
            logger.info(f"Collected {len(df)} pulses from OTX")
            
            # Save to cache
            self._save_to_cache(df, 'otx_pulses')
            
            return df
            
        except Exception as e:
            logger.error(f"Error collecting OTX pulses: {e}")
            return self._generate_mock_pulses(days, limit)
    
    def collect_indicators(self, pulse_ids: List[str] = None) -> pd.DataFrame:
        """
        Collect indicators from specific pulses
        
        Args:
            pulse_ids: List of pulse IDs to collect indicators from
            
        Returns:
            DataFrame with indicator information
        """
        if not self.otx:
            return self._generate_mock_indicators()
        
        try:
            indicators_data = []
            
            if not pulse_ids:
                # Get recent pulses
                pulses = self.otx.getall(limit=50)
                pulse_ids = [p['id'] for p in pulses]
            
            for pulse_id in pulse_ids[:10]:  # Limit to avoid rate limiting
                try:
                    pulse = self.otx.get_pulse_details(pulse_id)
                    for indicator in pulse.get('indicators', []):
                        indicator_info = {
                            'pulse_id': pulse_id,
                            'indicator': indicator.get('indicator', ''),
                            'type': indicator.get('type', ''),
                            'created': indicator.get('created', ''),
                            'title': pulse.get('name', ''),
                            'description': indicator.get('description', '')
                        }
                        indicators_data.append(indicator_info)
                except Exception as e:
                    logger.warning(f"Error collecting indicators for pulse {pulse_id}: {e}")
            
            df = pd.DataFrame(indicators_data)
            logger.info(f"Collected {len(df)} indicators from OTX")
            
            self._save_to_cache(df, 'otx_indicators')
            
            return df
            
        except Exception as e:
            logger.error(f"Error collecting OTX indicators: {e}")
            return self._generate_mock_indicators()
    
    def _generate_mock_pulses(self, days: int, limit: int) -> pd.DataFrame:
        """Generate mock pulse data for testing"""
        import random
        
        attack_types = ['Phishing', 'Ransomware', 'DDoS', 'Malware', 'APT']
        countries = ['CN', 'RU', 'US', 'IR', 'KP', 'BR', 'IN', 'VN']
        industries = ['Financial', 'Healthcare', 'Government', 'Technology', 'Retail']
        
        mock_data = []
        for i in range(min(limit, 100)):
            date = datetime.now() - timedelta(days=random.randint(0, days))
            mock_data.append({
                'pulse_id': f'mock_pulse_{i}',
                'name': f'{random.choice(attack_types)} Campaign {i}',
                'description': f'Mock threat intelligence pulse {i}',
                'created': date.isoformat(),
                'modified': date.isoformat(),
                'author_name': f'Analyst_{random.randint(1, 10)}',
                'tags': ','.join(random.sample(attack_types, k=random.randint(1, 3))),
                'references': '',
                'targeted_countries': ','.join(random.sample(countries, k=random.randint(1, 3))),
                'industries': ','.join(random.sample(industries, k=random.randint(1, 2))),
                'attack_ids': '',
                'malware_families': random.choice(['Emotet', 'TrickBot', 'Ryuk', 'Cobalt Strike', '']),
                'indicator_count': random.randint(10, 500)
            })
        
        df = pd.DataFrame(mock_data)
        self._save_to_cache(df, 'otx_pulses_mock')
        return df
    
    def _generate_mock_indicators(self) -> pd.DataFrame:
        """Generate mock indicator data for testing"""
        import random
        
        indicator_types = ['IPv4', 'domain', 'URL', 'FileHash-SHA256', 'email']
        
        mock_data = []
        for i in range(200):
            mock_data.append({
                'pulse_id': f'mock_pulse_{random.randint(0, 50)}',
                'indicator': f'mock_indicator_{i}',
                'type': random.choice(indicator_types),
                'created': (datetime.now() - timedelta(days=random.randint(0, 30))).isoformat(),
                'title': f'Threat Campaign {random.randint(1, 20)}',
                'description': f'Mock indicator {i}'
            })
        
        df = pd.DataFrame(mock_data)
        self._save_to_cache(df, 'otx_indicators_mock')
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
    collector = OTXCollector()
    pulses = collector.collect_pulses(days=7)
    print(f"Collected {len(pulses)} pulses")
    print(pulses.head())
