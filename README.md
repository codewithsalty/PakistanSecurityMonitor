<p align="center"><a href="https://paksecuritymonitor.streamlit.app"><img src="assets/readme/hero.svg" width="100%" alt="Pakistan Security Monitor: open-source threat intelligence"/></a></p>

<p align="center">
  <a href="https://paksecuritymonitor.streamlit.app"><img src="assets/readme/b-demo.svg" width="23%" alt="Live demo"/></a>
</p>

<p align="center"><a href="https://paksecuritymonitor.streamlit.app"><img src="assets/readme/stats.svg" width="100%" alt="6 data feeds, 6 models, 2 interfaces, Urdu and Roman Urdu"/></a></p>

<br/>

<h3><a href="#readme"><img src="assets/readme/s-overview.svg" width="100%" alt="Overview"/></a></h3>

Pakistan Security Monitor collects public posts and news, scores them for security relevance and shows the result on a dashboard with a map, trends and search. It handles Urdu, Roman Urdu and English.

**Feeds:** Twitter, Telegram, Reddit, Mastodon, Hacker News and GDELT.

<br/>

<h3><a href="#readme"><img src="assets/readme/s-flow.svg" width="100%" alt="How it works"/></a></h3>

<p align="center"><a href="#readme"><img src="assets/readme/flow.svg" width="100%" alt="Connectors to models to fusion to SQLite to dashboard"/></a></p>

<br/>

<h3><a href="#readme"><img src="assets/readme/s-models.svg" width="100%" alt="Models"/></a></h3>

| | Model | Job | Source |
|---|---|---|---|
| **M1** | XLM-RoBERTa | Classify threats in Urdu and Roman Urdu | [`m1_xlmr_classifier.py`](src/models/m1_xlmr_classifier.py) |
| **M2** | Rule engine | Match keywords and patterns | [`m2_rules.py`](src/models/m2_rules.py) |
| **M3** | Sentence embeddings | Group similar reports | [`m3_embeddings.py`](src/models/m3_embeddings.py) |
| **M4** | Sentiment | Read polarity and emotion | [`m4_sentiment.py`](src/models/m4_sentiment.py) |
| **M5** | Entity recognition | Pull out places, people and groups | [`m5_entities.py`](src/models/m5_entities.py) |
| **M6** | Anomaly detection | Flag unusual patterns | [`m6_anomaly.py`](src/models/m6_anomaly.py) |

[`src/fuse/score.py`](src/fuse/score.py) combines them into one score.

<br/>

<h3><a href="#readme"><img src="assets/readme/s-stack.svg" width="100%" alt="Tech stack"/></a></h3>

<p align="center"><a href="#readme"><img src="assets/readme/stack.svg" width="100%" alt="Python, PyTorch, Hugging Face, scikit-learn, Streamlit, FastAPI, Plotly, SQLite"/></a></p>

<br/>

<h3><a href="#readme"><img src="assets/readme/s-start.svg" width="100%" alt="Quick start"/></a></h3>

```bash
git clone https://github.com/codewithsalty/PakistanSecurityMonitor.git
cd PakistanSecurityMonitor
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
streamlit run main.py
```

Open http://localhost:8501. Keys for Twitter, Telegram and Reddit are optional and go in `.streamlit/secrets.toml`.

**REST API.** FastAPI is not in `requirements.txt`, so install it first:

```bash
pip install fastapi "uvicorn[standard]" python-multipart
python run_api.py
```

It listens on port 8003. Interactive docs are at http://localhost:8003/docs.

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/health` | Service status |
| `POST` | `/analyze/single` | Run one text through the pipeline |
| `POST` | `/analyze/batch` | Run many at once |
| `POST` | `/models/m1/predict`, `/m2/predict`, `/m3/predict` | Call M1 to M3 alone |
| `POST` | `/models/m4/analyze`, `/m5/detect`, `/m6/anomaly` | Call M4 to M6 alone |

<br/>

<h3><a href="#readme"><img src="assets/readme/s-docs.svg" width="100%" alt="Docs"/></a></h3>

| | |
|---|---|
| [System overview](docs/SYSTEM_OVERVIEW.md) | [Technical guide](docs/TECHNICAL_GUIDE.md) |
| [User guide](docs/USER_GUIDE.md) | [API reference](docs/API_REFERENCE.md) |
| [API integration](API_INTEGRATION_GUIDE.md) | [Deployment](DEPLOYMENT_GUIDE.md) |

Released under the [MIT license](LICENSE).

<br/>

<p align="center"><a href="https://github.com/codewithsalty"><img src="assets/readme/footer.svg" width="100%" alt="Built by Salman Khan"/></a></p>

<p align="center">
  <a href="https://github.com/codewithsalty">GitHub</a> &nbsp;·&nbsp; <a href="https://www.linkedin.com/in/s4lmankhan">LinkedIn</a> &nbsp;·&nbsp; <a href="https://salman-khan.dev">Portfolio</a> &nbsp;·&nbsp; <a href="mailto:codewithsalty@gmail.com">Email</a>
</p>
