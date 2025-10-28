"""
Threat Prediction Module
Uses ML models to predict future attack volumes and trends
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Tuple, Dict, Optional
import logging
import warnings
import pickle
from pathlib import Path

from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
from sklearn.preprocessing import StandardScaler

try:
    from prophet import Prophet
    PROPHET_AVAILABLE = True
except ImportError:
    PROPHET_AVAILABLE = False
    logging.warning("Prophet not available, using alternative models")

from config import MODELS_DIR, PREDICTION_DAYS, TRAIN_TEST_SPLIT

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
warnings.filterwarnings('ignore')


class ThreatPredictor:
    """Predicts future threat trends using machine learning"""
    
    def __init__(self):
        """Initialize the threat predictor"""
        self.models = {}
        self.scalers = {}
        self.model_performance = {}
    
    def prepare_time_series_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Prepare time series data for prediction
        
        Args:
            df: Unified threat data DataFrame
            
        Returns:
            Time series DataFrame with features
        """
        try:
            if df.empty:
                return pd.DataFrame()
            
            # Ensure date column is datetime
            df['date'] = pd.to_datetime(df['date'])
            
            # Aggregate by date
            daily_counts = df.groupby(df['date'].dt.date).size().reset_index()
            daily_counts.columns = ['date', 'count']
            daily_counts['date'] = pd.to_datetime(daily_counts['date'])
            daily_counts = daily_counts.sort_values('date')
            
            # Fill missing dates
            date_range = pd.date_range(
                start=daily_counts['date'].min(),
                end=daily_counts['date'].max(),
                freq='D'
            )
            daily_counts = daily_counts.set_index('date').reindex(date_range, fill_value=0).reset_index()
            daily_counts.columns = ['date', 'count']
            
            # Add time-based features
            daily_counts['day_of_week'] = daily_counts['date'].dt.dayofweek
            daily_counts['day_of_month'] = daily_counts['date'].dt.day
            daily_counts['month'] = daily_counts['date'].dt.month
            daily_counts['quarter'] = daily_counts['date'].dt.quarter
            daily_counts['year'] = daily_counts['date'].dt.year
            
            # Add rolling statistics
            daily_counts['rolling_mean_7d'] = daily_counts['count'].rolling(window=7, min_periods=1).mean()
            daily_counts['rolling_mean_30d'] = daily_counts['count'].rolling(window=30, min_periods=1).mean()
            daily_counts['rolling_std_7d'] = daily_counts['count'].rolling(window=7, min_periods=1).std().fillna(0)
            
            # Add lag features
            for lag in [1, 7, 14]:
                daily_counts[f'lag_{lag}d'] = daily_counts['count'].shift(lag).fillna(0)
            
            logger.info(f"Prepared time series data with {len(daily_counts)} days")
            
            return daily_counts
            
        except Exception as e:
            logger.error(f"Error preparing time series data: {e}")
            return pd.DataFrame()
    
    def train_regression_model(self, ts_data: pd.DataFrame, model_type: str = 'random_forest') -> Dict:
        """
        Train regression model for prediction
        
        Args:
            ts_data: Time series DataFrame with features
            model_type: Type of model ('linear', 'random_forest')
            
        Returns:
            Dictionary with model performance metrics
        """
        try:
            if ts_data.empty or len(ts_data) < 30:
                logger.warning("Insufficient data for training")
                return {}
            
            # Prepare features
            feature_cols = ['day_of_week', 'day_of_month', 'month', 'quarter',
                          'rolling_mean_7d', 'rolling_mean_30d', 'rolling_std_7d',
                          'lag_1d', 'lag_7d', 'lag_14d']
            
            # Remove rows with NaN
            ts_data = ts_data.dropna()
            
            if len(ts_data) < 30:
                logger.warning("Insufficient clean data after removing NaN")
                return {}
            
            X = ts_data[feature_cols].values
            y = ts_data['count'].values
            
            # Split data
            split_idx = int(len(X) * TRAIN_TEST_SPLIT)
            X_train, X_test = X[:split_idx], X[split_idx:]
            y_train, y_test = y[:split_idx], y[split_idx:]
            
            # Scale features
            scaler = StandardScaler()
            X_train_scaled = scaler.fit_transform(X_train)
            X_test_scaled = scaler.transform(X_test)
            
            # Train model
            if model_type == 'linear':
                model = LinearRegression()
            else:  # random_forest
                model = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
            
            model.fit(X_train_scaled, y_train)
            
            # Make predictions
            y_pred = model.predict(X_test_scaled)
            y_pred = np.maximum(y_pred, 0)  # Ensure non-negative predictions
            
            # Calculate metrics
            mse = mean_squared_error(y_test, y_pred)
            rmse = np.sqrt(mse)
            mae = mean_absolute_error(y_test, y_pred)
            r2 = r2_score(y_test, y_pred)
            
            # Store model and scaler
            self.models[model_type] = model
            self.scalers[model_type] = scaler
            
            performance = {
                'model_type': model_type,
                'rmse': rmse,
                'mae': mae,
                'r2_score': r2,
                'train_size': len(X_train),
                'test_size': len(X_test)
            }
            
            self.model_performance[model_type] = performance
            
            logger.info(f"Trained {model_type} model - RMSE: {rmse:.2f}, R²: {r2:.3f}")
            
            # Save model
            self._save_model(model, scaler, model_type)
            
            return performance
            
        except Exception as e:
            logger.error(f"Error training regression model: {e}")
            return {}
    
    def train_prophet_model(self, ts_data: pd.DataFrame) -> Dict:
        """
        Train Prophet model for time series forecasting
        
        Args:
            ts_data: Time series DataFrame
            
        Returns:
            Dictionary with model performance metrics
        """
        if not PROPHET_AVAILABLE:
            logger.warning("Prophet not available")
            return {}
        
        try:
            if ts_data.empty or len(ts_data) < 30:
                logger.warning("Insufficient data for Prophet training")
                return {}
            
            # Prepare data for Prophet
            prophet_df = ts_data[['date', 'count']].copy()
            prophet_df.columns = ['ds', 'y']
            
            # Split data
            split_idx = int(len(prophet_df) * TRAIN_TEST_SPLIT)
            train_df = prophet_df[:split_idx]
            test_df = prophet_df[split_idx:]
            
            # Train model
            model = Prophet(
                daily_seasonality=True,
                weekly_seasonality=True,
                yearly_seasonality=True,
                seasonality_mode='multiplicative'
            )
            model.fit(train_df)
            
            # Make predictions
            future = model.make_future_dataframe(periods=len(test_df))
            forecast = model.predict(future)
            
            # Evaluate on test set
            test_predictions = forecast.iloc[split_idx:]['yhat'].values
            y_test = test_df['y'].values
            
            # Calculate metrics
            mse = mean_squared_error(y_test, test_predictions)
            rmse = np.sqrt(mse)
            mae = mean_absolute_error(y_test, test_predictions)
            r2 = r2_score(y_test, test_predictions)
            
            # Store model
            self.models['prophet'] = model
            
            performance = {
                'model_type': 'prophet',
                'rmse': rmse,
                'mae': mae,
                'r2_score': r2,
                'train_size': len(train_df),
                'test_size': len(test_df)
            }
            
            self.model_performance['prophet'] = performance
            
            logger.info(f"Trained Prophet model - RMSE: {rmse:.2f}, R²: {r2:.3f}")
            
            # Save model
            self._save_model(model, None, 'prophet')
            
            return performance
            
        except Exception as e:
            logger.error(f"Error training Prophet model: {e}")
            return {}
    
    def predict_future(self, ts_data: pd.DataFrame, days: int = None, 
                       model_type: str = 'random_forest') -> pd.DataFrame:
        """
        Predict future attack volumes
        
        Args:
            ts_data: Historical time series data
            days: Number of days to predict
            model_type: Model to use for prediction
            
        Returns:
            DataFrame with predictions
        """
        days = days or PREDICTION_DAYS
        
        try:
            if model_type == 'prophet' and PROPHET_AVAILABLE and 'prophet' in self.models:
                return self._predict_prophet(ts_data, days)
            elif model_type in self.models:
                return self._predict_regression(ts_data, days, model_type)
            else:
                logger.warning(f"Model {model_type} not available, using simple moving average")
                return self._predict_simple(ts_data, days)
                
        except Exception as e:
            logger.error(f"Error making predictions: {e}")
            return self._predict_simple(ts_data, days)
    
    def _predict_prophet(self, ts_data: pd.DataFrame, days: int) -> pd.DataFrame:
        """Make predictions using Prophet model"""
        try:
            model = self.models['prophet']
            
            # Create future dataframe
            future = model.make_future_dataframe(periods=days)
            forecast = model.predict(future)
            
            # Get predictions for future dates
            predictions = forecast.tail(days)[['ds', 'yhat', 'yhat_lower', 'yhat_upper']].copy()
            predictions.columns = ['date', 'predicted_count', 'lower_bound', 'upper_bound']
            predictions['predicted_count'] = predictions['predicted_count'].apply(lambda x: max(0, x))
            predictions['lower_bound'] = predictions['lower_bound'].apply(lambda x: max(0, x))
            predictions['upper_bound'] = predictions['upper_bound'].apply(lambda x: max(0, x))
            
            logger.info(f"Generated {days}-day forecast using Prophet")
            
            return predictions
            
        except Exception as e:
            logger.error(f"Error in Prophet prediction: {e}")
            return pd.DataFrame()
    
    def _predict_regression(self, ts_data: pd.DataFrame, days: int, model_type: str) -> pd.DataFrame:
        """Make predictions using regression model"""
        try:
            model = self.models[model_type]
            scaler = self.scalers[model_type]
            
            predictions = []
            last_date = ts_data['date'].max()
            
            # Use last known values for features
            last_row = ts_data.iloc[-1].copy()
            
            for i in range(days):
                pred_date = last_date + timedelta(days=i+1)
                
                # Create features for prediction
                features = {
                    'day_of_week': pred_date.dayofweek,
                    'day_of_month': pred_date.day,
                    'month': pred_date.month,
                    'quarter': (pred_date.month - 1) // 3 + 1,
                    'rolling_mean_7d': last_row['rolling_mean_7d'],
                    'rolling_mean_30d': last_row['rolling_mean_30d'],
                    'rolling_std_7d': last_row['rolling_std_7d'],
                    'lag_1d': last_row['count'],
                    'lag_7d': last_row.get('lag_7d', last_row['count']),
                    'lag_14d': last_row.get('lag_14d', last_row['count'])
                }
                
                X_pred = np.array(list(features.values())).reshape(1, -1)
                X_pred_scaled = scaler.transform(X_pred)
                
                pred_count = model.predict(X_pred_scaled)[0]
                pred_count = max(0, pred_count)
                
                predictions.append({
                    'date': pred_date,
                    'predicted_count': pred_count,
                    'lower_bound': max(0, pred_count * 0.8),
                    'upper_bound': pred_count * 1.2
                })
                
                # Update last_row for next prediction
                last_row['count'] = pred_count
            
            predictions_df = pd.DataFrame(predictions)
            
            logger.info(f"Generated {days}-day forecast using {model_type}")
            
            return predictions_df
            
        except Exception as e:
            logger.error(f"Error in regression prediction: {e}")
            return pd.DataFrame()
    
    def _predict_simple(self, ts_data: pd.DataFrame, days: int) -> pd.DataFrame:
        """Simple moving average prediction as fallback"""
        try:
            # Calculate average from last 30 days
            recent_data = ts_data.tail(30)
            avg_count = recent_data['count'].mean()
            
            last_date = ts_data['date'].max()
            predictions = []
            
            for i in range(days):
                pred_date = last_date + timedelta(days=i+1)
                predictions.append({
                    'date': pred_date,
                    'predicted_count': avg_count,
                    'lower_bound': avg_count * 0.8,
                    'upper_bound': avg_count * 1.2
                })
            
            predictions_df = pd.DataFrame(predictions)
            
            logger.info(f"Generated {days}-day forecast using simple moving average")
            
            return predictions_df
            
        except Exception as e:
            logger.error(f"Error in simple prediction: {e}")
            return pd.DataFrame()
    
    def detect_anomalies(self, ts_data: pd.DataFrame, std_threshold: float = 3.0) -> pd.DataFrame:
        """
        Detect anomalies in attack patterns
        
        Args:
            ts_data: Time series data
            std_threshold: Number of standard deviations for anomaly detection
            
        Returns:
            DataFrame with anomaly flags
        """
        try:
            if ts_data.empty:
                return pd.DataFrame()
            
            df = ts_data.copy()
            
            # Calculate z-score
            mean = df['count'].mean()
            std = df['count'].std()
            df['z_score'] = (df['count'] - mean) / std if std > 0 else 0
            
            # Flag anomalies
            df['is_anomaly'] = df['z_score'].abs() > std_threshold
            
            # Calculate rolling statistics for context
            df['expected_range_lower'] = mean - (std_threshold * std)
            df['expected_range_upper'] = mean + (std_threshold * std)
            
            anomalies = df[df['is_anomaly']]
            
            logger.info(f"Detected {len(anomalies)} anomalies")
            
            return df
            
        except Exception as e:
            logger.error(f"Error detecting anomalies: {e}")
            return ts_data
    
    def _save_model(self, model, scaler, model_name: str):
        """Save model to disk"""
        try:
            model_path = MODELS_DIR / f'{model_name}_model.pkl'
            with open(model_path, 'wb') as f:
                pickle.dump({'model': model, 'scaler': scaler}, f)
            logger.info(f"Saved model to {model_path}")
        except Exception as e:
            logger.error(f"Error saving model: {e}")
    
    def load_model(self, model_name: str) -> bool:
        """Load model from disk"""
        try:
            model_path = MODELS_DIR / f'{model_name}_model.pkl'
            if model_path.exists():
                with open(model_path, 'rb') as f:
                    data = pickle.load(f)
                    self.models[model_name] = data['model']
                    self.scalers[model_name] = data.get('scaler')
                logger.info(f"Loaded model from {model_path}")
                return True
            return False
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            return False


if __name__ == "__main__":
    # Test the predictor
    predictor = ThreatPredictor()
    print("Threat predictor initialized successfully")
