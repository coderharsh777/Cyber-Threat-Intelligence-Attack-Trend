"""
Multi-Channel Alert Notification System
Supports email, Slack, Microsoft Teams, SMS, and webhooks
"""
import logging
from typing import Dict, List, Optional
from datetime import datetime
import json

logger = logging.getLogger(__name__)


class AlertNotificationSystem:
    """
    Multi-channel alert notification system for threat intelligence
    """
    
    def __init__(self):
        """Initialize notification system"""
        self.channels = {
            'email': False,
            'slack': False,
            'teams': False,
            'sms': False,
            'webhook': False
        }
        self.alert_history = []
        logger.info("Alert notification system initialized")
    
    def configure_email(self, smtp_server: str, smtp_port: int,
                       username: str, password: str, recipients: List[str]):
        """
        Configure email notifications
        
        Args:
            smtp_server: SMTP server address
            smtp_port: SMTP port
            username: SMTP username
            password: SMTP password
            recipients: List of recipient email addresses
        """
        self.email_config = {
            'smtp_server': smtp_server,
            'smtp_port': smtp_port,
            'username': username,
            'password': password,
            'recipients': recipients
        }
        self.channels['email'] = True
        logger.info(f"Email notifications configured for {len(recipients)} recipients")
    
    def configure_slack(self, webhook_url: str, channel: str = "#alerts"):
        """
        Configure Slack notifications
        
        Args:
            webhook_url: Slack webhook URL
            channel: Slack channel name
        """
        self.slack_config = {
            'webhook_url': webhook_url,
            'channel': channel
        }
        self.channels['slack'] = True
        logger.info(f"Slack notifications configured for {channel}")
    
    def configure_teams(self, webhook_url: str):
        """
        Configure Microsoft Teams notifications
        
        Args:
            webhook_url: Teams webhook URL
        """
        self.teams_config = {
            'webhook_url': webhook_url
        }
        self.channels['teams'] = True
        logger.info("Microsoft Teams notifications configured")
    
    def configure_webhook(self, url: str, headers: Optional[Dict] = None):
        """
        Configure generic webhook notifications
        
        Args:
            url: Webhook URL
            headers: Optional HTTP headers
        """
        self.webhook_config = {
            'url': url,
            'headers': headers or {}
        }
        self.channels['webhook'] = True
        logger.info(f"Webhook notifications configured for {url}")
    
    def send_alert(self, alert: Dict, channels: Optional[List[str]] = None):
        """
        Send alert to specified channels
        
        Args:
            alert: Alert dictionary
            channels: List of channels to send to (None = all configured)
        """
        if channels is None:
            channels = [ch for ch, enabled in self.channels.items() if enabled]
        
        # Format alert message
        message = self._format_alert_message(alert)
        
        # Send to each channel
        results = {}
        for channel in channels:
            if channel == 'email' and self.channels['email']:
                results['email'] = self._send_email(alert, message)
            elif channel == 'slack' and self.channels['slack']:
                results['slack'] = self._send_slack(alert, message)
            elif channel == 'teams' and self.channels['teams']:
                results['teams'] = self._send_teams(alert, message)
            elif channel == 'webhook' and self.channels['webhook']:
                results['webhook'] = self._send_webhook(alert, message)
        
        # Record in history
        self.alert_history.append({
            'timestamp': datetime.now().isoformat(),
            'alert': alert,
            'channels': results
        })
        
        return results
    
    def _format_alert_message(self, alert: Dict) -> str:
        """Format alert as human-readable message"""
        severity_emoji = {
            'CRITICAL': '🔴 CRITICAL',
            'HIGH': '🟠 HIGH',
            'MEDIUM': '🟡 MEDIUM',
            'LOW': '🟢 LOW'
        }.get(alert.get('severity', 'MEDIUM'), '⚪ UNKNOWN')
        
        message = f"""
{severity_emoji} SECURITY ALERT

Type: {alert.get('type', 'Unknown')}
Message: {alert.get('message', 'No message')}
Time: {alert.get('timestamp', datetime.now().isoformat())}
"""
        
        if 'count' in alert:
            message += f"Count: {alert['count']}\n"
        
        if 'attack_type' in alert:
            message += f"Attack Type: {alert['attack_type']}\n"
        
        if 'country' in alert:
            message += f"Source Country: {alert['country']}\n"
        
        if 'avg_score' in alert:
            message += f"Average Threat Score: {alert['avg_score']:.1f}\n"
        
        return message.strip()
    
    def _send_email(self, alert: Dict, message: str) -> bool:
        """Send email notification"""
        try:
            import smtplib
            from email.mime.text import MIMEText
            from email.mime.multipart import MIMEMultipart
            
            msg = MIMEMultipart()
            msg['From'] = self.email_config['username']
            msg['To'] = ', '.join(self.email_config['recipients'])
            msg['Subject'] = f"[{alert.get('severity', 'ALERT')}] Threat Alert: {alert.get('type', 'Unknown')}"
            
            msg.attach(MIMEText(message, 'plain'))
            
            with smtplib.SMTP(self.email_config['smtp_server'], 
                            self.email_config['smtp_port']) as server:
                server.starttls()
                server.login(self.email_config['username'], 
                           self.email_config['password'])
                server.send_message(msg)
            
            logger.info("Email alert sent successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email alert: {e}")
            return False
    
    def _send_slack(self, alert: Dict, message: str) -> bool:
        """Send Slack notification"""
        try:
            import requests
            
            severity_color = {
                'CRITICAL': '#FF0000',
                'HIGH': '#FF6600',
                'MEDIUM': '#FFCC00',
                'LOW': '#00FF00'
            }.get(alert.get('severity', 'MEDIUM'), '#808080')
            
            payload = {
                'channel': self.slack_config['channel'],
                'attachments': [{
                    'color': severity_color,
                    'title': f"{alert.get('severity', 'ALERT')}: {alert.get('type', 'Unknown')}",
                    'text': message,
                    'footer': 'Threat Intelligence Platform',
                    'ts': int(datetime.now().timestamp())
                }]
            }
            
            response = requests.post(
                self.slack_config['webhook_url'],
                json=payload,
                timeout=10
            )
            
            if response.status_code == 200:
                logger.info("Slack alert sent successfully")
                return True
            else:
                logger.error(f"Slack alert failed: {response.status_code}")
                return False
                
        except Exception as e:
            logger.error(f"Failed to send Slack alert: {e}")
            return False
    
    def _send_teams(self, alert: Dict, message: str) -> bool:
        """Send Microsoft Teams notification"""
        try:
            import requests
            
            severity_color = {
                'CRITICAL': 'FF0000',
                'HIGH': 'FF6600',
                'MEDIUM': 'FFCC00',
                'LOW': '00FF00'
            }.get(alert.get('severity', 'MEDIUM'), '808080')
            
            payload = {
                '@type': 'MessageCard',
                '@context': 'https://schema.org/extensions',
                'summary': alert.get('message', 'Security Alert'),
                'themeColor': severity_color,
                'title': f"{alert.get('severity', 'ALERT')}: {alert.get('type', 'Unknown')}",
                'text': message
            }
            
            response = requests.post(
                self.teams_config['webhook_url'],
                json=payload,
                timeout=10
            )
            
            if response.status_code == 200:
                logger.info("Teams alert sent successfully")
                return True
            else:
                logger.error(f"Teams alert failed: {response.status_code}")
                return False
                
        except Exception as e:
            logger.error(f"Failed to send Teams alert: {e}")
            return False
    
    def _send_webhook(self, alert: Dict, message: str) -> bool:
        """Send generic webhook notification"""
        try:
            import requests
            
            payload = {
                'alert': alert,
                'message': message,
                'timestamp': datetime.now().isoformat()
            }
            
            response = requests.post(
                self.webhook_config['url'],
                json=payload,
                headers=self.webhook_config['headers'],
                timeout=10
            )
            
            if response.status_code in [200, 201, 202]:
                logger.info("Webhook alert sent successfully")
                return True
            else:
                logger.error(f"Webhook alert failed: {response.status_code}")
                return False
                
        except Exception as e:
            logger.error(f"Failed to send webhook alert: {e}")
            return False
    
    def get_alert_history(self, limit: int = 50) -> List[Dict]:
        """
        Get recent alert history
        
        Args:
            limit: Maximum number of alerts to return
            
        Returns:
            List of alert records
        """
        return self.alert_history[-limit:]
    
    def get_channel_status(self) -> Dict:
        """Get status of all notification channels"""
        return {
            'channels_configured': sum(self.channels.values()),
            'total_alerts_sent': len(self.alert_history),
            'channels': self.channels.copy()
        }
    
    def test_notification(self, channel: str) -> bool:
        """
        Test a notification channel
        
        Args:
            channel: Channel name to test
            
        Returns:
            True if test successful
        """
        test_alert = {
            'type': 'TEST',
            'severity': 'LOW',
            'message': 'This is a test notification from TIP',
            'timestamp': datetime.now().isoformat()
        }
        
        result = self.send_alert(test_alert, channels=[channel])
        return result.get(channel, False)


