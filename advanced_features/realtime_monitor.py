"""
Real-Time Threat Monitoring System
Provides live threat detection and monitoring capabilities
"""
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Callable
import pandas as pd
import time
from threading import Thread, Event
import queue

logger = logging.getLogger(__name__)


class RealTimeMonitor:
    """
    Real-time threat monitoring and alerting system
    """
    
    def __init__(self, refresh_interval: int = 30):
        """
        Initialize real-time monitor
        
        Args:
            refresh_interval: Seconds between data refreshes
        """
        self.refresh_interval = refresh_interval
        self.monitoring = False
        self.stop_event = Event()
        self.alert_queue = queue.Queue()
        self.alert_callbacks = []
        self.thresholds = {
            'critical_alert_count': 5,
            'high_alert_rate': 10,  # alerts per minute
            'threat_score_threshold': 80,
            'anomaly_deviation': 3.0  # standard deviations
        }
        logger.info(f"Real-time monitor initialized (refresh: {refresh_interval}s)")
    
    def start_monitoring(self, data_source_callback: Callable):
        """
        Start real-time monitoring
        
        Args:
            data_source_callback: Function to fetch latest threat data
        """
        if self.monitoring:
            logger.warning("Monitoring already active")
            return
        
        self.monitoring = True
        self.stop_event.clear()
        
        # Start monitoring thread
        monitor_thread = Thread(
            target=self._monitoring_loop,
            args=(data_source_callback,),
            daemon=True
        )
        monitor_thread.start()
        logger.info("Real-time monitoring started")
    
    def stop_monitoring(self):
        """Stop real-time monitoring"""
        self.monitoring = False
        self.stop_event.set()
        logger.info("Real-time monitoring stopped")
    
    def _monitoring_loop(self, data_source_callback: Callable):
        """Main monitoring loop"""
        last_data_snapshot = None
        
        while not self.stop_event.is_set():
            try:
                # Fetch latest data
                current_data = data_source_callback()
                
                if current_data is not None and not current_data.empty:
                    # Detect new threats
                    new_threats = self._detect_new_threats(
                        last_data_snapshot, 
                        current_data
                    )
                    
                    # Analyze new threats
                    if not new_threats.empty:
                        alerts = self._analyze_threats(new_threats)
                        
                        # Trigger alerts
                        for alert in alerts:
                            self._trigger_alert(alert)
                    
                    # Update snapshot
                    last_data_snapshot = current_data.copy()
                
                # Wait for next refresh
                time.sleep(self.refresh_interval)
                
            except Exception as e:
                logger.error(f"Error in monitoring loop: {e}")
                time.sleep(self.refresh_interval)
    
    def _detect_new_threats(self, old_data: Optional[pd.DataFrame], 
                           new_data: pd.DataFrame) -> pd.DataFrame:
        """
        Detect threats that weren't in previous snapshot
        
        Args:
            old_data: Previous data snapshot
            new_data: Current data snapshot
            
        Returns:
            DataFrame with new threats only
        """
        if old_data is None or old_data.empty:
            # First run - consider recent threats as new
            cutoff = datetime.now() - timedelta(minutes=5)
            return new_data[pd.to_datetime(new_data['date']) >= cutoff]
        
        # Find threats not in old snapshot
        # Simple comparison by date - could be enhanced with unique IDs
        old_dates = set(pd.to_datetime(old_data['date']))
        new_mask = ~pd.to_datetime(new_data['date']).isin(old_dates)
        
        return new_data[new_mask]
    
    def _analyze_threats(self, threats: pd.DataFrame) -> List[Dict]:
        """
        Analyze threats and generate alerts
        
        Args:
            threats: DataFrame with threat data
            
        Returns:
            List of alert dictionaries
        """
        alerts = []
        
        # Critical threat detection
        critical_threats = threats[threats['severity'] == 'Critical']
        if len(critical_threats) >= self.thresholds['critical_alert_count']:
            alerts.append({
                'type': 'CRITICAL_VOLUME',
                'severity': 'CRITICAL',
                'message': f"{len(critical_threats)} critical threats detected",
                'count': len(critical_threats),
                'timestamp': datetime.now().isoformat(),
                'details': critical_threats.to_dict('records')[:5]
            })
        
        # High threat score detection
        high_score_threats = threats[
            threats['threat_score'] >= self.thresholds['threat_score_threshold']
        ]
        if not high_score_threats.empty:
            alerts.append({
                'type': 'HIGH_THREAT_SCORE',
                'severity': 'HIGH',
                'message': f"{len(high_score_threats)} threats with score >= {self.thresholds['threat_score_threshold']}",
                'count': len(high_score_threats),
                'timestamp': datetime.now().isoformat(),
                'avg_score': float(high_score_threats['threat_score'].mean())
            })
        
        # Attack pattern detection
        attack_concentrations = threats['attack_type'].value_counts()
        if len(attack_concentrations) > 0:
            top_attack = attack_concentrations.index[0]
            top_count = attack_concentrations.iloc[0]
            
            if top_count >= 5:  # Threshold for attack concentration
                alerts.append({
                    'type': 'ATTACK_CONCENTRATION',
                    'severity': 'MEDIUM',
                    'message': f"Concentration of {top_attack} attacks detected",
                    'attack_type': top_attack,
                    'count': int(top_count),
                    'timestamp': datetime.now().isoformat()
                })
        
        # Geographic concentration
        country_concentrations = threats['country'].value_counts()
        if len(country_concentrations) > 0:
            top_country = country_concentrations.index[0]
            top_count = country_concentrations.iloc[0]
            
            if top_count >= 5:
                alerts.append({
                    'type': 'GEOGRAPHIC_CONCENTRATION',
                    'severity': 'MEDIUM',
                    'message': f"High activity from {top_country}",
                    'country': top_country,
                    'count': int(top_count),
                    'timestamp': datetime.now().isoformat()
                })
        
        return alerts
    
    def _trigger_alert(self, alert: Dict):
        """
        Trigger alert and notify all registered callbacks
        
        Args:
            alert: Alert dictionary
        """
        # Add to alert queue
        self.alert_queue.put(alert)
        
        # Log alert
        severity_emoji = {
            'CRITICAL': '🔴',
            'HIGH': '🟠',
            'MEDIUM': '🟡',
            'LOW': '🟢'
        }.get(alert['severity'], '⚪')
        
        logger.warning(f"{severity_emoji} ALERT: {alert['message']}")
        
        # Notify callbacks
        for callback in self.alert_callbacks:
            try:
                callback(alert)
            except Exception as e:
                logger.error(f"Error in alert callback: {e}")
    
    def register_alert_callback(self, callback: Callable):
        """
        Register a callback function for alerts
        
        Args:
            callback: Function to call when alert is triggered
        """
        self.alert_callbacks.append(callback)
        logger.info(f"Alert callback registered: {callback.__name__}")
    
    def get_recent_alerts(self, max_alerts: int = 10) -> List[Dict]:
        """
        Get recent alerts from queue
        
        Args:
            max_alerts: Maximum number of alerts to retrieve
            
        Returns:
            List of alert dictionaries
        """
        alerts = []
        count = 0
        
        while count < max_alerts and not self.alert_queue.empty():
            try:
                alert = self.alert_queue.get_nowait()
                alerts.append(alert)
                count += 1
            except queue.Empty:
                break
        
        return alerts
    
    def get_monitoring_status(self) -> Dict:
        """
        Get current monitoring status
        
        Returns:
            Dictionary with monitoring metrics
        """
        return {
            'monitoring_active': self.monitoring,
            'refresh_interval': self.refresh_interval,
            'alerts_queued': self.alert_queue.qsize(),
            'callbacks_registered': len(self.alert_callbacks),
            'thresholds': self.thresholds.copy()
        }
    
    def update_thresholds(self, thresholds: Dict):
        """
        Update alert thresholds
        
        Args:
            thresholds: Dictionary with new threshold values
        """
        self.thresholds.update(thresholds)
        logger.info(f"Thresholds updated: {thresholds}")
    
    def calculate_metrics(self, data: pd.DataFrame, window_minutes: int = 60) -> Dict:
        """
        Calculate real-time threat metrics
        
        Args:
            data: Threat intelligence DataFrame
            window_minutes: Time window for calculations
            
        Returns:
            Dictionary with metrics
        """
        try:
            if data.empty:
                return self._get_empty_metrics()
            
            # Filter to time window
            cutoff = datetime.now() - timedelta(minutes=window_minutes)
            recent_data = data[pd.to_datetime(data['date']) >= cutoff]
            
            if recent_data.empty:
                return self._get_empty_metrics()
            
            # Calculate metrics
            metrics = {
                'time_window_minutes': window_minutes,
                'total_threats': len(recent_data),
                'threats_per_minute': len(recent_data) / window_minutes,
                'critical_count': len(recent_data[recent_data['severity'] == 'Critical']),
                'high_count': len(recent_data[recent_data['severity'] == 'High']),
                'avg_threat_score': float(recent_data['threat_score'].mean()),
                'max_threat_score': float(recent_data['threat_score'].max()),
                'unique_attack_types': recent_data['attack_type'].nunique(),
                'unique_countries': recent_data['country'].nunique(),
                'top_attack': recent_data['attack_type'].mode()[0] if len(recent_data) > 0 else 'None',
                'top_country': recent_data['country'].mode()[0] if len(recent_data) > 0 else 'None',
                'calculated_at': datetime.now().isoformat()
            }
            
            # Calculate threat velocity (change over time)
            if len(recent_data) >= 2:
                mid_point = len(recent_data) // 2
                first_half = len(recent_data[:mid_point])
                second_half = len(recent_data[mid_point:])
                
                if first_half > 0:
                    velocity = ((second_half - first_half) / first_half) * 100
                    metrics['threat_velocity'] = f"{velocity:+.1f}%"
                else:
                    metrics['threat_velocity'] = "+0.0%"
            else:
                metrics['threat_velocity'] = "N/A"
            
            return metrics
            
        except Exception as e:
            logger.error(f"Error calculating metrics: {e}")
            return self._get_empty_metrics()
    
    def _get_empty_metrics(self) -> Dict:
        """Return empty metrics structure"""
        return {
            'time_window_minutes': 0,
            'total_threats': 0,
            'threats_per_minute': 0.0,
            'critical_count': 0,
            'high_count': 0,
            'avg_threat_score': 0.0,
            'max_threat_score': 0.0,
            'unique_attack_types': 0,
            'unique_countries': 0,
            'top_attack': 'None',
            'top_country': 'None',
            'threat_velocity': 'N/A',
            'calculated_at': datetime.now().isoformat()
        }


