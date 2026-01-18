# DeliverySetu – Geo-Risk Intelligence System for E-commerce using Aadhaar Trends
[![Vercel Deploy](https://therealsujitk-vercel-badge.vercel.app/?app=delivery-setu)](https://delivery-setu.vercel.app)

**👉 Live Demo:** [https://delivery-setu.vercel.app](https://delivery-setu.vercel.app)

## 1. Project Overview
**DeliverySetu** ("Bridge for Delivery") is an advanced data intelligence platform designed to maximize e-commerce delivery success rates 
and minimize RTO (Return to Origin) losses. By analyzing aggregated **Aadhaar Enrolment and Update trends**, the system predicts the 
**Delivery Risk Profile** of a geographical zone (District/State).

The system uses a **Client-Server Architecture** with a high-performance **FastAPI Backend** and an **Aesthetic, Glassmorphism-styled Frontend**.

---

## 2. Problem Statement
E-commerce logistics face high operational costs due to:
- **RTO (Return to Origin)**: Customers rejecting orders or not being found.
- **Address Volatility**: Frequent address changes in specific zones indicating migrant/unstable populations.
- **Fraud Risk**: High-risk zones prone to order abuse.

**DeliverySetu** solves this by using **Demographic Stability** as a proxy for delivery reliability:
- 📉 **High Address/Mobile Updates** → Instability → **Medium/High Risk**
- 📈 **High Biometric Updates** → Mature/Stable Users → **Low Risk**
- 🚀 **High Enrolment Growth** → Emerging Market Opportunity

---

## 3. Solution Architecture
We maintain a separation of concerns using a modern stack:

```mermaid
graph LR
    A[Raw CSV Data] -->|ETL Pipeline| B(Data Cleaner & Engineer)
    B -->|Cleaned Data| C(Risk Model Engine)
    C -->|Risk Scores| D[Output CSV]
    D -->|JSON API| E[FastAPI Backend]
    E -->|REST Endpoints| F[Frontend Dashboard]
    F -->|Visuals| G[User]
```

### A. Backend (Python/FastAPI)
- **ETL Pipeline**: `Loader`, `Cleaner` (Merge/Clean), `Feature Engineer` (Rate calculation).
- **Modeling**: 
  - **Rule-Based**: Weighted risk formula.
  - **K-Means Clustering**: Unsupervised ML for risk segmentation.
- **API**: Serves processed data via REST endpoints (`/api/risk`, `/api/top-risky`).

### B. Frontend (HTML5/CSS3/JS)
- **Design**: "Cyberpunk Glassmorphism" aesthetic (Dark mode, Neon accents, Blur effects).
- **Tech**: Vanilla JS + Chart.js (No heavy frameworks).
- **Features**: Real-time filtering, Dynamic Gauge Charts, Interactive Metrics.

---

## 4. Key Risk Indicators (Feature Engineering)
We derive the following signals from aggregated UIDAI data:

| Feature | Logic | Risk Implication |
| :--- | :--- | :--- |
| **Address Update Rate** | `(Total Demo Updates * 0.4) / Enrolments` | High = **Unstable** (High Risk) |
| **Mobile Update Rate** | `(Total Demo Updates * 0.6) / Enrolments` | High = **Churn** (Medium Risk) |
| **Biometric Update Rate** | `Total Bio Updates / Enrolments` | High = **Stable** (Low Risk - Mature User) |
| **Volatility Index** | `Std Dev of Weekly Activity` | High = **Unpredictable Demand** |
| **Growth Rate** | `New Enrolments Trend` | High = **New Market** |

> *Note: Address/Mobile split is a heuristic derived from total demographic updates.*

---

## 5. Risk Scoring Model
We calculate a composite **Risk Score (0-1)**:

```python
Risk Score = (0.4 * Address_Rate) + (0.2 * Mobile_Rate) + (0.2 * Bio_Rate) + (0.2 * Volatility)
```

**Classification Logic:**
- 🟢 **Low Risk (< 0.33)**: Safe for COD (Cash on Delivery).
- 🟡 **Medium Risk (0.33 - 0.66)**: OTP Verification Recommended.
- 🔴 **High Risk (> 0.66)**: Prepaid Only / Strict Verification Required.

---

## 6. Project Structure
```
DeliverySetu/
├── backend/
│   └── api.py              # FastAPI Server
├── frontend/
│   ├── index.html          # Dashboard UI
│   ├── style.css           # Glassmorphism Styles
│   └── script.js           # Frontend Logic & Charts
├── data_loader/            # Data Ingestion
├── processing/             # Cleaning (Duplicate State Fixes) & Merging
├── feature_engineering/    # Rate Calculations
├── models/                 # Risk Engine & Clustering
├── output/                 # Generated Data (zone_risk_output.csv)
├── main_pipeline.py        # Core ETL Script
└── requirements.txt        # Python Dependencies
```

---

## 7. How to Run

### Step 1: Install Dependencies
```powershell
pip install -r requirements.txt
```

### Step 2: Run the Data Pipeline (ETL)
Generates the risk scores from raw CSVs.
```powershell
python main_pipeline.py
```
*(Check `output/zone_risk_output.csv` after running)*

### Step 3: Launch Servers
You need two terminals.

**Terminal 1: Backend API**
```powershell
cd backend
python -m uvicorn api:app --reload --port 8000
```
*API will run at: http://localhost:8000*

**Terminal 2: Frontend Server**
```powershell
cd frontend
python -m http.server 3000
```
*App will run at: http://localhost:3000*

---

## 8. Dashboard Usage
1. Open **[http://localhost:3000](http://localhost:3000)**.
2. Select **State** from the dropdown (Duplicates like "West Bangal" are auto-fixed).
3. Select **District**.
4. View **Risk Gauge**, **Recommendations**, and **Market Stats**.

---

## 9. Data Handling & Ethics
- **Privacy First**: We utilize **ONLY aggregated zonal counts**. No individual PII or Aadhaar numbers are accessed.
- **Normalization**: State names are standardized (e.g., `Orissa` -> `Odisha`, `Chattisgarh` -> `Chhattisgarh`) to ensure data integrity.
