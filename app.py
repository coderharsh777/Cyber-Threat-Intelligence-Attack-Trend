"""
Cyber Threat Intelligence & Attack Trend Dashboard
Main Streamlit Application
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import logging
from pathlib import Path

# Import custom modules
from data_collectors import OTXCollector, AbuseIPDBCollector, KaggleCollector
from data_processing import ThreatDataProcessor, ThreatDataAggregator
from ml_models import ThreatPredictor
from config import DASHBOARD_TITLE, DASHBOARD_ICON, DATA_DIR

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title=DASHBOARD_TITLE,
    page_icon=DASHBOARD_ICON,
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #FF4B4B;
        text-align: center;
        padding: 1rem;
    }
    .metric-card {
        background-color: #262730;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #FF4B4B;
    }
    .stMetric {
        background-color: #262730;
        padding: 1rem;
        border-radius: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_data(ttl=3600)
def load_and_process_data():
    """Load and process data from all sources"""
    try:
        with st.spinner('🔄 Collecting threat intelligence data...'):
            # Initialize collectors
            otx_collector = OTXCollector()
            abuse_collector = AbuseIPDBCollector()
            kaggle_collector = KaggleCollector()
            
            # Collect data
            otx_data = otx_collector.collect_pulses(days=30)
            abuse_data = abuse_collector.collect_reports(days=30)
            kaggle_data = kaggle_collector.collect_cyber_attacks_data()
            
            # Process data
            processor = ThreatDataProcessor()
            otx_processed = processor.process_otx_data(otx_data)
            abuse_processed = processor.process_abuseipdb_data(abuse_data)
            kaggle_processed = processor.process_kaggle_data(kaggle_data)
            
            # Merge all sources
            unified_data = processor.merge_all_sources(
                otx_processed, abuse_processed, kaggle_processed
            )
            
            logger.info(f"Loaded {len(unified_data)} total threat records")
            
            return unified_data
            
    except Exception as e:
        logger.error(f"Error loading data: {e}")
        st.error(f"Error loading data: {e}")
        return pd.DataFrame()


@st.cache_data(ttl=3600)
def aggregate_data(unified_data):
    """Aggregate data for visualizations"""
    try:
        aggregator = ThreatDataAggregator()
        
        aggregated = {
            'attack_types': aggregator.aggregate_by_attack_type(unified_data),
            'countries': aggregator.aggregate_by_country(unified_data),
            'industries': aggregator.aggregate_by_industry(unified_data),
            'monthly': aggregator.aggregate_by_time_period(unified_data, period='M'),
            'daily': aggregator.aggregate_by_time_period(unified_data, period='D'),
            'severity': aggregator.aggregate_by_severity(unified_data),
            'statistics': aggregator.calculate_statistics(unified_data),
            'geo_distribution': aggregator.get_geographic_distribution(unified_data)
        }
        
        return aggregated
        
    except Exception as e:
        logger.error(f"Error aggregating data: {e}")
        return {}


def display_overview(unified_data, aggregated):
    """Display overview dashboard"""
    st.markdown('<div class="main-header">🛡️ Cyber Threat Intelligence Dashboard</div>', 
                unsafe_allow_html=True)
    
    if unified_data.empty:
        st.warning("No data available. Please check your data sources.")
        return
    
    # Key Metrics
    stats = aggregated.get('statistics', {})
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric(
            "Total Attacks",
            f"{stats.get('total_attacks', 0):,}",
            delta=f"+{int(stats.get('avg_daily_attacks', 0))} daily avg"
        )
    
    with col2:
        st.metric(
            "Attack Types",
            stats.get('unique_attack_types', 0)
        )
    
    with col3:
        st.metric(
            "Countries Affected",
            stats.get('unique_countries', 0)
        )
    
    with col4:
        st.metric(
            "Critical Threats",
            stats.get('critical_attacks', 0),
            delta="High Priority"
        )
    
    with col5:
        st.metric(
            "Avg Threat Score",
            f"{stats.get('avg_threat_score', 0):.1f}/100"
        )
    
    st.divider()
    
    # Attack Trends
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("📈 Attack Volume Trends")
        daily_data = aggregated.get('daily', pd.DataFrame())
        
        if not daily_data.empty:
            # Calculate moving average
            daily_data['MA_7'] = daily_data['count'].rolling(window=7, min_periods=1).mean()
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=daily_data['date'],
                y=daily_data['count'],
                mode='lines',
                name='Daily Attacks',
                line=dict(color='#FF4B4B', width=1),
                fill='tozeroy',
                fillcolor='rgba(255, 75, 75, 0.1)'
            ))
            fig.add_trace(go.Scatter(
                x=daily_data['date'],
                y=daily_data['MA_7'],
                mode='lines',
                name='7-Day Moving Average',
                line=dict(color='#00CC96', width=2, dash='dash')
            ))
            
            fig.update_layout(
                template='plotly_dark',
                height=400,
                hovermode='x unified',
                xaxis_title='Date',
                yaxis_title='Number of Attacks'
            )
            
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("🎯 Severity Distribution")
        severity_data = aggregated.get('severity', pd.DataFrame())
        
        if not severity_data.empty:
            colors = {
                'Critical': '#8B0000',
                'High': '#FF4B4B',
                'Medium': '#FFA500',
                'Low': '#FFD700',
                'Unknown': '#808080'
            }
            severity_colors = [colors.get(s, '#808080') for s in severity_data['severity']]
            
            fig = go.Figure(data=[go.Pie(
                labels=severity_data['severity'],
                values=severity_data['count'],
                hole=0.4,
                marker_colors=severity_colors
            )])
            
            fig.update_layout(
                template='plotly_dark',
                height=400,
                showlegend=True
            )
            
            st.plotly_chart(fig, use_container_width=True)


def display_attack_analysis(unified_data, aggregated):
    """Display attack type analysis"""
    st.header("🎯 Attack Type Analysis")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("Top Attack Types")
        attack_data = aggregated.get('attack_types', pd.DataFrame())
        
        if not attack_data.empty:
            fig = px.bar(
                attack_data.head(10),
                x='count',
                y='attack_type',
                orientation='h',
                color='count',
                color_continuous_scale='Reds',
                text='count'
            )
            
            fig.update_layout(
                template='plotly_dark',
                height=500,
                xaxis_title='Number of Attacks',
                yaxis_title='Attack Type',
                showlegend=False
            )
            
            fig.update_traces(textposition='outside')
            
            st.plotly_chart(fig, use_container_width=True)
            
            # Show data table
            st.dataframe(
                attack_data.head(10),
                use_container_width=True,
                hide_index=True
            )
    
    with col2:
        st.subheader("Attack Type Distribution Over Time")
        
        if not unified_data.empty:
            # Get top 5 attack types
            top_attacks = aggregated.get('attack_types', pd.DataFrame()).head(5)['attack_type'].tolist()
            
            # Filter and aggregate by month
            monthly_by_type = unified_data[unified_data['attack_type'].isin(top_attacks)].copy()
            monthly_by_type['date'] = pd.to_datetime(monthly_by_type['date'])
            monthly_by_type['month'] = monthly_by_type['date'].dt.to_period('M').astype(str)
            
            monthly_counts = monthly_by_type.groupby(['month', 'attack_type']).size().reset_index(name='count')
            
            fig = px.line(
                monthly_counts,
                x='month',
                y='count',
                color='attack_type',
                markers=True
            )
            
            fig.update_layout(
                template='plotly_dark',
                height=500,
                xaxis_title='Month',
                yaxis_title='Number of Attacks',
                legend_title='Attack Type'
            )
            
            st.plotly_chart(fig, use_container_width=True)


def display_geographic_analysis(unified_data, aggregated):
    """Display geographic threat analysis"""
    st.header("🌍 Geographic Threat Analysis")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Global Threat Map")
        geo_data = aggregated.get('geo_distribution', pd.DataFrame())
        
        if not geo_data.empty:
            fig = px.choropleth(
                geo_data,
                locations='iso_alpha',
                color='count',
                hover_name='country',
                hover_data={'iso_alpha': False, 'count': ':,'},
                color_continuous_scale='Reds',
                labels={'count': 'Number of Attacks'}
            )
            
            fig.update_layout(
                template='plotly_dark',
                height=500,
                geo=dict(
                    showframe=False,
                    showcoastlines=True,
                    projection_type='natural earth'
                )
            )
            
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Top Attacking Countries")
        country_data = aggregated.get('countries', pd.DataFrame())
        
        if not country_data.empty:
            fig = px.bar(
                country_data.head(15),
                x='count',
                y='country',
                orientation='h',
                color='count',
                color_continuous_scale='Reds'
            )
            
            fig.update_layout(
                template='plotly_dark',
                height=500,
                xaxis_title='Number of Attacks',
                yaxis_title='Country',
                showlegend=False
            )
            
            st.plotly_chart(fig, use_container_width=True)


def display_industry_analysis(unified_data, aggregated):
    """Display industry sector analysis"""
    st.header("🏭 Industry Sector Analysis")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("Attacks by Industry")
        industry_data = aggregated.get('industries', pd.DataFrame())
        
        if not industry_data.empty:
            fig = px.pie(
                industry_data,
                values='count',
                names='industry',
                color_discrete_sequence=px.colors.sequential.Reds_r
            )
            
            fig.update_layout(
                template='plotly_dark',
                height=500
            )
            
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Industry Risk Profile")
        
        if not industry_data.empty:
            # Calculate risk score (normalized count)
            industry_data['risk_score'] = (industry_data['count'] / industry_data['count'].max() * 100).round(1)
            
            fig = px.bar(
                industry_data.sort_values('risk_score', ascending=True).tail(10),
                x='risk_score',
                y='industry',
                orientation='h',
                color='risk_score',
                color_continuous_scale='Reds',
                text='risk_score'
            )
            
            fig.update_layout(
                template='plotly_dark',
                height=500,
                xaxis_title='Risk Score',
                yaxis_title='Industry',
                showlegend=False
            )
            
            fig.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
            
            st.plotly_chart(fig, use_container_width=True)


def display_predictions(unified_data):
    """Display ML predictions"""
    st.header("🔮 Predictive Analytics")
    
    if unified_data.empty:
        st.warning("Insufficient data for predictions")
        return
    
    try:
        with st.spinner('Training prediction models...'):
            predictor = ThreatPredictor()
            
            # Prepare time series data
            ts_data = predictor.prepare_time_series_data(unified_data)
            
            if len(ts_data) < 30:
                st.warning("Insufficient historical data for reliable predictions (minimum 30 days required)")
                return
            
            # Train models
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("Model Training Results")
                rf_perf = predictor.train_regression_model(ts_data, 'random_forest')
                linear_perf = predictor.train_regression_model(ts_data, 'linear')
                
                if rf_perf:
                    st.success(f"✅ Random Forest - RMSE: {rf_perf['rmse']:.2f}, R²: {rf_perf['r2_score']:.3f}")
                if linear_perf:
                    st.info(f"ℹ️ Linear Regression - RMSE: {linear_perf['rmse']:.2f}, R²: {linear_perf['r2_score']:.3f}")
            
            with col2:
                st.subheader("Prediction Settings")
                pred_days = st.slider("Forecast Period (days)", 7, 60, 30)
                model_choice = st.selectbox("Model", ['random_forest', 'linear'])
            
            # Generate predictions
            predictions = predictor.predict_future(ts_data, days=pred_days, model_type=model_choice)
            
            if not predictions.empty:
                st.subheader("📊 Attack Volume Forecast")
                
                # Combine historical and predicted data
                historical = ts_data[['date', 'count']].tail(60).copy()
                historical['type'] = 'Historical'
                historical['lower_bound'] = historical['count']
                historical['upper_bound'] = historical['count']
                historical.rename(columns={'count': 'predicted_count'}, inplace=True)
                
                predictions['type'] = 'Predicted'
                
                combined = pd.concat([historical, predictions], ignore_index=True)
                
                fig = go.Figure()
                
                # Historical data
                fig.add_trace(go.Scatter(
                    x=historical['date'],
                    y=historical['predicted_count'],
                    mode='lines',
                    name='Historical',
                    line=dict(color='#00CC96', width=2)
                ))
                
                # Predictions
                fig.add_trace(go.Scatter(
                    x=predictions['date'],
                    y=predictions['predicted_count'],
                    mode='lines',
                    name='Forecast',
                    line=dict(color='#FF4B4B', width=2, dash='dash')
                ))
                
                # Confidence interval
                fig.add_trace(go.Scatter(
                    x=predictions['date'],
                    y=predictions['upper_bound'],
                    mode='lines',
                    line=dict(width=0),
                    showlegend=False
                ))
                
                fig.add_trace(go.Scatter(
                    x=predictions['date'],
                    y=predictions['lower_bound'],
                    mode='lines',
                    line=dict(width=0),
                    fillcolor='rgba(255, 75, 75, 0.2)',
                    fill='tonexty',
                    name='Confidence Interval'
                ))
                
                fig.update_layout(
                    template='plotly_dark',
                    height=500,
                    xaxis_title='Date',
                    yaxis_title='Number of Attacks',
                    hovermode='x unified'
                )
                
                st.plotly_chart(fig, use_container_width=True)
                
                # Predictions summary
                st.subheader("📋 Forecast Summary")
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    avg_pred = predictions['predicted_count'].mean()
                    st.metric("Avg. Daily Attacks (Forecast)", f"{avg_pred:.1f}")
                
                with col2:
                    total_pred = predictions['predicted_count'].sum()
                    st.metric(f"Total Attacks ({pred_days} days)", f"{total_pred:.0f}")
                
                with col3:
                    trend = "📈 Increasing" if predictions['predicted_count'].iloc[-1] > predictions['predicted_count'].iloc[0] else "📉 Decreasing"
                    st.metric("Trend", trend)
                
                # Anomaly detection
                st.subheader("🚨 Anomaly Detection")
                anomalies_df = predictor.detect_anomalies(ts_data)
                
                if not anomalies_df.empty:
                    anomalies = anomalies_df[anomalies_df['is_anomaly']]
                    st.info(f"Detected {len(anomalies)} anomalous days in historical data")
                    
                    if len(anomalies) > 0:
                        st.dataframe(
                            anomalies[['date', 'count', 'z_score']].sort_values('date', ascending=False).head(10),
                            use_container_width=True,
                            hide_index=True
                        )
    
    except Exception as e:
        logger.error(f"Error in predictions: {e}")
        st.error(f"Error generating predictions: {e}")


def main():
    """Main application"""
    
    # Sidebar
    with st.sidebar:
        st.markdown("# 🛡️ TIP")
        st.title("Navigation")
        
        page = st.radio(
            "Select View",
            ["📊 Overview", "🎯 Attack Analysis", "🌍 Geographic Analysis", 
             "🏭 Industry Analysis", "🔮 Predictions"]
        )
        
        st.divider()
        
        st.subheader("Data Sources")
        st.info("""
        - AlienVault OTX
        - AbuseIPDB
        - Kaggle Datasets
        """)
        
        if st.button("🔄 Refresh Data", use_container_width=True):
            st.cache_data.clear()
            st.rerun()
        
        st.divider()
        
        st.caption(f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Load data
    unified_data = load_and_process_data()
    
    if not unified_data.empty:
        aggregated = aggregate_data(unified_data)
        
        # Display selected page
        if page == "📊 Overview":
            display_overview(unified_data, aggregated)
        elif page == "🎯 Attack Analysis":
            display_attack_analysis(unified_data, aggregated)
        elif page == "🌍 Geographic Analysis":
            display_geographic_analysis(unified_data, aggregated)
        elif page == "🏭 Industry Analysis":
            display_industry_analysis(unified_data, aggregated)
        elif page == "🔮 Predictions":
            display_predictions(unified_data)
    else:
        st.error("Failed to load data. Please check your configuration and try again.")


if __name__ == "__main__":
    main()
