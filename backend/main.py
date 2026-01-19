"""
FastAPI Backend - Governance Intelligence API
==============================================
Production-ready REST API for the Pulse of Bharat Dashboard
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional, List
import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
import json
import sys

# Add parent directory to path for csv_utils import
sys.path.insert(0, str(Path(__file__).parent.parent))
from csv_utils import load_chunked_csv

# ============================================================
# APP CONFIGURATION
# ============================================================

app = FastAPI(
    title="Pulse of Bharat - Governance Intelligence API",
    description="""
    National Security & Welfare Dashboard API
    
    Provides real-time governance intelligence metrics across 5 sectors:
    - Education (School Dropout Risk)
    - Civil Supplies (Migrant Hunger Score)  
    - Rural Development (Village Hollow-Out Rate)
    - Election Commission (Electoral Discrepancy Index)
    - Labor & Employment (Skill Gap Migration Flow)
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================
# DATA LOADING
# ============================================================

BASE_DIR = Path(r"c:\Users\aarya\OneDrive\Desktop\coding\uidai_hackathon")

print("Loading governance intelligence data...")

# Main datasets
try:
    governance_master = load_chunked_csv("governance_intelligence_master", low_memory=False)
    governance_master['date'] = pd.to_datetime(governance_master['date'])
    print(f"Loaded governance_master: {len(governance_master):,} records")
except Exception as e:
    print(f"Error loading governance_master: {e}")
    governance_master = pd.DataFrame()

try:
    pincode_summary = pd.read_csv(BASE_DIR / "governance_pincode_summary.csv", low_memory=False)
    print(f"Loaded pincode_summary: {len(pincode_summary):,} records")
except Exception as e:
    print(f"Error loading pincode_summary: {e}")
    pincode_summary = pd.DataFrame()

try:
    alerts_df = pd.read_csv(BASE_DIR / "governance_alerts.csv", low_memory=False)
    alerts_df['date'] = pd.to_datetime(alerts_df['date'])
    print(f"Loaded alerts: {len(alerts_df):,} records")
except Exception as e:
    print(f"Error loading alerts: {e}")
    alerts_df = pd.DataFrame()

try:
    high_risk_df = pd.read_csv(BASE_DIR / "high_risk_pincodes.csv", low_memory=False)
    high_risk_df['date'] = pd.to_datetime(high_risk_df['date'])
    print(f"Loaded high_risk: {len(high_risk_df):,} records")
except Exception as e:
    print(f"Error loading high_risk: {e}")
    high_risk_df = pd.DataFrame()

# ============================================================
# HELPER FUNCTIONS
# ============================================================

def convert_to_json_serializable(df):
    """Convert DataFrame to JSON-serializable format."""
    df = df.copy()
    for col in df.columns:
        if df[col].dtype == 'datetime64[ns]':
            df[col] = df[col].dt.strftime('%Y-%m-%d')
        elif df[col].dtype == 'float64':
            df[col] = df[col].replace([np.inf, -np.inf], 0).fillna(0).round(2)
    return df.to_dict(orient='records')

def get_anomaly_type(row):
    """Determine the primary anomaly type for a record."""
    if row.get('Risk_Ghost_Population', 0) == 1:
        return "Ghost Population"
    elif row.get('Risk_Influx', 0) == 1:
        return "Illegal Influx"
    elif row.get('Mass_Migration_Alert', 0) == 1:
        return "Mass Migration"
    elif row.get('Sudden_Spike_Anomaly', 0) == 1:
        return "Sudden Spike"
    else:
        return "General Risk"

# ============================================================
# API ENDPOINTS
# ============================================================

@app.get("/")
async def root():
    """API Health Check"""
    return {
        "status": "operational",
        "service": "Pulse of Bharat - Governance Intelligence API",
        "version": "1.0.0",
        "data_loaded": {
            "governance_records": len(governance_master),
            "pincodes": len(pincode_summary),
            "alerts": len(alerts_df)
        }
    }

@app.get("/api/metrics/all")
async def get_all_metrics(
    limit: Optional[int] = Query(None, description="Limit number of results")
):
    """Get all pincode metrics for map visualization."""
    if pincode_summary.empty:
        return JSONResponse(content={"total_records": 0, "data": []})
    
    df = pincode_summary.copy()
    if limit:
        df = df.head(limit)
    
    return JSONResponse(content={
        "total_records": len(df),
        "data": convert_to_json_serializable(df)
    })

