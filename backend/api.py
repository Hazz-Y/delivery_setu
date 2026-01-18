from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import os

# Trigger Reload V3
app = FastAPI(title="DeliverySetu API")

# Allow CORS for local frontend development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Robust data path resolution
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "..", "output", "zone_risk_output.csv")

# Global dataframe
df = pd.DataFrame()

@app.on_event("startup")
def load_data():
    global df
    if os.path.exists(DATA_PATH):
        df = pd.read_csv(DATA_PATH)
        # Normalize for easier querying
        df['state'] = df['state'].astype(str)
        df['district'] = df['district'].astype(str)
        print(f"Loaded data with {len(df)} records.")
    else:
        print("WARNING: Data file not found!")

@app.get("/")
def read_root():
    return {"status": "DeliverySetu API is running"}

@app.get("/api/states")
def get_states():
    if df.empty:
        return []
    return sorted(df['state'].unique().tolist())

@app.get("/api/districts/{state}")
def get_districts(state: str):
    if df.empty:
        return []
    subset = df[df['state'] == state]
    return sorted(subset['district'].unique().tolist())

@app.get("/api/risk")
def get_risk(state: str, district: str):
    if df.empty:
        raise HTTPException(status_code=500, detail="Data not available")
    
    subset = df[(df['state'] == state) & (df['district'] == district)]
    if subset.empty:
        raise HTTPException(status_code=404, detail="Zone not found")
        
    record = subset.iloc[0].to_dict()
    return record

@app.get("/api/top-risky")
def get_top_risky(limit: int = 10):
    if df.empty:
        return []
    subset = df.sort_values(by=['risk_score', 'enrolment_growth_rate'], ascending=[False, False]).head(limit)
    return subset.to_dict(orient='records')

@app.get("/api/stats")
def get_stats():
    if df.empty:
        return {}
    return {
        "total_zones": len(df),
        "high_risk_count": len(df[df['risk_level'] == 'High']),
        "avg_risk_score": df['risk_score'].mean()
    }

@app.get("/api/risk-distribution")
def get_risk_distribution():
    if df.empty:
        return {}
    distribution = df['risk_level'].value_counts().to_dict()
    return {
        "Low": distribution.get('Low', 0),
        "Medium": distribution.get('Medium', 0),
        "High": distribution.get('High', 0)
    }

@app.get("/api/cluster-stats")
def get_cluster_stats():
    if df.empty:
        return []
    cluster_stats = df.groupby('cluster_id').agg({
        'risk_score': 'mean',
        'district': 'count'
    }).reset_index()
    cluster_stats.columns = ['cluster_id', 'avg_risk_score', 'zone_count']
    return cluster_stats.to_dict(orient='records')
