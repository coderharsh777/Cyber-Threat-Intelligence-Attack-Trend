"""
Data Aggregation Module
Aggregates processed threat data for visualization
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, Tuple
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ThreatDataAggregator:
    """Aggregates threat intelligence data for analysis and visualization"""
    
    def __init__(self):
        """Initialize the data aggregator"""
        pass
    
    def aggregate_by_attack_type(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Aggregate data by attack type
        
        Args:
            df: Unified threat data DataFrame
            
        Returns:
            Aggregated DataFrame with attack type counts
        """
        try:
            if df.empty:
                return pd.DataFrame()
            
            attack_counts = df['attack_type'].value_counts().reset_index()
            attack_counts.columns = ['attack_type', 'count']
            
            # Add percentage
            attack_counts['percentage'] = (attack_counts['count'] / attack_counts['count'].sum() * 100).round(2)
            
            logger.info(f"Aggregated {len(attack_counts)} attack types")
            
            return attack_counts
            
        except Exception as e:
            logger.error(f"Error aggregating by attack type: {e}")
            return pd.DataFrame()
    
    def aggregate_by_country(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Aggregate data by country
        
        Args:
            df: Unified threat data DataFrame
            
        Returns:
            Aggregated DataFrame with country counts
        """
        try:
            if df.empty:
                return pd.DataFrame()
            
            country_counts = df['country'].value_counts().reset_index()
            country_counts.columns = ['country', 'count']
            
            # Add percentage
            country_counts['percentage'] = (country_counts['count'] / country_counts['count'].sum() * 100).round(2)
            
            # Filter out 'Unknown'
            country_counts = country_counts[country_counts['country'] != 'Unknown']
            
            logger.info(f"Aggregated {len(country_counts)} countries")
            
            return country_counts
            
        except Exception as e:
            logger.error(f"Error aggregating by country: {e}")
            return pd.DataFrame()
    
    def aggregate_by_industry(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Aggregate data by industry/sector
        
        Args:
            df: Unified threat data DataFrame
            
        Returns:
            Aggregated DataFrame with industry counts
        """
        try:
            if df.empty:
                return pd.DataFrame()
            
            industry_counts = df['industry'].value_counts().reset_index()
            industry_counts.columns = ['industry', 'count']
            
            # Add percentage
            industry_counts['percentage'] = (industry_counts['count'] / industry_counts['count'].sum() * 100).round(2)
            
            # Filter out 'Unknown'
            industry_counts = industry_counts[industry_counts['industry'] != 'Unknown']
            
            logger.info(f"Aggregated {len(industry_counts)} industries")
            
            return industry_counts
            
        except Exception as e:
            logger.error(f"Error aggregating by industry: {e}")
            return pd.DataFrame()
    
    def aggregate_by_time_period(self, df: pd.DataFrame, period: str = 'M') -> pd.DataFrame:
        """
        Aggregate data by time period
        
        Args:
            df: Unified threat data DataFrame
            period: Time period ('D' for daily, 'W' for weekly, 'M' for monthly, 'Y' for yearly)
            
        Returns:
            Time series DataFrame
        """
        try:
            if df.empty:
                return pd.DataFrame()
            
            df['date'] = pd.to_datetime(df['date'])
            
            # Group by period
            time_series = df.groupby(pd.Grouper(key='date', freq=period)).size().reset_index()
            time_series.columns = ['date', 'count']
            
            # Fill missing dates
            if not time_series.empty:
                date_range = pd.date_range(start=time_series['date'].min(), 
                                          end=time_series['date'].max(), 
                                          freq=period)
                time_series = time_series.set_index('date').reindex(date_range, fill_value=0).reset_index()
                time_series.columns = ['date', 'count']
            
            logger.info(f"Created time series with {len(time_series)} {period} periods")
            
            return time_series
            
        except Exception as e:
            logger.error(f"Error aggregating by time period: {e}")
            return pd.DataFrame()
    
    def aggregate_by_severity(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Aggregate data by severity level
        
        Args:
            df: Unified threat data DataFrame
            
        Returns:
            Aggregated DataFrame with severity counts
        """
        try:
            if df.empty:
                return pd.DataFrame()
            
            severity_counts = df['severity'].value_counts().reset_index()
            severity_counts.columns = ['severity', 'count']
            
            # Define severity order
            severity_order = ['Critical', 'High', 'Medium', 'Low', 'Unknown']
            severity_counts['severity'] = pd.Categorical(
                severity_counts['severity'], 
                categories=severity_order, 
                ordered=True
            )
            severity_counts = severity_counts.sort_values('severity')
            
            # Add percentage
            severity_counts['percentage'] = (severity_counts['count'] / severity_counts['count'].sum() * 100).round(2)
            
            logger.info(f"Aggregated {len(severity_counts)} severity levels")
            
            return severity_counts
            
        except Exception as e:
            logger.error(f"Error aggregating by severity: {e}")
            return pd.DataFrame()
    
    def get_top_n(self, df: pd.DataFrame, column: str, n: int = 10) -> pd.DataFrame:
        """
        Get top N items by count
        
        Args:
            df: DataFrame
            column: Column to count
            n: Number of top items to return
            
        Returns:
            DataFrame with top N items
        """
        try:
            if df.empty:
                return pd.DataFrame()
            
            top_n = df[column].value_counts().head(n).reset_index()
            top_n.columns = [column, 'count']
            
            return top_n
            
        except Exception as e:
            logger.error(f"Error getting top {n} for {column}: {e}")
            return pd.DataFrame()
    
    def calculate_statistics(self, df: pd.DataFrame) -> Dict:
        """
        Calculate overall statistics
        
        Args:
            df: Unified threat data DataFrame
            
        Returns:
            Dictionary with statistics
        """
        try:
            if df.empty:
                return {}
            
            stats = {
                'total_attacks': len(df),
                'unique_attack_types': df['attack_type'].nunique(),
                'unique_countries': df[df['country'] != 'Unknown']['country'].nunique(),
                'unique_industries': df[df['industry'] != 'Unknown']['industry'].nunique(),
                'date_range_start': df['date'].min().strftime('%Y-%m-%d'),
                'date_range_end': df['date'].max().strftime('%Y-%m-%d'),
                'avg_daily_attacks': len(df) / max((df['date'].max() - df['date'].min()).days, 1),
                'critical_attacks': len(df[df['severity'] == 'Critical']),
                'high_attacks': len(df[df['severity'] == 'High']),
                'avg_threat_score': df['threat_score'].mean() if 'threat_score' in df.columns else 0
            }
            
            logger.info("Calculated overall statistics")
            
            return stats
            
        except Exception as e:
            logger.error(f"Error calculating statistics: {e}")
            return {}
    
    def get_attack_trends(self, df: pd.DataFrame, attack_type: str = None, 
                         days: int = 30) -> pd.DataFrame:
        """
        Get attack trends for specific type or overall
        
        Args:
            df: Unified threat data DataFrame
            attack_type: Specific attack type to filter (None for all)
            days: Number of days to include
            
        Returns:
            Daily attack trend DataFrame
        """
        try:
            if df.empty:
                return pd.DataFrame()
            
            # Filter by date
            cutoff_date = datetime.now() - timedelta(days=days)
            df_filtered = df[df['date'] >= cutoff_date].copy()
            
            # Filter by attack type if specified
            if attack_type:
                df_filtered = df_filtered[df_filtered['attack_type'] == attack_type]
            
            # Group by date
            trends = df_filtered.groupby(df_filtered['date'].dt.date).size().reset_index()
            trends.columns = ['date', 'count']
            trends['date'] = pd.to_datetime(trends['date'])
            
            # Calculate moving average
            trends['moving_avg_7d'] = trends['count'].rolling(window=7, min_periods=1).mean()
            
            logger.info(f"Created {days}-day trend data")
            
            return trends
            
        except Exception as e:
            logger.error(f"Error getting attack trends: {e}")
            return pd.DataFrame()
    
    def get_geographic_distribution(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Get geographic distribution with coordinates for mapping
        
        Args:
            df: Unified threat data DataFrame
            
        Returns:
            DataFrame with country codes and counts
        """
        try:
            if df.empty:
                return pd.DataFrame()
            
            geo_data = df[df['country'] != 'Unknown'].copy()
            geo_counts = geo_data['country'].value_counts().reset_index()
            geo_counts.columns = ['country', 'count']
            
            # Add ISO codes for mapping
            import pycountry
            
            def get_iso_code(country_name):
                try:
                    country = pycountry.countries.search_fuzzy(country_name)[0]
                    return country.alpha_3
                except:
                    return None
            
            geo_counts['iso_alpha'] = geo_counts['country'].apply(get_iso_code)
            geo_counts = geo_counts.dropna(subset=['iso_alpha'])
            
            logger.info(f"Created geographic distribution for {len(geo_counts)} countries")
            
            return geo_counts
            
        except Exception as e:
            logger.error(f"Error getting geographic distribution: {e}")
            return pd.DataFrame()


if __name__ == "__main__":
    # Test the aggregator
    aggregator = ThreatDataAggregator()
    print("Data aggregator initialized successfully")