@app.get("/api/metrics/sector/{sector_name}")
async def get_sector_metrics(
    sector_name: str,
    min_risk: Optional[float] = Query(0, description="Minimum risk score filter"),
    limit: Optional[int] = Query(100, description="Limit results")
):
    """Get filtered metrics for a specific sector."""
    sector_mapping = {
        "education": "School_Dropout_Risk_Index",
        "ration": "Migrant_Hunger_Score",
        "hunger": "Migrant_Hunger_Score",
        "rural": "Village_Hollow_Out_Rate",
        "electoral": "Electoral_Discrepancy_Index",
        "voting": "Electoral_Discrepancy_Index",
        "labor": "Skill_Gap_Migration_Flow",
        "employment": "Skill_Gap_Migration_Flow"
    }
    
    sector_key = sector_name.lower()
    if sector_key not in sector_mapping:
        raise HTTPException(
            status_code=400, 
            detail=f"Unknown sector. Available: {list(sector_mapping.keys())}"
        )
    
    if pincode_summary.empty:
        return JSONResponse(content={"sector": sector_name, "total_records": 0, "data": []})
    
    metric_col = sector_mapping[sector_key]
    df = pincode_summary[pincode_summary[metric_col] >= min_risk].copy()
    df = df.nlargest(limit, metric_col)
    
    return JSONResponse(content={
        "sector": sector_name,
        "metric_column": metric_col,
        "total_records": len(df),
        "data": convert_to_json_serializable(df)
    })

@app.get("/api/metrics/pincode/{pincode}")
async def get_pincode_details(pincode: int):
    """Get detailed metrics for a specific pincode."""
    if pincode_summary.empty:
        raise HTTPException(status_code=404, detail=f"No data available")
    
    df = pincode_summary[pincode_summary['pincode'] == pincode]
    
    if df.empty:
        raise HTTPException(status_code=404, detail=f"Pincode {pincode} not found")
    
    record = df.iloc[0].to_dict()
    
    # Get time-series data for this pincode
    if not governance_master.empty:
        timeseries = governance_master[governance_master['pincode'] == pincode].copy()
        timeseries = timeseries.sort_values('date')
        ts_data = convert_to_json_serializable(timeseries.tail(30))
    else:
        ts_data = []
    
    return JSONResponse(content={
        "summary": {k: (v if not pd.isna(v) else 0) for k, v in record.items()},
        "timeseries": ts_data
    })

@app.get("/api/anomalies/top-rank")
async def get_top_anomalies(
    limit: Optional[int] = Query(20, description="Number of results"),
    anomaly_type: Optional[str] = Query(None, description="Filter by anomaly type")
):
    """Get top ranked anomalous pincodes for the Red Flag table."""
    if high_risk_df.empty:
        return JSONResponse(content={"total_alerts": 0, "data": []})
    
    df = high_risk_df.copy()
    df['anomaly_type'] = df.apply(get_anomaly_type, axis=1)
    
    if anomaly_type:
        df = df[df['anomaly_type'].str.lower().str.contains(anomaly_type.lower())]
    
    df = df.nlargest(limit, 'Risk_Score')
    
    output_cols = ['date', 'pincode', 'state', 'district', 'anomaly_type', 'Risk_Score',
                   'total_demographic', 'total_enrolment', 'Risk_Category']
    available_cols = [c for c in output_cols if c in df.columns]
    df = df[available_cols].copy()
    
    return JSONResponse(content={
        "total_alerts": len(df),
        "data": convert_to_json_serializable(df)
    })

@app.get("/api/report/{pincode}")
async def generate_report(pincode: int):
    """Generate an official text report for a specific pincode."""
    if pincode_summary.empty:
        raise HTTPException(status_code=404, detail="No data available")
    
    summary = pincode_summary[pincode_summary['pincode'] == pincode]
    
    if summary.empty:
        raise HTTPException(status_code=404, detail=f"Pincode {pincode} not found")
    
    record = summary.iloc[0]
    
    gov_score = record.get('Governance_Risk_Score', 0)
    if gov_score >= 70:
        risk_level = "CRITICAL"
    elif gov_score >= 50:
        risk_level = "HIGH"
    elif gov_score >= 30:
        risk_level = "MEDIUM"
    else:
        risk_level = "LOW"
    
    primary_concern = record.get('Primary_Sector_Concern', 'General')
    
    action_mapping = {
        'Education': [
            "Deploy Anganwadi inspection team",
            "Cross-verify school enrollment records",
            "Initiate door-to-door child survey"
        ],
        'Rural_Hollowing': [
            "Review MGNREGA fund allocation",
            "Assess elderly care infrastructure",
            "Evaluate local employment opportunities"
        ],
        'Labor': [
            "Coordinate with e-Shram registration centers",
            "Deploy mobile labor registration units",
            "Initiate skill development programs"
        ],
        'Electoral': [
            "Alert Electoral Registration Officer (ERO)",
            "Cross-verify with Voter ID database",
            "Initiate address verification drive"
        ],
        'Ration/Hunger': [
            "Increase PDS shop grain allocation",
            "Deploy mobile ration units",
            "Activate emergency food distribution"
        ]
    }
    
    actions = action_mapping.get(primary_concern, [
        "Deploy field verification team",
        "Cross-verify with multiple databases",
        "Initiate detailed audit"
    ])
    
    summary_text = f"""
OFFICIAL GOVERNANCE ALERT REPORT
================================
Report ID: GOV-{pincode}-{datetime.now().strftime('%Y%m%d%H%M')}
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

LOCATION DETAILS:
- Pincode: {pincode}
- District: {record.get('district', 'N/A')}
- State: {record.get('state', 'N/A')}

RISK ASSESSMENT: {risk_level}
- Governance Risk Score: {gov_score:.1f}/100
- Primary Concern: {primary_concern}

RECOMMENDED ACTIONS:
{chr(10).join(f'  {i+1}. {action}' for i, action in enumerate(actions))}

---
Auto-generated by Pulse of Bharat Governance Intelligence System
"""
    
    return JSONResponse(content={
        "pincode": pincode,
        "district": record.get('district', 'N/A'),
        "state": record.get('state', 'N/A'),
        "report_date": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        "summary": summary_text,
        "risk_level": risk_level,
        "recommended_actions": actions,
        "sector_breakdown": {
            "education": round(record.get('School_Dropout_Risk_Index', 0), 2),
            "hunger": round(record.get('Migrant_Hunger_Score', 0), 2),
            "rural": round(record.get('Village_Hollow_Out_Rate', 0), 2),
            "electoral": round(record.get('Electoral_Discrepancy_Index', 0), 2),
            "labor": round(record.get('Skill_Gap_Migration_Flow', 0), 2)
        }
    })

