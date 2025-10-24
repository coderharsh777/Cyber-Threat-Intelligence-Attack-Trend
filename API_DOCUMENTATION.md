# API Documentation

## Data Collectors API

### OTXCollector

Collects threat intelligence from AlienVault Open Threat Exchange.

#### Initialization
```python
from data_collectors import OTXCollector

collector = OTXCollector(api_key="your_api_key")
# Or use environment variable
collector = OTXCollector()  # Reads from OTX_API_KEY
```

#### Methods

##### `collect_pulses(days: int = 7, limit: int = None) -> pd.DataFrame`
Collects threat pulses from the last N days.

**Parameters:**
- `days` (int): Number of days to look back (default: 7)
- `limit` (int): Maximum number of pulses (default: from config)

**Returns:**
- DataFrame with columns:
  - `pulse_id`: Unique pulse identifier
  - `name`: Pulse name
  - `description`: Threat description
  - `created`: Creation timestamp
  - `tags`: Comma-separated tags
  - `targeted_countries`: Targeted countries
  - `industries`: Affected industries
  - `indicator_count`: Number of indicators

**Example:**
```python
collector = OTXCollector()
pulses = collector.collect_pulses(days=30, limit=50)
print(f"Collected {len(pulses)} pulses")
```

##### `collect_indicators(pulse_ids: List[str] = None) -> pd.DataFrame`
Collects indicators from specific pulses.

**Parameters:**
- `pulse_ids` (List[str]): List of pulse IDs (default: recent pulses)

**Returns:**
- DataFrame with indicator information

---

### AbuseIPDBCollector

Collects IP abuse reports and blacklist data.

#### Initialization
```python
from data_collectors import AbuseIPDBCollector

collector = AbuseIPDBCollector(api_key="your_api_key")
# Or use environment variable
collector = AbuseIPDBCollector()  # Reads from ABUSEIPDB_API_KEY
```

#### Methods

##### `collect_blacklist(confidence_minimum: int = 50, limit: int = 10000) -> pd.DataFrame`
Collects blacklisted IP addresses.

**Parameters:**
- `confidence_minimum` (int): Minimum confidence score 0-100 (default: 50)
- `limit` (int): Maximum IPs to retrieve (default: 10000)

**Returns:**
- DataFrame with columns:
  - `ipAddress`: IP address
  - `countryCode`: Country code
  - `abuseConfidenceScore`: Confidence score (0-100)
  - `totalReports`: Number of reports
  - `lastReportedAt`: Last report timestamp
  - `usageType`: IP usage type
  - `isp`: Internet Service Provider

**Example:**
```python
collector = AbuseIPDBCollector()
blacklist = collector.collect_blacklist(confidence_minimum=75)
critical_ips = blacklist[blacklist['abuseConfidenceScore'] >= 90]
```

##### `check_ip(ip_address: str, max_age_days: int = 90) -> Dict`
Checks details for a specific IP address.

**Parameters:**
- `ip_address` (str): IP address to check
- `max_age_days` (int): Maximum age of reports (default: 90)

**Returns:**
- Dictionary with IP details

**Example:**
```python
collector = AbuseIPDBCollector()
ip_info = collector.check_ip("1.2.3.4")
print(f"Abuse Score: {ip_info['abuseConfidenceScore']}")
```

---

### KaggleCollector

Downloads and processes cyber attack datasets from Kaggle.

#### Initialization
```python
from data_collectors import KaggleCollector

collector = KaggleCollector(username="your_username", key="your_key")
# Or use environment variables
collector = KaggleCollector()  # Reads from KAGGLE_USERNAME, KAGGLE_KEY
```

#### Methods

##### `collect_cyber_attacks_data(datasets: List[str] = None) -> pd.DataFrame`
Collects and combines data from multiple Kaggle datasets.

**Parameters:**
- `datasets` (List[str]): List of dataset identifiers (default: from config)

**Returns:**
- DataFrame with combined attack data:
  - `date`: Attack date
  - `attack_type`: Type of attack
  - `source_country`: Origin country
  - `target_country`: Target country
  - `target_industry`: Targeted industry
  - `severity`: Attack severity
  - Additional dataset-specific columns

**Example:**
```python
collector = KaggleCollector()
attacks = collector.collect_cyber_attacks_data()
phishing = attacks[attacks['attack_type'] == 'Phishing']
```

---

## Data Processing API

### ThreatDataProcessor

Processes and transforms raw threat intelligence data.

#### Initialization
```python
from data_processing import ThreatDataProcessor

processor = ThreatDataProcessor()
```

#### Methods

##### `process_otx_data(otx_df: pd.DataFrame) -> pd.DataFrame`
Processes AlienVault OTX data.

##### `process_abuseipdb_data(abuse_df: pd.DataFrame) -> pd.DataFrame`
Processes AbuseIPDB data.

