"""
Automated Data Pipeline
Schedules and manages data collection, processing, and model training
"""
import schedule
import time
import logging
from datetime import datetime
from pathlib import Path
import pandas as pd

from data_collectors import OTXCollector, AbuseIPDBCollector, KaggleCollector
from data_processing import ThreatDataProcessor, ThreatDataAggregator
from ml_models import ThreatPredictor
from config import DATA_DIR, UPDATE_INTERVAL

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('pipeline.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class ThreatDataPipeline:
    """Automated pipeline for threat intelligence data"""
    
    def __init__(self):
        """Initialize the data pipeline"""
        self.otx_collector = OTXCollector()
        self.abuse_collector = AbuseIPDBCollector()
        self.kaggle_collector = KaggleCollector()
        self.processor = ThreatDataProcessor()
        self.aggregator = ThreatDataAggregator()
        self.predictor = ThreatPredictor()
        
        logger.info("Data pipeline initialized")
    
    def collect_data(self):
        """Collect data from all sources"""
        try:
            logger.info("Starting data collection...")
            
            # Collect from OTX
            logger.info("Collecting from AlienVault OTX...")
            otx_data = self.otx_collector.collect_pulses(days=7)
            logger.info(f"Collected {len(otx_data)} OTX pulses")
            
            # Collect from AbuseIPDB
            logger.info("Collecting from AbuseIPDB...")
            abuse_data = self.abuse_collector.collect_reports(days=7)
            logger.info(f"Collected {len(abuse_data)} AbuseIPDB reports")
            
            # Collect from Kaggle (less frequent, cached)
            logger.info("Collecting from Kaggle...")
            kaggle_data = self.kaggle_collector.collect_cyber_attacks_data()
            logger.info(f"Collected {len(kaggle_data)} Kaggle records")
            
            return otx_data, abuse_data, kaggle_data
            
        except Exception as e:
            logger.error(f"Error during data collection: {e}")
            return pd.DataFrame(), pd.DataFrame(), pd.DataFrame()
    
    def process_data(self, otx_data, abuse_data, kaggle_data):
        """Process and unify collected data"""
        try:
            logger.info("Processing collected data...")
            
            # Process each source
            otx_processed = self.processor.process_otx_data(otx_data)
            abuse_processed = self.processor.process_abuseipdb_data(abuse_data)
            kaggle_processed = self.processor.process_kaggle_data(kaggle_data)
            
            # Merge all sources
            unified_data = self.processor.merge_all_sources(
                otx_processed, abuse_processed, kaggle_processed
            )
            
            logger.info(f"Processed and unified {len(unified_data)} total records")
            
            # Save unified data
            self._save_unified_data(unified_data)
            
            return unified_data
            
        except Exception as e:
            logger.error(f"Error during data processing: {e}")
            return pd.DataFrame()
    
    def train_models(self, unified_data):
        """Train ML models on current data"""
        try:
            logger.info("Training prediction models...")
            
            if len(unified_data) < 30:
                logger.warning("Insufficient data for model training")
                return
            
            # Prepare time series data
            ts_data = self.predictor.prepare_time_series_data(unified_data)
            
            # Train models
            rf_performance = self.predictor.train_regression_model(ts_data, 'random_forest')
            linear_performance = self.predictor.train_regression_model(ts_data, 'linear')
            
            if rf_performance:
                logger.info(f"Random Forest trained - RMSE: {rf_performance['rmse']:.2f}")
            
            if linear_performance:
                logger.info(f"Linear Regression trained - RMSE: {linear_performance['rmse']:.2f}")
            
            # Try Prophet if available
            try:
                prophet_performance = self.predictor.train_prophet_model(ts_data)
                if prophet_performance:
                    logger.info(f"Prophet trained - RMSE: {prophet_performance['rmse']:.2f}")
            except Exception as e:
                logger.warning(f"Prophet training skipped: {e}")
            
            logger.info("Model training completed")
            
        except Exception as e:
            logger.error(f"Error during model training: {e}")
    
    def generate_reports(self, unified_data):
        """Generate summary reports"""
        try:
            logger.info("Generating reports...")
            
            # Calculate statistics
            stats = self.aggregator.calculate_statistics(unified_data)
            
            # Get top attack types
            attack_types = self.aggregator.aggregate_by_attack_type(unified_data)
            
            # Get top countries
            countries = self.aggregator.aggregate_by_country(unified_data)
            
            # Create summary report
            report = {
                'timestamp': datetime.now().isoformat(),
                'total_attacks': stats.get('total_attacks', 0),
                'unique_attack_types': stats.get('unique_attack_types', 0),
                'unique_countries': stats.get('unique_countries', 0),
                'critical_attacks': stats.get('critical_attacks', 0),
                'top_attack_type': attack_types.iloc[0]['attack_type'] if not attack_types.empty else 'N/A',
                'top_country': countries.iloc[0]['country'] if not countries.empty else 'N/A'
            }
            
            # Save report
            report_df = pd.DataFrame([report])
            report_path = DATA_DIR / f'pipeline_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
            report_df.to_csv(report_path, index=False)
            
            logger.info(f"Report saved to {report_path}")
            logger.info(f"Summary - Total: {report['total_attacks']}, "
                       f"Top Attack: {report['top_attack_type']}, "
                       f"Top Country: {report['top_country']}")
            
        except Exception as e:
            logger.error(f"Error generating reports: {e}")
    
    def run_full_pipeline(self):
        """Execute the complete data pipeline"""
        try:
            logger.info("="*80)
            logger.info(f"Starting full pipeline run at {datetime.now()}")
            logger.info("="*80)
            
            # Step 1: Collect data
            otx_data, abuse_data, kaggle_data = self.collect_data()
            
            # Step 2: Process data
            unified_data = self.process_data(otx_data, abuse_data, kaggle_data)
            
            if unified_data.empty:
                logger.warning("No data to process, skipping model training")
                return
            
            # Step 3: Train models
            self.train_models(unified_data)
            
            # Step 4: Generate reports
            self.generate_reports(unified_data)
            
            logger.info("="*80)
            logger.info("Pipeline run completed successfully")
            logger.info("="*80)
            
        except Exception as e:
            logger.error(f"Pipeline run failed: {e}")
    
    def _save_unified_data(self, unified_data):
        """Save unified data to disk"""
        try:
            # Save latest version
            latest_path = DATA_DIR / 'unified_data_latest.csv'
            unified_data.to_csv(latest_path, index=False)
            
            # Save timestamped version
            timestamp_path = DATA_DIR / f'unified_data_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
            unified_data.to_csv(timestamp_path, index=False)
            
            logger.info(f"Unified data saved to {latest_path}")
            
        except Exception as e:
            logger.error(f"Error saving unified data: {e}")
    
    def schedule_pipeline(self, interval_hours: int = None):
        """Schedule periodic pipeline runs"""
        interval_hours = interval_hours or UPDATE_INTERVAL
        
        logger.info(f"Scheduling pipeline to run every {interval_hours} hours")
        
        # Run immediately
        self.run_full_pipeline()
        
        # Schedule periodic runs
        schedule.every(interval_hours).hours.do(self.run_full_pipeline)
        
        # Keep running
        logger.info("Pipeline scheduler started. Press Ctrl+C to stop.")
        
        try:
            while True:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
        except KeyboardInterrupt:
            logger.info("Pipeline scheduler stopped by user")


def main():
    """Main entry point for the pipeline"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Cyber Threat Intelligence Data Pipeline')
    parser.add_argument(
        '--mode',
        choices=['once', 'schedule'],
        default='once',
        help='Run mode: once (run once and exit) or schedule (run periodically)'
    )
    parser.add_argument(
        '--interval',
        type=int,
        default=UPDATE_INTERVAL,
        help=f'Update interval in hours (default: {UPDATE_INTERVAL})'
    )
    
    args = parser.parse_args()
    
    pipeline = ThreatDataPipeline()
    
    if args.mode == 'once':
        logger.info("Running pipeline once...")
        pipeline.run_full_pipeline()
    else:
        logger.info(f"Starting scheduled pipeline (interval: {args.interval} hours)...")
        pipeline.schedule_pipeline(interval_hours=args.interval)


if __name__ == "__main__":
    main()