class AlertRuleEngine:
    """
    Rule-based alert generation engine
    """
    
    def __init__(self):
        """Initialize rule engine"""
        self.rules = []
        logger.info("Alert rule engine initialized")
    
    def add_rule(self, rule_id: str, condition: callable, 
                 alert_template: Dict, priority: int = 5):
        """
        Add an alert rule
        
        Args:
            rule_id: Unique rule identifier
            condition: Function that evaluates data and returns True if alert should fire
            alert_template: Template for alert message
            priority: Rule priority (1-10, higher = more important)
        """
        rule = {
            'id': rule_id,
            'condition': condition,
            'template': alert_template,
            'priority': priority,
            'created_at': datetime.now().isoformat(),
            'triggered_count': 0
        }
        self.rules.append(rule)
        logger.info(f"Alert rule added: {rule_id} (priority: {priority})")
    
    def evaluate_rules(self, data) -> List[Dict]:
        """
        Evaluate all rules against data
        
        Args:
            data: Data to evaluate (typically DataFrame)
            
        Returns:
            List of triggered alerts
        """
        alerts = []
        
        # Sort rules by priority
        sorted_rules = sorted(self.rules, key=lambda x: x['priority'], reverse=True)
        
        for rule in sorted_rules:
            try:
                if rule['condition'](data):
                    # Rule triggered
                    alert = rule['template'].copy()
                    alert['rule_id'] = rule['id']
                    alert['timestamp'] = datetime.now().isoformat()
                    alerts.append(alert)
                    
                    rule['triggered_count'] += 1
                    
            except Exception as e:
                logger.error(f"Error evaluating rule {rule['id']}: {e}")
        
        return alerts
    
    def get_rule_stats(self) -> Dict:
        """Get statistics about alert rules"""
        return {
            'total_rules': len(self.rules),
            'most_triggered': max(self.rules, key=lambda x: x['triggered_count'])['id'] if self.rules else None,
            'rules': [{
                'id': rule['id'],
                'priority': rule['priority'],
                'triggered_count': rule['triggered_count']
            } for rule in self.rules]
        }


if __name__ == "__main__":
    # Test alert system
    notifier = AlertNotificationSystem()
    
    # Test alert
    test_alert = {
        'type': 'HIGH_THREAT_VOLUME',
        'severity': 'HIGH',
        'message': '50 critical threats detected in last 5 minutes',
        'count': 50,
        'attack_type': 'Ransomware',
        'country': 'Russia',
        'timestamp': datetime.now().isoformat()
    }
    
    # Format and display
    message = notifier._format_alert_message(test_alert)
    print("Test Alert Message:")
    print(message)
    
    # Test rule engine
    rule_engine = AlertRuleEngine()
    
    # Add sample rule
    def critical_threat_rule(data):
        return len(data[data['severity'] == 'Critical']) > 10
    
    rule_engine.add_rule(
        'critical_threshold',
        critical_threat_rule,
        {
            'type': 'CRITICAL_THRESHOLD',
            'severity': 'CRITICAL',
            'message': 'Critical threat threshold exceeded'
        },
        priority=10
    )
    
    print("\nRule Engine Stats:")
    print(json.dumps(rule_engine.get_rule_stats(), indent=2))
