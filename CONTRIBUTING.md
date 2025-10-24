# Contributing to Cyber Threat Intelligence Dashboard

Thank you for your interest in contributing! This document provides guidelines for contributing to the project.

## Ways to Contribute

### 1. Report Bugs
- Check if the bug has already been reported
- Use the issue tracker to report bugs
- Include detailed information:
  - Python version
  - Operating system
  - Steps to reproduce
  - Expected vs actual behavior
  - Error messages and logs

### 2. Suggest Features
- Open an issue with the "enhancement" label
- Clearly describe the feature and its use case
- Explain why it would be valuable

### 3. Submit Code
- Fork the repository
- Create a feature branch
- Make your changes
- Test thoroughly
- Submit a pull request

## Development Setup

```bash
# Clone your fork
git clone https://github.com/your-username/threat-dashboard.git
cd threat-dashboard

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Install development dependencies
pip install pytest black flake8 mypy
```

## Code Style Guidelines

### Python Style
- Follow PEP 8
- Use meaningful variable names
- Add docstrings to functions and classes
- Keep functions focused and small
- Use type hints where appropriate

### Formatting
```bash
# Format code with Black
black .

# Check with flake8
flake8 .

# Type checking
mypy .
```

### Example Function
```python
def collect_threat_data(source: str, days: int = 7) -> pd.DataFrame:
    """
    Collect threat data from specified source.
    
    Args:
        source: Data source name ('otx', 'abuseipdb', 'kaggle')
        days: Number of days to collect (default: 7)
        
    Returns:
        DataFrame containing threat data
        
    Raises:
        ValueError: If source is not recognized
    """
    # Implementation
    pass
```

## Testing

### Run Tests
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=. --cov-report=html
```

### Writing Tests
```python
import pytest
from data_collectors import OTXCollector

def test_otx_collector_initialization():
    """Test OTX collector initializes correctly"""
    collector = OTXCollector()
    assert collector is not None

def test_otx_collect_pulses():
    """Test pulse collection"""
    collector = OTXCollector()
    pulses = collector.collect_pulses(days=1)
    assert isinstance(pulses, pd.DataFrame)
```

## Commit Message Guidelines

Use clear, descriptive commit messages:

```
feat: Add Prophet forecasting model
fix: Resolve AbuseIPDB API timeout issue
docs: Update installation instructions
refactor: Simplify data processing pipeline
test: Add tests for ML predictor
style: Format code with Black
```

## Pull Request Process

1. **Update Documentation**
   - Update README.md if needed
   - Add/update docstrings
   - Update CHANGELOG.md

2. **Test Your Changes**
   - Run existing tests
   - Add new tests for new features
   - Ensure no breaking changes

3. **Submit PR**
   - Clear title and description
   - Reference related issues
   - List changes made
   - Include screenshots for UI changes

4. **Code Review**
   - Address reviewer feedback
   - Make requested changes
   - Keep discussion professional

## Adding New Data Sources

To add a new threat intelligence source:

1. **Create Collector Module**
   ```python
   # data_collectors/newsource_collector.py
   class NewSourceCollector:
       def __init__(self, api_key: str):
           self.api_key = api_key
       
       def collect_data(self) -> pd.DataFrame:
           # Implementation
           pass
   ```

2. **Add to Pipeline**
   ```python
   # data_pipeline.py
   from data_collectors import NewSourceCollector
   
   def collect_data(self):
       newsource_data = self.newsource_collector.collect_data()
       # Process and integrate
   ```

3. **Update Configuration**
   ```python
   # config.py
   NEWSOURCE_API_KEY = os.getenv('NEWSOURCE_API_KEY', '')
   ```

4. **Add Documentation**
   - Update README.md
   - Add setup instructions
   - Document API requirements

## Adding New Visualizations

1. **Create Visualization Function**
   ```python
   # In app.py
   def display_new_analysis(data):
       st.subheader("New Analysis")
       fig = create_chart(data)
       st.plotly_chart(fig, use_container_width=True)
   ```

2. **Add to Navigation**
   ```python
   page = st.radio(
       "Select View",
       ["Overview", "New Analysis", ...]
   )
   ```

3. **Test Responsiveness**
   - Test on different screen sizes
   - Ensure charts are interactive
   - Verify performance with large datasets

## Documentation

### Docstring Format
```python
def function_name(param1: type1, param2: type2) -> return_type:
    """
    Brief description.
    
    Longer description if needed. Explain the purpose,
    algorithm, or any important details.
    
    Args:
        param1: Description of param1
        param2: Description of param2
        
    Returns:
        Description of return value
        
    Raises:
        ExceptionType: When and why it's raised
        
    Example:
        >>> result = function_name('value1', 'value2')
        >>> print(result)
        Expected output
    """
    pass
```

## Performance Considerations

- Cache expensive operations
- Use generators for large datasets
- Optimize database queries
- Profile code for bottlenecks
- Consider memory usage

## Security Guidelines

- Never commit API keys or secrets
- Validate all user inputs
- Use environment variables for sensitive data
- Follow OWASP security practices
- Report security issues privately

## Questions?

- Open an issue for questions
- Check existing documentation
- Review closed issues and PRs
- Contact maintainers

## Code of Conduct

- Be respectful and inclusive
- Welcome newcomers
- Focus on constructive feedback
- Assume good intentions
- Keep discussions professional

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

**Thank you for contributing to making cybersecurity more accessible! 🛡️**
