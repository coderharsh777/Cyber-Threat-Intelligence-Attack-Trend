"""
Data Processing Module
Processes and transforms raw threat intelligence data
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import logging
import pycountry

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ThreatDataProcessor:
    """Processes and transforms threat intelligence data"""
    
    def __init__(self):
        """Initialize the data processor"""
        self.country_map = self._build_country_map()
    
    def _build_country_map(self) -> Dict:
        """Build mapping of country codes to full names"""
        country_map = {}
        for country in pycountry.countries:
            country_map[country.alpha_2] = country.name
            country_map[country.alpha_3] = country.name
            country_map[country.name.lower()] = country.name
        
        # Add common variations
        country_map.update({
            'us': 'United States',
            'usa': 'United States',
            'uk': 'United Kingdom',
            'cn': 'China',
            'ru': 'Russia',
            'kr': 'Korea, Republic of',
            'south korea': 'Korea, Republic of',
            'north korea': "Korea, Democratic People's Republic of"
        })
        
        return country_map
    
    def process_otx_data(self, otx_df: pd.DataFrame) -> pd.DataFrame:
        """
        Process AlienVault OTX data
        
        Args:
            otx_df: Raw OTX DataFrame
            
        Returns:
            Processed DataFrame
        """
        try:
            if otx_df.empty:
                return otx_df
            
            df = otx_df.copy()
            
            # Parse dates
            if 'created' in df.columns:
                df['created'] = pd.to_datetime(df['created'], errors='coerce')
            if 'modified' in df.columns:
                df['modified'] = pd.to_datetime(df['modified'], errors='coerce')
            
            # Extract attack types from tags
            if 'tags' in df.columns:
                df['attack_types'] = df['tags'].apply(self._extract_attack_types)
            
            # Normalize countries
            if 'targeted_countries' in df.columns:
                df['targeted_countries_normalized'] = df['targeted_countries'].apply(
                    lambda x: self._normalize_countries(str(x))
                )
            
            # Extract industries
            if 'industries' in df.columns:
                df['industries_normalized'] = df['industries'].apply(
                    lambda x: self._normalize_industries(str(x))
                )
            
            logger.info(f"Processed {len(df)} OTX records")
            
            return df
            
        except Exception as e:
            logger.error(f"Error processing OTX data: {e}")
            return otx_df
    
    def process_abuseipdb_data(self, abuse_df: pd.DataFrame) -> pd.DataFrame:
        """
        Process AbuseIPDB data
        
        Args:
            abuse_df: Raw AbuseIPDB DataFrame
            
        Returns:
            Processed DataFrame
        """
        try:
            if abuse_df.empty:
                return abuse_df
            
            df = abuse_df.copy()
            
            # Parse dates
            date_columns = ['last_reported_at', 'lastReportedAt']
            for col in date_columns:
                if col in df.columns:
                    df[col] = pd.to_datetime(df[col], errors='coerce')
                    df['date'] = df[col].dt.date
            
            # Normalize country codes
            if 'countryCode' in df.columns:
                df['country'] = df['countryCode'].apply(
                    lambda x: self.country_map.get(str(x).lower(), str(x))
                )
            elif 'country_code' in df.columns:
                df['country'] = df['country_code'].apply(
                    lambda x: self.country_map.get(str(x).lower(), str(x))
                )
            
            # Categorize confidence scores
            if 'abuseConfidenceScore' in df.columns:
                df['threat_level'] = df['abuseConfidenceScore'].apply(self._categorize_threat_level)
            elif 'abuse_confidence_score' in df.columns:
                df['threat_level'] = df['abuse_confidence_score'].apply(self._categorize_threat_level)
            
            logger.info(f"Processed {len(df)} AbuseIPDB records")
            
            return df
            
        except Exception as e:
            logger.error(f"Error processing AbuseIPDB data: {e}")
            return abuse_df
    
    def process_kaggle_data(self, kaggle_df: pd.DataFrame) -> pd.DataFrame:
        """
        Process Kaggle cyber attack data
        
        Args:
            kaggle_df: Raw Kaggle DataFrame
            
        Returns:
            Processed DataFrame
        """
        try:
            if kaggle_df.empty:
                return kaggle_df
            
            df = kaggle_df.copy()
            
            # Parse dates
            date_columns = ['date', 'timestamp', 'Date', 'Timestamp']
            for col in date_columns:
                if col in df.columns:
                    df['date_parsed'] = pd.to_datetime(df[col], errors='coerce')
                    break
            
            if 'date_parsed' in df.columns:
                df['year'] = df['date_parsed'].dt.year
                df['month'] = df['date_parsed'].dt.month
                df['year_month'] = df['date_parsed'].dt.to_period('M')
            
            # Normalize attack types
            attack_type_columns = ['attack_type', 'Attack Type', 'type', 'Type']
            for col in attack_type_columns:
                if col in df.columns:
                    df['attack_type_normalized'] = df[col].apply(self._normalize_attack_type)
                    break
            
            # Normalize countries
            for col in ['source_country', 'Source Country', 'Country', 'country']:
                if col in df.columns:
                    df['source_country_normalized'] = df[col].apply(
                        lambda x: self.country_map.get(str(x).lower(), str(x))
                    )
                    break
            
            for col in ['target_country', 'Target Country']:
                if col in df.columns:
                    df['target_country_normalized'] = df[col].apply(
                        lambda x: self.country_map.get(str(x).lower(), str(x))
                    )
                    break
            
            # Normalize industries
            for col in ['target_industry', 'Industry', 'industry', 'Sector']:
                if col in df.columns:
                    df['industry_normalized'] = df[col].apply(self._normalize_industry)
                    break
            
            logger.info(f"Processed {len(df)} Kaggle records")
            
            return df
            
        except Exception as e:
            logger.error(f"Error processing Kaggle data: {e}")
            return kaggle_df
    
    def _extract_attack_types(self, tags: str) -> List[str]:
        """Extract attack types from tags"""
        if pd.isna(tags) or tags == '':
            return []
        
        attack_keywords = {
            'phishing': 'Phishing',
            'ransomware': 'Ransomware',
            'ddos': 'DDoS',
            'malware': 'Malware',
            'apt': 'APT',
            'trojan': 'Malware',
            'botnet': 'Botnet',
            'exploit': 'Exploit',
            'sql': 'SQL Injection',
            'xss': 'XSS',
            'brute': 'Brute Force'
        }
        
        tags_lower = str(tags).lower()
        found_types = []
        
        for keyword, attack_type in attack_keywords.items():
            if keyword in tags_lower:
                found_types.append(attack_type)
        
        return found_types if found_types else ['Other']
    
    def _normalize_countries(self, countries_str: str) -> List[str]:
        """Normalize country codes/names"""
        if pd.isna(countries_str) or countries_str == '':
            return []
        
        countries = [c.strip() for c in str(countries_str).split(',')]
        normalized = []
        
        for country in countries:
            country_lower = country.lower()
            if country_lower in self.country_map:
                normalized.append(self.country_map[country_lower])
            elif len(country) > 0:
                normalized.append(country)
        
        return normalized
    
    def _normalize_industries(self, industries_str: str) -> List[str]:
        """Normalize industry names"""
        if pd.isna(industries_str) or industries_str == '':
            return []
        
        industries = [i.strip() for i in str(industries_str).split(',')]
        
        industry_map = {
            'finance': 'Financial Services',
            'financial': 'Financial Services',
            'banking': 'Financial Services',
            'health': 'Healthcare',
            'medical': 'Healthcare',
            'gov': 'Government',
            'government': 'Government',
            'tech': 'Technology',
            'it': 'Technology',
            'retail': 'Retail',
            'energy': 'Energy',
            'manufacturing': 'Manufacturing',
            'education': 'Education',
            'telecom': 'Telecommunications'
        }
        
        normalized = []
        for industry in industries:
            industry_lower = industry.lower()
            matched = False
            for key, value in industry_map.items():
                if key in industry_lower:
                    normalized.append(value)
                    matched = True
                    break
            if not matched and len(industry) > 0:
                normalized.append(industry)
        
        return normalized
    
    def _normalize_attack_type(self, attack_type: str) -> str:
        """Normalize attack type names"""
        if pd.isna(attack_type):
            return 'Other'
        
        attack_type_str = str(attack_type).lower()
        
        type_map = {
            'phish': 'Phishing',
            'ransom': 'Ransomware',
            'ddos': 'DDoS',
            'dos': 'DDoS',
            'malware': 'Malware',
            'virus': 'Malware',
            'trojan': 'Malware',
            'worm': 'Malware',
            'breach': 'Data Breach',
            'leak': 'Data Breach',
            'sql': 'SQL Injection',
            'injection': 'SQL Injection',
            'xss': 'XSS',
            'script': 'XSS',
            'brute': 'Brute Force',
            'force': 'Brute Force',
            'zero': 'Zero Day',
            'apt': 'APT',
            'mitm': 'Man-in-the-Middle',
            'social': 'Social Engineering'
        }
        
        for key, value in type_map.items():
            if key in attack_type_str:
                return value
        
        return attack_type if attack_type else 'Other'
    
    def _normalize_industry(self, industry: str) -> str:
        """Normalize industry names"""
        if pd.isna(industry):
            return 'Other'
        
        industry_str = str(industry).lower()
        
        industry_map = {
            'finance': 'Financial Services',
            'financial': 'Financial Services',
            'banking': 'Financial Services',
            'bank': 'Financial Services',
            'health': 'Healthcare',
            'medical': 'Healthcare',
            'hospital': 'Healthcare',
            'gov': 'Government',
            'government': 'Government',
            'public': 'Government',
            'tech': 'Technology',
            'it': 'Technology',
            'software': 'Technology',
            'retail': 'Retail',
            'shop': 'Retail',
            'commerce': 'Retail',
            'energy': 'Energy',
            'oil': 'Energy',
            'power': 'Energy',
            'manufacturing': 'Manufacturing',
            'factory': 'Manufacturing',
            'education': 'Education',
            'school': 'Education',
            'university': 'Education',
            'telecom': 'Telecommunications',
            'communication': 'Telecommunications',
            'transport': 'Transportation',
            'logistics': 'Transportation'
        }
        
        for key, value in industry_map.items():
            if key in industry_str:
                return value
        
        return industry if industry else 'Other'
    
    def _categorize_threat_level(self, score: float) -> str:
        """Categorize threat level based on confidence score"""
        try:
            score = float(score)
            if score >= 90:
                return 'Critical'
            elif score >= 70:
                return 'High'
            elif score >= 50:
                return 'Medium'
            else:
                return 'Low'
        except:
            return 'Unknown'
    
    def merge_all_sources(self, otx_df: pd.DataFrame, abuse_df: pd.DataFrame, 
                         kaggle_df: pd.DataFrame) -> pd.DataFrame:
        """
        Merge and harmonize data from all sources
        
        Args:
            otx_df: Processed OTX DataFrame
            abuse_df: Processed AbuseIPDB DataFrame
            kaggle_df: Processed Kaggle DataFrame
            
        Returns:
            Unified DataFrame
        """
        try:
            unified_records = []
            
            # Process OTX data
            if not otx_df.empty:
                for _, row in otx_df.iterrows():
                    attack_types = row.get('attack_types', [])
                    if not isinstance(attack_types, list):
                        attack_types = []
                    
                    for attack_type in (attack_types if attack_types else ['Other']):
                        unified_records.append({
                            'date': pd.to_datetime(row.get('created', datetime.now())),
                            'source': 'OTX',
                            'attack_type': attack_type,
                            'country': 'Unknown',
                            'industry': 'Unknown',
                            'severity': 'Medium',
                            'threat_score': 50
                        })
            
            # Process AbuseIPDB data
            if not abuse_df.empty:
                for _, row in abuse_df.iterrows():
                    unified_records.append({
                        'date': pd.to_datetime(row.get('last_reported_at', row.get('lastReportedAt', datetime.now()))),
                        'source': 'AbuseIPDB',
                        'attack_type': 'Network Attack',
                        'country': row.get('country', 'Unknown'),
                        'industry': 'Unknown',
                        'severity': row.get('threat_level', 'Medium'),
                        'threat_score': row.get('abuseConfidenceScore', row.get('abuse_confidence_score', 50))
                    })
            
            # Process Kaggle data
            if not kaggle_df.empty:
                for _, row in kaggle_df.iterrows():
                    unified_records.append({
                        'date': pd.to_datetime(row.get('date_parsed', row.get('date', datetime.now()))),
                        'source': 'Kaggle',
                        'attack_type': row.get('attack_type_normalized', row.get('attack_type', 'Other')),
                        'country': row.get('source_country_normalized', row.get('source_country', 'Unknown')),
                        'industry': row.get('industry_normalized', row.get('target_industry', 'Unknown')),
                        'severity': row.get('severity', 'Medium'),
                        'threat_score': row.get('impact_score', 5) * 10
                    })
            
            unified_df = pd.DataFrame(unified_records)
            
            if not unified_df.empty:
                # Clean and filter
                unified_df = unified_df.dropna(subset=['date'])
                # Convert to datetime and remove timezone info for compatibility
                unified_df['date'] = pd.to_datetime(unified_df['date'], utc=True).dt.tz_localize(None)
                unified_df = unified_df.sort_values('date')
                
                logger.info(f"Created unified dataset with {len(unified_df)} records")
            
            return unified_df
            
        except Exception as e:
            logger.error(f"Error merging data sources: {e}")
            return pd.DataFrame()


if __name__ == "__main__":
    # Test the processor
    processor = ThreatDataProcessor()
    print("Data processor initialized successfully")
