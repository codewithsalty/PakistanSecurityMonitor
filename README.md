<div align="center">
  <img src="https://img.shields.io/badge/Python-3.13-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.13" />
  <img src="https://img.shields.io/badge/Streamlit-1.28-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit" />
  <img src="https://img.shields.io/badge/FastAPI-0.104-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/PyTorch-2.5-EE4C2C?style=for-the-badge&logo=pytorch&logoColor=white" alt="PyTorch" />
  <img src="https://img.shields.io/badge/Transformers-4.30-FFD21E?style=for-the-badge&logo=huggingface&logoColor=black" alt="Transformers" />
  <br/>
  <img src="https://img.shields.io/badge/license-MIT-blue?style=flat-square" alt="License: MIT" />
  <img src="https://img.shields.io/badge/status-active-success?style=flat-square" alt="Status: Active" />
</div>

<br/>

<h1 align="center">Pakistan Security Monitor  </h1>

<p align="center">
  <strong>A comprehensive AI-powered security intelligence platform for tracking, analyzing, and visualizing threats across Pakistan.</strong>
</p>

<p align="center">
  Collects data from <strong>6+ sources</strong> · Processes through <strong>6 ML models</strong> · Delivers <strong>real-time intelligence</strong>
</p>

<br/>

---

##  Overview

Pakistan Security Monitor is an end-to-end threat intelligence platform that aggregates security data from multiple public sources, processes it through a pipeline of NLP models, and presents actionable insights via an interactive dashboard.

| Capability | Detail |
|---|---|
| **Data Sources** | Twitter, Telegram, Reddit, Mastodon, HackerNews, GDELT |
| **ML Pipeline** | XLM-RoBERTa classifier, sentence embeddings, sentiment analysis, NER, anomaly detection |
| **Interface** | Streamlit dashboard + FastAPI REST API |
| **Storage** | SQLite database with baseline comparison |

---

##  Features

- **Real-Time Monitoring** — Continuous tracking of security incidents from 6+ public sources
- **AI-Powered Analysis** — 6-stage ML pipeline for threat classification, sentiment, entities, and anomalies
- **Geospatial Visualization** — Interactive map of incidents and hotspots across Pakistan
- **Temporal Analysis** — Time-series trends and pattern recognition
- **Advanced Search** — Multi-criteria filtering with keyword, date range, source, severity
- **REST API** — FastAPI backend for external integrations and programmatic access
- **Data Export** — Export reports for external analysis

---

##  ML Pipeline

| # | Model | File | Purpose |
|---|---|---|---|
| M1 | XLM-RoBERTa Classifier | `src/models/m1_xlmr_classifier.py` | Urdu/Roman-Urdu threat classification |
| M2 | Rule-Based Engine | `src/models/m2_rules.py` | Keyword and pattern matching |
| M3 | Sentence Embeddings | `src/models/m3_embeddings.py` | Semantic similarity clustering |
| M4 | Sentiment Analysis | `src/models/m4_sentiment.py` | Polarity and emotion detection |
| M5 | Named Entity Recognition | `src/models/m5_entities.py` | Location, person, organization extraction |
| M6 | Anomaly Detection | `src/models/m6_anomaly.py` | Unusual pattern and outlier detection |

---

##  Quick Start

```bash
# Clone
git clone https://github.com/codewithsalty/PakistanSecurityMonitor.git
cd PakistanSecurityMonitor

# Virtual environment
python -m venv venv
venv\Scripts\activate    # Windows
# source venv/bin/activate  # Linux/Mac

# Install
pip install -r requirements.txt

# Run Streamlit app
streamlit run main.py
```

Open **http://localhost:8501**

>  Optional: Set up API keys in `.streamlit/secrets.toml` for Twitter/Telegram/Reddit connectors.

---

##  Project Structure

```
PakistanSecurityMonitor/
├── api/                    # FastAPI REST API server
│   ├── main.py             # API entry point
│   └── schemas.py          # Pydantic models
├── config/                 # Configuration files
│   ├── default.yaml        # Application settings
│   └── threat_patterns.json# Threat classification patterns
├── data/                   # Data storage
│   ├── base/               # Baseline reference data
│   └── new/                # Sample threat data
├── docs/                   # Documentation
│   ├── API_REFERENCE.md
│   ├── SYSTEM_OVERVIEW.md
│   ├── TECHNICAL_GUIDE.md
│   └── USER_GUIDE.md
├── src/                    # Source code
│   ├── connectors/         # 6 data source connectors
│   ├── core/               # Threat detection engine
│   ├── data/               # Database manager & crawler
│   ├── models/             # 6 ML models (M1-M6)
│   ├── ui/                 # Streamlit dashboard
│   └── fuse/               # Score fusion
├── .streamlit/config.toml  # Streamlit server config
├── main.py                 # Streamlit entry point
├── streamlit_app.py        # Streamlit Cloud entry point
├── run_api.py              # API server entry point
└── requirements.txt        # Python dependencies
```

---

##  API Server

Start the REST API:

```bash
python run_api.py
```

The API serves endpoints for threat data querying, search, and export. See [API Reference](docs/API_REFERENCE.md) for full documentation.

---

##  Deployment

| Platform | File | Command |
|---|---|---|
| **Streamlit Cloud** | `streamlit_app.py` | Connect GitHub repo directly |
| **Local Server** | `main.py` | `streamlit run main.py` |
| **API Server** | `run_api.py` | `python run_api.py` |

---

##  Documentation

- [System Overview](docs/SYSTEM_OVERVIEW.md) — Architecture and components
- [Technical Guide](docs/TECHNICAL_GUIDE.md) — Developer documentation
- [User Guide](docs/USER_GUIDE.md) — End-user manual
- [API Reference](docs/API_REFERENCE.md) — REST API documentation
- [API Integration Guide](API_INTEGRATION_GUIDE.md) — External integration
- [Deployment Guide](DEPLOYMENT_GUIDE.md) — Production deployment

---

##  License

MIT — see [LICENSE](LICENSE) for details.

---

<div align="center">
  <sub>Built for Pakistan's security and intelligence community</sub>
</div>