class LiveThreatFeed:
    """
    Simulated live threat feed for demonstration
    In production, this would connect to real-time APIs
    """
    
    def __init__(self):
        """Initialize live threat feed"""
        self.feed_active = False
        logger.info("Live threat feed initialized")
    
    def start_feed(self, callback: Callable, interval: float = 5.0):
        """
        Start generating simulated threat feed
        
        Args:
            callback: Function to call with new threats
            interval: Seconds between threat generation
        """
        self.feed_active = True
        
        def feed_loop():
            import numpy as np
            
            attack_types = ['Phishing', 'Ransomware', 'DDoS', 'Malware', 'Brute Force']
            countries = ['USA', 'China', 'Russia', 'North Korea', 'Iran', 'Brazil']
            severities = ['Critical', 'High', 'Medium', 'Low']
            
            while self.feed_active:
                try:
                    # Generate simulated threat
                    threat = {
                        'date': datetime.now(),
                        'attack_type': np.random.choice(attack_types),
                        'country': np.random.choice(countries),
                        'severity': np.random.choice(severities, p=[0.1, 0.3, 0.4, 0.2]),
                        'threat_score': np.random.randint(30, 100),
                        'source': 'Live Feed',
                        'industry': 'Technology'
                    }
                    
                    callback(threat)
                    time.sleep(interval)
                    
                except Exception as e:
                    logger.error(f"Error in feed loop: {e}")
                    time.sleep(interval)
        
        Thread(target=feed_loop, daemon=True).start()
        logger.info("Live threat feed started")
    
    def stop_feed(self):
        """Stop the threat feed"""
        self.feed_active = False
        logger.info("Live threat feed stopped")