##### `process_kaggle_data(kaggle_df: pd.DataFrame) -> pd.DataFrame`
Processes Kaggle datasets.

##### `merge_all_sources(otx_df, abuse_df, kaggle_df) -> pd.DataFrame`
Merges data from all sources into unified format.

**Returns:**
- Unified DataFrame with columns:
  - `date`: Event date
  - `source`: Data source
  - `attack_type`: Attack type
  - `country`: Country
  - `industry`: Industry sector
  - `severity`: Threat severity
  - `threat_score`: Numeric threat score

**Example:**
```python
processor = ThreatDataProcessor()
otx_processed = processor.process_otx_data(otx_data)
abuse_processed = processor.process_abuseipdb_data(abuse_data)
kaggle_processed = processor.process_kaggle_data(kaggle_data)

unified = processor.merge_all_sources(
    otx_processed, abuse_processed, kaggle_processed
)
```

---

### ThreatDataAggregator

Aggregates processed threat data for visualization.

#### Initialization
```python
from data_processing import ThreatDataAggregator

aggregator = ThreatDataAggregator()
```

#### Methods

##### `aggregate_by_attack_type(df: pd.DataFrame) -> pd.DataFrame`
Counts attacks by type.

**Returns:**
- DataFrame with `attack_type`, `count`, `percentage`

##### `aggregate_by_country(df: pd.DataFrame) -> pd.DataFrame`
Counts attacks by country.

**Returns:**
- DataFrame with `country`, `count`, `percentage`

##### `aggregate_by_industry(df: pd.DataFrame) -> pd.DataFrame`
Counts attacks by industry sector.

##### `aggregate_by_time_period(df: pd.DataFrame, period: str = 'M') -> pd.DataFrame`
Creates time series aggregation.

**Parameters:**
- `period` (str): 'D' (daily), 'W' (weekly), 'M' (monthly), 'Y' (yearly)

**Returns:**
- DataFrame with `date`, `count`

##### `calculate_statistics(df: pd.DataFrame) -> Dict`
Calculates overall statistics.

**Returns:**
- Dictionary with statistics:
  - `total_attacks`
  - `unique_attack_types`
  - `unique_countries`
  - `avg_daily_attacks`
  - `critical_attacks`
  - `date_range_start`, `date_range_end`

**Example:**
```python
aggregator = ThreatDataAggregator()

# Get statistics
stats = aggregator.calculate_statistics(unified_data)
print(f"Total attacks: {stats['total_attacks']}")

# Get top attack types
attack_types = aggregator.aggregate_by_attack_type(unified_data)
top_5 = attack_types.head(5)

# Get monthly trends
monthly = aggregator.aggregate_by_time_period(unified_data, period='M')
```

---

## Machine Learning API

### ThreatPredictor

Predicts future threat trends using ML models.

#### Initialization
```python
from ml_models import ThreatPredictor

predictor = ThreatPredictor()
```

#### Methods

##### `prepare_time_series_data(df: pd.DataFrame) -> pd.DataFrame`
Prepares time series data with features for ML models.

**Returns:**
- DataFrame with features:
  - `date`, `count`: Basic time series
  - `day_of_week`, `month`, `quarter`: Time features
  - `rolling_mean_7d`, `rolling_mean_30d`: Rolling statistics
  - `lag_1d`, `lag_7d`, `lag_14d`: Lag features

##### `train_regression_model(ts_data: pd.DataFrame, model_type: str = 'random_forest') -> Dict`
Trains regression model for prediction.

**Parameters:**
- `ts_data`: Time series DataFrame
- `model_type`: 'linear' or 'random_forest'

**Returns:**
- Performance metrics dictionary:
  - `rmse`: Root Mean Squared Error
  - `mae`: Mean Absolute Error
  - `r2_score`: R² Score
  - `train_size`, `test_size`

##### `predict_future(ts_data: pd.DataFrame, days: int = 30, model_type: str = 'random_forest') -> pd.DataFrame`
Predicts future attack volumes.

**Parameters:**
- `ts_data`: Historical time series data
- `days`: Number of days to predict
- `model_type`: Model to use

**Returns:**
- DataFrame with predictions:
  - `date`: Future dates
  - `predicted_count`: Predicted attacks
  - `lower_bound`: Lower confidence bound
  - `upper_bound`: Upper confidence bound

##### `detect_anomalies(ts_data: pd.DataFrame, std_threshold: float = 3.0) -> pd.DataFrame`
Detects anomalies in attack patterns.

**Parameters:**
- `ts_data`: Time series data
- `std_threshold`: Standard deviations for anomaly (default: 3.0)

**Returns:**
- DataFrame with anomaly flags

