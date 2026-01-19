# Pulse of Bharat - Governance Intelligence System

## National Security & Welfare Dashboard

A comprehensive multi-sector governance intelligence platform leveraging Aadhaar data patterns for real-time anomaly detection across Education, Civil Supplies, Rural Development, Electoral, and Labor sectors.

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        PULSE OF BHARAT                                  │
│                   Governance Intelligence Platform                       │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐              │
│  │  DATA LAYER  │───▶│  API LAYER   │───▶│  UI LAYER    │              │
│  │  (Python)    │    │  (FastAPI)   │    │  (React)     │              │
│  └──────────────┘    └──────────────┘    └──────────────┘              │
│         │                    │                    │                     │
│         ▼                    ▼                    ▼                     │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐              │
│  │ • Merging    │    │ • REST APIs  │    │ • Leaflet Map│              │
│  │ • KNN Spatial│    │ • GeoJSON    │    │ • Charts     │              │
│  │ • Anomaly    │    │ • Reports    │    │ • Reports    │              │
│  │ • Metrics    │    │ • Stats      │    │ • Actions    │              │
│  └──────────────┘    └──────────────┘    └──────────────┘              │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 📊 Sector-Specific Metrics

### 1. Education Sector (School Planning)
**Metric: `School_Dropout_Risk_Index`**

| Component | Source | Logic |
|-----------|--------|-------|
| Children Enrolled | `age_0_5 + age_5_17` | Birth to school-age registrations |
| Biometric Verified | `bio_age_5_17` | Active verification (attendance proxy) |
| Migration Factor | `demo_age_5_17` | Address changes indicating movement |

**Use Case:** Identify "Ghost Children" zones where enrollment exists but biometric activity is absent.

### 2. Civil Supplies & Ration (PDS)
**Metric: `Migrant_Hunger_Score`**

| Component | Source | Logic |
|-----------|--------|-------|
| Adult Migration | `demo_age_17_` | Influx of working-age population |
| Mass Movement | `Mass_Migration_Alert` | Sudden population spikes |
| Spike Detection | `Sudden_Spike_Anomaly` | Temporal anomalies |

**Use Case:** Predict real-time food grain demand in urban slums before migrants face hunger.

### 3. Rural Development (e-Gram/PMAY)
**Metric: `Village_Hollow_Out_Rate`**

| Component | Source | Logic |
|-----------|--------|-------|
| Address Changes | `demo_age_5_17 + demo_age_17_` | Out-migration indicator |
| New Residents | All enrollments | In-migration/births |
| Ghost Population | `Risk_Ghost_Population` | Only elderly remaining |

**Use Case:** Stop releasing funds for new infrastructure in emptying villages; redirect to elderly care.

### 4. Election Commission
**Metric: `Electoral_Discrepancy_Index`**

| Component | Source | Logic |
|-----------|--------|-------|
| Adult Enrollments | `age_18_greater` | New voting-age citizens |
| Spatial Anomaly | `Risk_Influx` | Unusual concentration |
| Temporal Spike | `Sudden_Spike_Anomaly` | Suspicious timing |

**Use Case:** Pre-verification layer for ERO Net - flag areas for voter ID verification.

### 5. Labor & Employment (e-Shram)
**Metric: `Skill_Gap_Migration_Flow`**

| Component | Source | Logic |
|-----------|--------|-------|
| Labor Activity | `bio_age_17_` | Working population biometrics |
| Labor Migration | `demo_age_17_` | Movement patterns |
| Mass Movement | `Mass_Migration_Alert` | Large-scale migrations |

**Use Case:** Trigger skill training programs and labor rights funds at destination states.

---

## 🔗 Interoperability with Government Stacks

### Integration with SIR (Social Registry Information)

**Purpose:** Cross-validate household claims in Social Registry using Aadhaar biometric patterns.

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   SIR Claims    │────▶│ Pulse of Bharat │────▶│   Audit Alert   │
│ "5 members in   │     │ Biometric Check │     │ "Only 2 active  │
│  household"     │     │                 │     │  biometrics"    │
└─────────────────┘     └─────────────────┘     └─────────────────┘
```

**Workflow:**
1. SIR reports a household with 5 claimed beneficiaries
2. Pulse of Bharat checks biometric activity for that address/pincode
3. If only 2 unique biometric patterns are active → Flag for audit
4. Prevents "Ghost Beneficiary" fraud in welfare schemes

**API Endpoint:**
```
GET /api/sir-validation/{household_id}
Response: {
  "claimed_members": 5,
  "active_biometrics": 2,
  "discrepancy": true,
  "recommended_action": "Physical Verification Required"
}
```

### Integration with Election Commission (ERO Net)

**Purpose:** Act as a pre-verification layer for Electoral Registration Officer network.

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│  New Aadhaar    │────▶│   Anomaly       │────▶│   ERO Net       │
│  Enrollments    │     │   Detection     │     │   Alert         │
│  (Border Dist)  │     │                 │     │                 │
└─────────────────┘     └─────────────────┘     └─────────────────┘
```

**Workflow:**
1. Monitor new adult Aadhaar enrollments in sensitive districts
2. If enrollment spikes > 300% of rolling average → Flag as `Electoral_Discrepancy`
3. Automatically notify ERO Net for Voter ID verification
4. Prevents mass enrollment fraud before elections