if __name__ == "__main__":
    # Test the real-time monitor
    import numpy as np
    
    # Create sample data
    def get_sample_data():
        return pd.DataFrame({
            'date': pd.date_range(start=datetime.now() - timedelta(hours=1), 
                                 periods=50, freq='1min'),
            'attack_type': np.random.choice(['Phishing', 'Ransomware', 'DDoS'], 50),
            'country': np.random.choice(['USA', 'China', 'Russia'], 50),
            'severity': np.random.choice(['Critical', 'High', 'Medium'], 50),
            'threat_score': np.random.randint(30, 100, 50),
            'source': 'Test',
            'industry': 'Technology'
        })
    
    # Create monitor
    monitor = RealTimeMonitor(refresh_interval=5)
    
    # Register callback
    def alert_handler(alert):
        print(f"ALERT: {alert['message']}")
    
    monitor.register_alert_callback(alert_handler)
    
    # Calculate metrics
    sample_data = get_sample_data()
    metrics = monitor.calculate_metrics(sample_data, window_minutes=60)
    
    print("Real-Time Metrics:")
    for key, value in metrics.items():
        print(f"  {key}: {value}")
    
    print("\nMonitoring status:")
    status = monitor.get_monitoring_status()
    for key, value in status.items():
        print(f"  {key}: {value}")
