# Pakistan Security Monitor - Technical Guide

## Project Structure

```
pakistan_security_monitor/
├── config/                 # Configuration files
│   ├── default.yaml        # Default application settings
│   └── threat_patterns.json # Threat classification patterns
├── data/                   # Data storage
│   ├── base/               # Baseline reference data
│   ├── processed/          # Processed data files
│   ├── raw/                # Raw data inputs
│   └── pakistan_security.db # Main SQLite database
├── docs/                   # Documentation
├── src/                    # Source code
│   ├── connectors/         # Data source connectors
│   ├── core/               # Core application logic
│   ├── data/               # Data processing modules
│   ├── models/             # Analysis models
│   └── ui/                 # User interface components
├── main.py                 # Application entry point
└── requirements.txt        # Project dependencies
```

## Core Components

### 1. Data Collection (`src/connectors/`)

The connectors module handles data acquisition from various sources:

- `news_connector.py`: Scrapes news websites for security-related articles
- `social_connector.py`: Collects relevant social media posts
- `api_connector.py`: Interfaces with external APIs for data feeds

Each connector implements a standard interface with methods for:
- Authentication
- Data fetching
- Rate limiting
- Error handling

### 2. Data Processing (`src/data/`)

The data processing pipeline transforms raw data into structured formats:

- `cleaner.py`: Handles data cleaning and normalization
- `parser.py`: Extracts structured information from unstructured text
- `geo_tagger.py`: Associates incidents with geographic coordinates
- `entity_extractor.py`: Identifies entities (people, organizations, locations)

### 3. Analysis Models (`src/models/`)

The analysis modules provide insights from processed data:

- `trend_analyzer.py`: Identifies temporal patterns
- `hotspot_detector.py`: Locates geographic concentrations of incidents
- `network_analyzer.py`: Maps relationships between entities
- `threat_classifier.py`: Categorizes incidents by type and severity

### 4. User Interface (`src/ui/`)

The Streamlit-based UI components:

- `dashboard.py`: Main dashboard layout
- `map_view.py`: Interactive map visualizations
- `charts.py`: Statistical charts and graphs
- `filters.py`: Search and filtering components

## Database Schema

The SQLite database (`pakistan_security.db`) contains the following key tables:

1. `incidents`: Records of security incidents
   - `id`: Unique identifier
   - `title`: Short description
   - `description`: Detailed account
   - `incident_date`: When the incident occurred
   - `report_date`: When the incident was reported
   - `location_id`: Reference to locations table
   - `type_id`: Reference to incident types
   - `severity`: Numerical severity rating

2. `locations`: Geographic information
   - `id`: Unique identifier
   - `name`: Location name
   - `region`: Administrative region
   - `latitude`: Geographic coordinate
   - `longitude`: Geographic coordinate

3. `entities`: People and organizations
   - `id`: Unique identifier
   - `name`: Entity name
   - `type`: Person/Organization/Group
   - `description`: Additional information

4. `incident_entities`: Many-to-many relationship between incidents and entities

## Configuration

The application uses YAML-based configuration:

- `default.yaml`: Contains default settings for:
  - Database connection
  - API credentials
  - Logging settings
  - UI customization
  - Data refresh intervals

## Development Workflow

1. **Setup Development Environment**:
   ```bash
   # Clone the repository
   git clone <repository-url>
   cd pakistan_security_monitor
   
   # Create virtual environment
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   
   # Install dependencies
   pip install -r requirements.txt
   ```

2. **Run the Application**:
   ```bash
   streamlit run main.py
   ```

3. **Adding New Data Sources**:
   - Create a new connector in `src/connectors/`
   - Implement the standard connector interface
   - Register the connector in `src/connectors/__init__.py`

4. **Adding New Analysis Models**:
   - Create a new model in `src/models/`
   - Implement the standard model interface
   - Register the model in `src/models/__init__.py`

## Testing

The project uses pytest for testing:

```bash
# Run all tests
pytest

# Run specific test module
pytest tests/test_connectors.py
```

## Deployment

The application can be deployed using:

1. **Docker**:
   ```bash
   docker build -t pakistan-security-monitor .
   docker run -p 8501:8501 pakistan-security-monitor
   ```

2. **Streamlit Cloud**:
   - Push to GitHub repository
   - Connect repository to Streamlit Cloud
   - Configure deployment settings

3. **Manual Server Deployment**:
   - Set up a Python environment
   - Install dependencies
   - Use a process manager (e.g., Supervisor) to run the application
   - Configure a reverse proxy (e.g., Nginx) for web access