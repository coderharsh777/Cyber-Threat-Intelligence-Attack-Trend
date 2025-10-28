"""
AI-Powered Threat Intelligence Summarization
Uses LLMs to generate executive summaries and actionable insights
"""
import logging
from typing import Dict, List, Optional
import pandas as pd
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class ThreatIntelligenceSummarizer:
    """Generate AI-powered threat intelligence summaries"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the summarizer with optional API key
        
        Args:
            api_key: OpenAI API key (optional)
        """
        self.api_key = api_key
        self.use_ai = False
        
        if api_key and api_key != "your_openai_api_key_here":
            try:
                import openai
                openai.api_key = api_key
                self.use_ai = True
                logger.info("AI Summarizer initialized with OpenAI")
            except ImportError:
                logger.warning("OpenAI package not installed, using rule-based summaries")
        else:
            logger.info("AI Summarizer initialized in rule-based mode")
    
    def generate_executive_summary(self, threat_data: pd.DataFrame, 
                                   time_period: str = "24h") -> Dict:
        """
        Generate executive summary of threat landscape
        
        Args:
            threat_data: DataFrame with threat intelligence
            time_period: Time period for summary (24h, 7d, 30d)
            
        Returns:
            Dictionary with summary components
        """
        try:
            # Calculate time window
            hours = {"24h": 24, "7d": 168, "30d": 720}.get(time_period, 24)
            cutoff = datetime.now() - timedelta(hours=hours)
            
            # Filter recent data
            recent_data = threat_data[
                pd.to_datetime(threat_data['date']) >= cutoff
            ] if not threat_data.empty else pd.DataFrame()
            
            # Generate statistics
            stats = self._calculate_statistics(recent_data)
            
            # Generate insights
            if self.use_ai:
                insights = self._generate_ai_insights(stats, recent_data)
            else:
                insights = self._generate_rule_based_insights(stats, recent_data)
            
            return {
                'period': time_period,
                'generated_at': datetime.now().isoformat(),
                'statistics': stats,
                'executive_summary': insights['summary'],
                'key_findings': insights['findings'],
                'recommendations': insights['recommendations'],
                'risk_score': self._calculate_risk_score(stats)
            }
            
        except Exception as e:
            logger.error(f"Error generating summary: {e}")
            return self._get_default_summary()
    
    def _calculate_statistics(self, data: pd.DataFrame) -> Dict:
        """Calculate key statistics from threat data"""
        if data.empty:
            return {
                'total_threats': 0,
                'critical_threats': 0,
                'top_attack_type': 'None',
                'top_country': 'None',
                'threat_trend': 'stable'
            }
        
        return {
            'total_threats': len(data),
            'critical_threats': len(data[data['severity'] == 'Critical']),
            'high_threats': len(data[data['severity'] == 'High']),
            'unique_attack_types': data['attack_type'].nunique(),
            'unique_countries': data['country'].nunique(),
            'top_attack_type': data['attack_type'].mode()[0] if len(data) > 0 else 'Unknown',
            'top_country': data['country'].mode()[0] if len(data) > 0 else 'Unknown',
            'avg_threat_score': data['threat_score'].mean(),
            'threat_trend': self._calculate_trend(data)
        }
    
    def _calculate_trend(self, data: pd.DataFrame) -> str:
        """Calculate threat trend (increasing/decreasing/stable)"""
        if len(data) < 2:
            return 'stable'
        
        # Compare first half vs second half
        mid_point = len(data) // 2
        first_half = len(data[:mid_point])
        second_half = len(data[mid_point:])
        
        change = (second_half - first_half) / first_half if first_half > 0 else 0
        
        if change > 0.2:
            return 'increasing'
        elif change < -0.2:
            return 'decreasing'
        else:
            return 'stable'
    
    def _calculate_risk_score(self, stats: Dict) -> int:
        """Calculate overall risk score (0-100)"""
        if stats['total_threats'] == 0:
            return 0
        
        # Weighted risk calculation
        critical_weight = stats.get('critical_threats', 0) * 10
        high_weight = stats.get('high_threats', 0) * 5
        volume_weight = min(stats['total_threats'] / 100, 20)
        
        risk_score = min(critical_weight + high_weight + volume_weight, 100)
        return int(risk_score)
    
    def _generate_ai_insights(self, stats: Dict, data: pd.DataFrame) -> Dict:
        """Generate AI-powered insights using OpenAI"""
        try:
            import openai
            
            # Create context for AI
            context = f"""
            Threat Intelligence Summary for the Past Period:
            - Total Threats: {stats['total_threats']}
            - Critical Threats: {stats['critical_threats']}
            - Top Attack Type: {stats['top_attack_type']}
            - Top Source Country: {stats['top_country']}
            - Trend: {stats['threat_trend']}
            
            Generate a concise executive summary and actionable recommendations.
            """
            
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a cybersecurity analyst providing threat intelligence summaries."},
                    {"role": "user", "content": context}
                ],
                max_tokens=500,
                temperature=0.7
            )
            
            ai_summary = response.choices[0].message.content
            
            return {
                'summary': ai_summary,
                'findings': self._extract_findings_from_ai(ai_summary),
                'recommendations': self._extract_recommendations_from_ai(ai_summary)
            }
            
        except Exception as e:
            logger.error(f"AI generation failed: {e}")
            return self._generate_rule_based_insights(stats, data)
    
    def _generate_rule_based_insights(self, stats: Dict, data: pd.DataFrame) -> Dict:
        """Generate rule-based insights (fallback)"""
        # Executive summary
        trend_text = {
            'increasing': 'rising rapidly',
            'decreasing': 'declining',
            'stable': 'remaining stable'
        }.get(stats['threat_trend'], 'stable')
        
        summary = f"""
        Threat Landscape Summary:
        
        The organization detected {stats['total_threats']} threats in the analyzed period, 
        with {stats['critical_threats']} classified as critical severity. The threat volume 
        is {trend_text}. The primary attack vector is {stats['top_attack_type']}, with 
        significant activity originating from {stats['top_country']}.
        
        Risk Level: {'HIGH' if stats['critical_threats'] > 10 else 'MODERATE' if stats['critical_threats'] > 5 else 'LOW'}
        """
        
        # Key findings
        findings = [
            f"{stats['top_attack_type']} attacks are the most prevalent threat vector",
            f"{stats['critical_threats']} critical threats require immediate attention",
            f"Threat activity from {stats['top_country']} shows highest concentration",
            f"Overall threat trend is {stats['threat_trend']}"
        ]
        
        # Add conditional findings
        if stats['critical_threats'] > 20:
            findings.append("⚠️ Critical threat volume exceeds normal baseline")
        
        if stats['threat_trend'] == 'increasing':
            findings.append("⚠️ Threat volume trending upward - increased vigilance required")
        
        # Recommendations
        recommendations = []
        
        if stats['critical_threats'] > 10:
            recommendations.append("🔴 IMMEDIATE: Review and respond to all critical alerts within 1 hour")
        
        recommendations.extend([
            f"🎯 PRIORITY: Strengthen defenses against {stats['top_attack_type']} attacks",
            f"🌍 MONITOR: Increase monitoring of traffic from {stats['top_country']}",
            "🔍 INVESTIGATE: Conduct threat hunting for indicators of compromise",
            "📊 UPDATE: Refresh threat signatures and detection rules",
            "👥 TRAIN: Provide security awareness training on current threat landscape"
        ])
        
        if stats['threat_trend'] == 'increasing':
            recommendations.insert(1, "⚡ URGENT: Escalate security posture due to increasing threat volume")
        
        return {
            'summary': summary.strip(),
            'findings': findings,
            'recommendations': recommendations
        }
    
    def _extract_findings_from_ai(self, text: str) -> List[str]:
        """Extract key findings from AI-generated text"""
        # Simple extraction (can be enhanced with NLP)
        lines = text.split('\n')
        findings = [line.strip() for line in lines if line.strip() and 
                   any(keyword in line.lower() for keyword in 
                       ['finding', 'detected', 'observed', 'identified', '-'])]
        return findings[:5]  # Top 5 findings
    
    def _extract_recommendations_from_ai(self, text: str) -> List[str]:
        """Extract recommendations from AI-generated text"""
        lines = text.split('\n')
        recommendations = [line.strip() for line in lines if line.strip() and 
                          any(keyword in line.lower() for keyword in 
                              ['recommend', 'should', 'must', 'action', '-'])]
        return recommendations[:6]  # Top 6 recommendations
    
    def _get_default_summary(self) -> Dict:
        """Return default summary when data is unavailable"""
        return {
            'period': 'unknown',
            'generated_at': datetime.now().isoformat(),
            'statistics': {
                'total_threats': 0,
                'critical_threats': 0,
                'top_attack_type': 'None',
                'top_country': 'None',
                'threat_trend': 'stable'
            },
            'executive_summary': 'No threat data available for the selected period.',
            'key_findings': ['Insufficient data for analysis'],
            'recommendations': ['Verify data collection systems are operational'],
            'risk_score': 0
        }
    
    def generate_ioc_summary(self, data: pd.DataFrame) -> Dict:
        """
        Extract and summarize Indicators of Compromise (IOCs)
        
        Args:
            data: Threat intelligence DataFrame
            
        Returns:
            Dictionary with IOC summary
        """
        try:
            # Extract unique IOCs by type
            ioc_summary = {
                'ip_addresses': self._extract_ips(data),
                'domains': self._extract_domains(data),
                'file_hashes': self._extract_hashes(data),
                'attack_patterns': self._extract_patterns(data),
                'total_iocs': 0
            }
            
            ioc_summary['total_iocs'] = sum(
                len(v) for v in ioc_summary.values() if isinstance(v, list)
            )
            
            return ioc_summary
            
        except Exception as e:
            logger.error(f"Error generating IOC summary: {e}")
            return {'total_iocs': 0}
    
    def _extract_ips(self, data: pd.DataFrame) -> List[str]:
        """Extract IP addresses from data"""
        # Placeholder - would use regex patterns in production
        return []
    
    def _extract_domains(self, data: pd.DataFrame) -> List[str]:
        """Extract domains from data"""
        return []
    
    def _extract_hashes(self, data: pd.DataFrame) -> List[str]:
        """Extract file hashes from data"""
        return []
    
    def _extract_patterns(self, data: pd.DataFrame) -> List[str]:
        """Extract attack patterns"""
        if data.empty:
            return []
        
        # Get common attack patterns
        patterns = data['attack_type'].value_counts().head(5).index.tolist()
        return patterns


if __name__ == "__main__":
    # Test the summarizer
    import numpy as np
    
    # Create sample data
    sample_data = pd.DataFrame({
        'date': pd.date_range(start='2025-01-01', periods=100, freq='H'),
        'attack_type': np.random.choice(['Phishing', 'Ransomware', 'DDoS'], 100),
        'country': np.random.choice(['USA', 'China', 'Russia'], 100),
        'severity': np.random.choice(['Critical', 'High', 'Medium'], 100),
        'threat_score': np.random.randint(30, 100, 100)
    })
    
    # Generate summary
    summarizer = ThreatIntelligenceSummarizer()
    summary = summarizer.generate_executive_summary(sample_data, '24h')
    
    print("Executive Summary:")
    print(summary['executive_summary'])
    print("\nKey Findings:")
    for finding in summary['key_findings']:
        print(f"  - {finding}")
    print("\nRecommendations:")
    for rec in summary['recommendations']:
        print(f"  - {rec}")
    print(f"\nOverall Risk Score: {summary['risk_score']}/100")