**Example:**
```python
predictor = ThreatPredictor()

# Prepare data
ts_data = predictor.prepare_time_series_data(unified_data)

# Train models
rf_perf = predictor.train_regression_model(ts_data, 'random_forest')
print(f"RMSE: {rf_perf['rmse']:.2f}")

# Make predictions
predictions = predictor.predict_future(ts_data, days=30)
print(f"Average predicted attacks: {predictions['predicted_count'].mean():.1f}")

# Detect anomalies
anomalies_df = predictor.detect_anomalies(ts_data)
anomalies = anomalies_df[anomalies_df['is_anomaly']]
print(f"Found {len(anomalies)} anomalous days")
```

---

## Pipeline API

### ThreatDataPipeline

Automated pipeline for data collection, processing, and model training.

#### Initialization
```python
from data_pipeline import ThreatDataPipeline

pipeline = ThreatDataPipeline()
```

#### Methods

##### `collect_data() -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]`
Collects data from all sources.

**Returns:**
- Tuple of (otx_data, abuse_data, kaggle_data)

##### `process_data(otx_data, abuse_data, kaggle_data) -> pd.DataFrame`
Processes and unifies collected data.

##### `train_models(unified_data: pd.DataFrame)`
Trains ML models on current data.

##### `generate_reports(unified_data: pd.DataFrame)`
Generates summary reports.

##### `run_full_pipeline()`
Executes complete pipeline: collect → process → train → report.

##### `schedule_pipeline(interval_hours: int = 6)`
Schedules periodic pipeline runs.

**Example:**
```python
pipeline = ThreatDataPipeline()

# Run once
pipeline.run_full_pipeline()

# Or schedule periodic runs
pipeline.schedule_pipeline(interval_hours=6)
```

---

## Configuration API

### Environment Variables

Set in `.env` file or system environment:

```bash
# API Keys
OTX_API_KEY=your_key
ABUSEIPDB_API_KEY=your_key
KAGGLE_USERNAME=your_username
KAGGLE_KEY=your_key

# Settings
UPDATE_INTERVAL=6
DATA_DIR=./data
CACHE_DIR=./cache
```

### Configuration Module

```python
from config import (
    OTX_API_KEY,
    ABUSEIPDB_API_KEY,
    DATA_DIR,
    ATTACK_TYPES,
    INDUSTRY_SECTORS
)
```

---

## Error Handling

All collectors include fallback to mock data if APIs are unavailable:

```python
collector = OTXCollector()  # No API key
pulses = collector.collect_pulses()  # Returns mock data
```

### Exception Handling Example

```python
from data_collectors import OTXCollector
import logging

try:
    collector = OTXCollector(api_key="your_key")
    pulses = collector.collect_pulses(days=7)
except Exception as e:
    logging.error(f"Collection failed: {e}")
    # Handle gracefully
```

---

## Data Formats

### Unified Data Schema

```python
{
    'date': datetime,           # Event date
    'source': str,              # 'OTX', 'AbuseIPDB', 'Kaggle'
    'attack_type': str,         # 'Phishing', 'Ransomware', etc.
    'country': str,             # Country name
    'industry': str,            # Industry sector
    'severity': str,            # 'Critical', 'High', 'Medium', 'Low'
    'threat_score': float       # 0-100
}
```

### Example Usage

```python
# Load unified data
unified_data = pd.read_csv('data/unified_data_latest.csv')

# Filter by attack type
phishing = unified_data[unified_data['attack_type'] == 'Phishing']

# Filter by severity
critical = unified_data[unified_data['severity'] == 'Critical']

# Filter by date range
recent = unified_data[unified_data['date'] >= '2024-01-01']
```

---

## Integration Examples

### Complete Workflow

```python
from data_collectors import OTXCollector, AbuseIPDBCollector, KaggleCollector
from data_processing import ThreatDataProcessor, ThreatDataAggregator
from ml_models import ThreatPredictor

# 1. Collect data
otx = OTXCollector().collect_pulses(days=30)
abuse = AbuseIPDBCollector().collect_blacklist()
kaggle = KaggleCollector().collect_cyber_attacks_data()

# 2. Process data
processor = ThreatDataProcessor()
unified = processor.merge_all_sources(
    processor.process_otx_data(otx),
    processor.process_abuseipdb_data(abuse),
    processor.process_kaggle_data(kaggle)
)

# 3. Analyze data
aggregator = ThreatDataAggregator()
stats = aggregator.calculate_statistics(unified)
attack_types = aggregator.aggregate_by_attack_type(unified)

# 4. Predict future
predictor = ThreatPredictor()
ts_data = predictor.prepare_time_series_data(unified)
predictor.train_regression_model(ts_data)
predictions = predictor.predict_future(ts_data, days=30)

# 5. Display results
print(f"Total attacks: {stats['total_attacks']}")
print(f"Top attack: {attack_types.iloc[0]['attack_type']}")
print(f"Avg predicted attacks: {predictions['predicted_count'].mean():.1f}/day")
```

---

## Support

For API questions or issues:
- Check code documentation (docstrings)
- Review example usage above
- See README.md for setup help
- Open GitHub issue for bugs
