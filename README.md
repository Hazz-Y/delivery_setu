<div align="center">

# DeliverySetu — Geo-Risk Intelligence for E-Commerce Logistics

**Data-driven delivery risk profiling using Aadhaar enrolment trends, K-Means clustering, and real-time district-level risk scoring — reducing RTO losses for e-commerce fulfillment**

![Python](https://img.shields.io/badge/Python-3.9+-4F46E5?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-3B82F6?style=flat-square&logo=fastapi&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-K--Means-7C3AED?style=flat-square&logo=scikitlearn&logoColor=white)
![Chart.js](https://img.shields.io/badge/Chart.js-Viz-F59E0B?style=flat-square&logo=chart.js&logoColor=white)
![Vanilla JS](https://img.shields.io/badge/Vanilla_JS-Frontend-10B981?style=flat-square&logo=javascript&logoColor=white)
![Vercel](https://img.shields.io/badge/Deployed-Vercel-000000?style=flat-square&logo=vercel&logoColor=white)

<br/>

**[→ Live Demo](https://delivery-setu.vercel.app)**

</div>

---

## The Problem

E-commerce logistics in India face high operational costs from three compounding issues:

1. **RTO (Return to Origin)** — customers rejecting orders or not being found at delivery, costing ₹100–300 per failed attempt
2. **Address volatility** — frequent address changes in specific zones indicating migrant or transient populations, leading to failed deliveries
3. **Fraud risk** — geographic clusters with disproportionately high order abuse rates

Traditional risk assessment relies on historical order data — which is only available *after* losses have been incurred. DeliverySetu takes a fundamentally different approach: it uses **demographic stability signals** from aggregated UIDAI (Aadhaar) enrolment and update data as a *leading indicator* of delivery reliability, before a single order is placed.

---

## What This Does

A data intelligence platform that profiles delivery risk at the district and state level by analyzing demographic stability patterns derived from public Aadhaar enrolment data.

- **Demographic-to-risk mapping** — high address/mobile update rates → transient population → elevated delivery risk
- **K-Means unsupervised clustering** — automated risk segmentation without labeled training data
- **Rule-based weighted scoring** — configurable feature weights for domain-specific risk calibration
- **District-level granularity** — risk profiles for every Indian district with state-level aggregation
- **Real-time dashboard** — dynamic gauge charts, filterable risk tables, and comparative visualizations
- **REST API** — programmatic access to risk scores for integration into logistics routing engines

---

## System Architecture

```mermaid
graph LR
    subgraph Ingestion["Data Ingestion"]
        CSV["Raw UIDAI CSV Data<br/>Aadhaar enrolment stats<br/>by district"]
    end

    subgraph ETL["ETL Pipeline"]
        LOAD["Data Loader<br/>CSV parsing"]
        CLEAN["Data Cleaner<br/>merge · deduplicate<br/>handle missing values"]
        FE["Feature Engineer<br/>rate calculations<br/>derived indicators"]
    end

    subgraph Model["Risk Modeling"]
        RULE["Rule-Based Scorer<br/>weighted risk formula"]
        KMEANS["K-Means Clustering<br/>unsupervised segmentation<br/>3-tier risk grouping"]
        SCORE["Risk Score Output<br/>per district · per state"]
    end

    subgraph API["FastAPI Backend"]
        RISK_EP["/api/risk<br/>district-level profiles"]
        TOP_EP["/api/top-risky<br/>highest-risk zones"]
        STATE_EP["/api/state-summary<br/>aggregated view"]
    end

    subgraph Dashboard["Frontend Dashboard"]
        GAUGE["Dynamic Gauge Charts<br/>risk severity meters"]
        TABLE["Filterable Risk Table<br/>district-level drill-down"]
        COMPARE["Comparative View<br/>state vs. national baseline"]
        FILTER["Real-time Filters<br/>state · risk tier · metric"]
    end

    CSV --> LOAD
    LOAD --> CLEAN
    CLEAN --> FE
    FE --> RULE
    FE --> KMEANS
    RULE --> SCORE
    KMEANS --> SCORE
    SCORE --> RISK_EP
    SCORE --> TOP_EP
    SCORE --> STATE_EP
    RISK_EP --> TABLE
    TOP_EP --> GAUGE
    STATE_EP --> COMPARE
    TABLE --> FILTER

    style Ingestion fill:#1e1b4b,stroke:#F59E0B,color:#e0e7ff
    style ETL fill:#1e1b4b,stroke:#4F46E5,color:#e0e7ff
    style Model fill:#1e1b4b,stroke:#7C3AED,color:#e0e7ff
    style API fill:#1e1b4b,stroke:#3B82F6,color:#e0e7ff
    style Dashboard fill:#1e1b4b,stroke:#10B981,color:#e0e7ff
```

---

## Tech Stack

| Layer | Technology | Role |
|:---|:---|:---|
| **Backend** | FastAPI (Python 3.9+) | REST API serving risk scores and aggregations |
| **ETL** | pandas, NumPy | Data cleaning, feature engineering, rate calculations |
| **ML** | scikit-learn (KMeans) | Unsupervised risk segmentation |
| **Scoring** | Custom weighted model | Rule-based risk formula with configurable weights |
| **Frontend** | Vanilla HTML5/CSS3/JS | Lightweight, zero-dependency dashboard |
| **Charts** | Chart.js | Gauge meters, bar charts, comparative visualizations |
| **Design** | Cyberpunk Glassmorphism | Dark mode, neon accents, frosted blur effects |
| **Deployment** | Vercel | Frontend edge deployment |

---

## Key Risk Indicators

The platform derives these signals from aggregated UIDAI data:

| Feature | Calculation | Risk Interpretation |
|:---|:---|:---|
| **Address Update Rate** | address_updates / total_population | High → frequent relocations → delivery failure risk |
| **Mobile Update Rate** | mobile_updates / total_population | High → number churn → contact verification risk |
| **Biometric Update Rate** | biometric_updates / total_population | High → mature Aadhaar users → stable residents → low risk |
| **Enrolment Growth Rate** | new_enrolments / existing_base | High → emerging market, new addresses → opportunity signal |
| **Update-to-Enrolment Ratio** | total_updates / total_enrolments | High → post-enrolment volatility → medium risk |
| **Demographic Stability Index** | composite weighted score | Aggregate district-level risk classification |

---

## Risk Tier Logic

| Tier | Color | Criteria |
|:---|:---|:---|
| 🟢 **Low Risk** | Green | High biometric updates, low address churn, stable enrolment |
| 🟡 **Medium Risk** | Amber | Moderate address/mobile changes, mixed stability signals |
| 🔴 **High Risk** | Red | High address + mobile update rates, low biometric maturity |

K-Means clustering independently validates the rule-based tiers by finding natural cluster boundaries in the feature space.

---

## Getting Started

### Prerequisites
- Python 3.9+
- Node.js (for frontend dev server, optional)

### Installation

```bash
# Clone the repository
git clone https://github.com/Hazz-Y/DeliverySetu-GeoRisk-Intelligence.git
cd DeliverySetu-GeoRisk-Intelligence

# Install Python dependencies
pip install -r requirements.txt

# Run the ETL pipeline + risk model
python pipeline/run_pipeline.py
# → Outputs: processed CSV with risk scores

# Start the API server
uvicorn api.main:app --reload --port 8000
# → http://localhost:8000/docs (Swagger)

# Open the frontend dashboard
# Simply open frontend/index.html in a browser
# Or serve with: python -m http.server 3000 --directory frontend
```

### API Endpoints

| Endpoint | Method | Description |
|:---|:---|:---|
| `/api/risk` | GET | All district-level risk profiles |
| `/api/risk/{district}` | GET | Single district risk profile |
| `/api/top-risky` | GET | Top N highest-risk districts |
| `/api/state-summary` | GET | State-level aggregated risk |
| `/api/health` | GET | API health check |

---

## Project Structure

```
DeliverySetu-GeoRisk-Intelligence/
├── pipeline/
│   ├── loader.py                # CSV data loader
│   ├── cleaner.py               # Data cleaning + merge logic
│   ├── feature_engineer.py      # Rate calculations + derived features
│   ├── risk_model.py            # Rule-based scorer + K-Means clustering
│   └── run_pipeline.py          # End-to-end ETL orchestrator
├── api/
│   ├── main.py                  # FastAPI application
│   ├── routes/                  # Risk, state, top-risky endpoints
│   └── schemas/                 # Pydantic response models
├── frontend/
│   ├── index.html               # Dashboard entry point
│   ├── styles.css               # Cyberpunk glassmorphism design
│   └── app.js                   # Chart.js + API integration
├── data/
│   ├── raw/                     # Original UIDAI CSV files
│   └── processed/               # Pipeline output with risk scores
├── requirements.txt
└── README.md
```

---

## Design

The dashboard uses a **Cyberpunk Glassmorphism** aesthetic — dark backgrounds with neon accent borders, frosted-glass card surfaces, and dynamic gauge meters that visually encode risk severity. Built with zero framework dependencies (Vanilla JS + Chart.js) for instant load times.

---

## License

MIT — see [LICENSE](LICENSE) for details.