**Alert Triggers:**
- Sudden adult enrollment spike in border districts
- High `Electoral_Discrepancy_Index` (>70)
- Mismatch: Many new Aadhaars but few voter registrations

**API Endpoint:**
```
GET /api/ero-alerts/{district_code}
Response: {
  "district": "XYZ Border District",
  "new_adult_aadhaars": 50000,
  "expected_new_voters": 45000,
  "actual_new_voters": 500,
  "discrepancy_ratio": 100x,
  "alert_level": "CRITICAL",
  "recommended_action": "Deploy Verification Team"
}
```

### Integration with e-Gram Swaraj

**Purpose:** Help Panchayats make data-driven budget decisions using population dynamics.

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│  Village        │────▶│   Budget        │────▶│   Panchayat     │
│  Hollow-Out     │     │   Recommender   │     │   Dashboard     │
│  Detection      │     │                 │     │                 │
└─────────────────┘     └─────────────────┘     └─────────────────┘
```

**Workflow:**
1. Detect villages with high `Village_Hollow_Out_Rate`
2. Analyze demographic composition (youth vs elderly)
3. Generate budget reallocation recommendations
4. Sync with e-Gram Swaraj for Panchayat planning

**Budget Logic:**
| Population Change | Sports Budget | Healthcare Budget | School Budget |
|-------------------|---------------|-------------------|---------------|
| Youth -20% | -30% | +20% | -15% |
| Elderly +30% | -40% | +50% | -25% |
| Stable | No change | No change | No change |

**API Endpoint:**
```
GET /api/egram-budget/{panchayat_code}
Response: {
  "panchayat": "Village ABC",
  "hollow_out_rate": 65.3,
  "youth_decline_pct": -22,
  "elderly_increase_pct": +35,
  "budget_recommendations": {
    "sports_infrastructure": "REDUCE by 30%",
    "primary_healthcare": "INCREASE by 50%",
    "school_infrastructure": "REDUCE by 20%",
    "elderly_care_center": "NEW ALLOCATION"
  }
}
```

---

## 🚀 Quick Start Guide

### Prerequisites
- Python 3.10+
- Node.js 18+
- pip packages: pandas, numpy, scikit-learn, fastapi, uvicorn

### Installation

```bash
# 1. Clone/navigate to project
cd uidai_hackathon

# 2. Install Python dependencies
pip install pandas numpy scikit-learn fastapi uvicorn matplotlib seaborn

# 3. Run data processing pipeline
python phase1_data_engineering.py
python phase2_temporal_anomaly.py
python governance_metrics.py

# 4. Start API server
cd backend
python main.py
# API available at http://localhost:8000

# 5. Start React frontend
cd frontend
npm install
npm start
# Dashboard at http://localhost:3000
```

---

## 📁 Project Structure

```
uidai_hackathon/
├── 📊 Data Processing
│   ├── phase1_data_engineering.py    # Spatial neighbor analysis
│   ├── phase2_temporal_anomaly.py    # Temporal spike detection
│   └── governance_metrics.py         # Multi-sector metrics
│
├── 🖥️ Backend (FastAPI)
│   └── backend/
│       └── main.py                   # REST API endpoints
│
├── 🌐 Frontend (React)
│   └── frontend/
│       ├── src/App.js                # Main dashboard
│       └── src/index.css             # Dark theme styling
│
├── 📈 Infographics
│   ├── generate_infographics.py      # Presentation visuals
│   └── infographics/                 # Output PNG files
│
├── 📄 Data Files
│   ├── chunked_data/                 # Large CSVs split for GitHub (< 100MB each)
│   │   ├── processed_aadhaar_risk_data_chunk_*.csv
│   │   ├── final_aadhaar_risk_dashboard_data_chunk_*.csv
│   │   └── governance_intelligence_master_chunk_*.csv
│   ├── csv_utils.py                  # Utility to load/save chunked CSVs
│   ├── governance_pincode_summary.csv
│   └── high_risk_pincodes.csv
│
└── 📖 Documentation
    └── README.md                     # This file
```

---

## 🔌 API Reference

### Base URL: `http://localhost:8000`

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/metrics/all` | GET | All pincode metrics for map |
| `/api/metrics/sector/{sector}` | GET | Sector-filtered data |
| `/api/metrics/pincode/{pincode}` | GET | Detailed pincode analysis |
| `/api/anomalies/top-rank` | GET | Top 20 high-risk pincodes |
| `/api/report/{pincode}` | GET | Generate official report |
| `/api/stats/overview` | GET | Dashboard statistics |
| `/api/stats/by-state` | GET | State-wise aggregation |
| `/api/map/geojson` | GET | GeoJSON for map rendering |

---

## 🎯 Key Innovations

1. **Shapefile-Free Spatial Analysis**: Uses KNN with BallTree (haversine distance) to find geographic neighbors without requiring map shapefiles.

2. **Dual Anomaly Detection**: Combines spatial (neighbor comparison) and temporal (rolling average spikes) anomaly detection.

3. **Multi-Sector Intelligence**: Single platform serves 5 government ministries with tailored metrics.

4. **Production Architecture**: FastAPI + React stack is scalable and enterprise-ready.

5. **Actionable Outputs**: Automated report generation with specific recommended actions.

---

## 👥 Team

**Pulse of Bharat** - UIDAI Hackathon 2026

---

## 📜 License

This project is developed for the UIDAI Hackathon. All data used is synthetic/anonymized.