@app.get("/api/stats/overview")
async def get_overview_stats():
    """Get overall dashboard statistics."""
    if pincode_summary.empty:
        return JSONResponse(content={"total_pincodes": 0, "error": "No data loaded"})
    
    return JSONResponse(content={
        "total_pincodes": len(pincode_summary),
        "total_records": len(governance_master) if not governance_master.empty else 0,
        "risk_distribution": {
            "critical": int((pincode_summary['Governance_Risk_Score'] >= 70).sum()),
            "high": int(((pincode_summary['Governance_Risk_Score'] >= 50) & 
                        (pincode_summary['Governance_Risk_Score'] < 70)).sum()),
            "medium": int(((pincode_summary['Governance_Risk_Score'] >= 30) & 
                          (pincode_summary['Governance_Risk_Score'] < 50)).sum()),
            "low": int((pincode_summary['Governance_Risk_Score'] < 30).sum())
        },
        "sector_summary": {
            "education_alerts": int((pincode_summary['School_Dropout_Risk_Index'] > 70).sum()),
            "hunger_alerts": int((pincode_summary['Migrant_Hunger_Score'] > 70).sum()),
            "rural_alerts": int((pincode_summary['Village_Hollow_Out_Rate'] > 70).sum()),
            "electoral_alerts": int((pincode_summary['Electoral_Discrepancy_Index'] > 70).sum()),
            "labor_alerts": int((pincode_summary['Skill_Gap_Migration_Flow'] > 70).sum())
        }
    })

@app.get("/api/stats/by-state")
async def get_state_stats():
    """Get risk statistics aggregated by state."""
    if pincode_summary.empty:
        return JSONResponse(content={"total_states": 0, "data": []})
    
    state_stats = pincode_summary.groupby('state').agg({
        'pincode': 'count',
        'Governance_Risk_Score': 'mean',
        'School_Dropout_Risk_Index': 'mean',
        'Migrant_Hunger_Score': 'mean'
    }).reset_index()
    
    state_stats.columns = ['state', 'pincode_count', 'avg_risk', 'education', 'hunger']
    state_stats = state_stats.sort_values('avg_risk', ascending=False)
    
    return JSONResponse(content={
        "total_states": len(state_stats),
        "data": convert_to_json_serializable(state_stats)
    })

@app.get("/api/map/geojson")
async def get_map_geojson(
    sector: Optional[str] = Query("all", description="Sector to color by")
):
    """Get GeoJSON formatted data for map visualization."""
    if pincode_summary.empty:
        return JSONResponse(content={"type": "FeatureCollection", "features": []})
    
    df = pincode_summary.copy()
    
    sector_mapping = {
        "education": "School_Dropout_Risk_Index",
        "hunger": "Migrant_Hunger_Score",
        "rural": "Village_Hollow_Out_Rate",
        "electoral": "Electoral_Discrepancy_Index",
        "labor": "Skill_Gap_Migration_Flow",
        "all": "Governance_Risk_Score"
    }
    
    color_metric = sector_mapping.get(sector.lower(), "Governance_Risk_Score")
    
    features = []
    for _, row in df.iterrows():
        feature = {
            "type": "Feature",
            "geometry": {
                "type": "Point",
                "coordinates": [float(row['longitude']), float(row['latitude'])]
            },
            "properties": {
                "pincode": int(row['pincode']),
                "state": str(row['state']),
                "district": str(row['district']),
                "risk_score": round(float(row[color_metric]), 2),
                "governance_score": round(float(row['Governance_Risk_Score']), 2)
            }
        }
        features.append(feature)
    
    return JSONResponse(content={
        "type": "FeatureCollection",
        "features": features,
        "metadata": {
            "color_metric": color_metric,
            "total_features": len(features)
        }
    })

# ============================================================
# RUN SERVER
# ============================================================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
