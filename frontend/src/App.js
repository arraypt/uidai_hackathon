import React, { useState, useEffect, useCallback } from 'react';
import { MapContainer, TileLayer, CircleMarker, Popup, useMap } from 'react-leaflet';
import { LineChart, Line, BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts';
import axios from 'axios';
import 'leaflet/dist/leaflet.css';

const API_BASE = 'http://localhost:8000/api';

// Sector configuration
const SECTORS = [
  { id: 'education', label: 'Education', icon: '📚', color: '#4361ee', metric: 'School_Dropout_Risk_Index' },
  { id: 'hunger', label: 'Ration/Hunger', icon: '🍚', color: '#e67e22', metric: 'Migrant_Hunger_Score' },
  { id: 'rural', label: 'Rural Dev', icon: '🏘️', color: '#f1c40f', metric: 'Village_Hollow_Out_Rate' },
  { id: 'electoral', label: 'Electoral', icon: '🗳️', color: '#e74c3c', metric: 'Electoral_Discrepancy_Index' },
  { id: 'labor', label: 'Labor', icon: '👷', color: '#2ecc71', metric: 'Skill_Gap_Migration_Flow' },
];

// Get color based on risk score
const getRiskColor = (score) => {
  if (score >= 70) return '#e74c3c';
  if (score >= 50) return '#e67e22';
  if (score >= 30) return '#f1c40f';
  return '#2ecc71';
};

// Map controller to handle zoom/pan
function MapController({ selectedPincode, pincodes }) {
  const map = useMap();
  
  useEffect(() => {
    if (selectedPincode && pincodes.length > 0) {
      const pincode = pincodes.find(p => p.pincode === selectedPincode);
      if (pincode) {
        map.flyTo([pincode.latitude, pincode.longitude], 10, { duration: 1 });
      }
    }
  }, [selectedPincode, pincodes, map]);
  
  return null;
}

// Main App Component
function App() {
  const [activeSector, setActiveSector] = useState('all');
  const [pincodes, setPincodes] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [stats, setStats] = useState(null);
  const [selectedPincode, setSelectedPincode] = useState(null);
  const [pincodeDetails, setPincodeDetails] = useState(null);
  const [showReport, setShowReport] = useState(false);
  const [reportContent, setReportContent] = useState('');
  const [loading, setLoading] = useState(true);

  // Fetch initial data
  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        const [metricsRes, alertsRes, statsRes] = await Promise.all([
          axios.get(`${API_BASE}/metrics/all`),
          axios.get(`${API_BASE}/anomalies/top-rank?limit=20`),
          axios.get(`${API_BASE}/stats/overview`)
        ]);
        
        setPincodes(metricsRes.data.data || []);
        setAlerts(alertsRes.data.data || []);
        setStats(statsRes.data);
        setLoading(false);
      } catch (error) {
        console.error('Error fetching data:', error);
        setLoading(false);
      }
    };
    
    fetchData();
  }, []);

  // Fetch sector-specific data
  useEffect(() => {
    const fetchSectorData = async () => {
      if (activeSector === 'all') return;
      
      try {
        const res = await axios.get(`${API_BASE}/metrics/sector/${activeSector}?limit=1000`);
        // Update colors based on sector metric
      } catch (error) {
        console.error('Error fetching sector data:', error);
      }
    };
    
    fetchSectorData();
  }, [activeSector]);

  // Handle pincode selection
  const handlePincodeSelect = useCallback(async (pincode) => {
    setSelectedPincode(pincode);
    try {
      const res = await axios.get(`${API_BASE}/metrics/pincode/${pincode}`);
      setPincodeDetails(res.data);
    } catch (error) {
      console.error('Error fetching pincode details:', error);
    }
  }, []);

  // Generate report
  const generateReport = async (pincode) => {
    try {
      const res = await axios.get(`${API_BASE}/report/${pincode}`);
      setReportContent(res.data.summary);
      setShowReport(true);
    } catch (error) {
      console.error('Error generating report:', error);
    }
  };

  // Get metric value based on sector
  const getMetricValue = (pincode) => {
    if (activeSector === 'all') {
      return pincode.Governance_Risk_Score || 0;
    }
    const sector = SECTORS.find(s => s.id === activeSector);
    return sector ? (pincode[sector.metric] || 0) : 0;
  };

  if (loading) {
    return (
      <div className="loading">
        <div className="spinner"></div>
      </div>
    );
  }

  return (
    <div className="app-container">
      {/* Sidebar */}
      <aside className="sidebar">
        <div className="logo">
          <div className="logo-icon">🇮🇳</div>
          <div className="logo-text">
            <h1>Pulse of Bharat</h1>
            <span>Governance Intelligence</span>
          </div>
        </div>
        
        <nav className="nav-section">
          <h3>Sectors</h3>
          <div 
            className={`nav-item ${activeSector === 'all' ? 'active' : ''}`}
            onClick={() => setActiveSector('all')}
          >
            <span className="icon">🎯</span>
            <span className="label">All Sectors</span>
          </div>
          {SECTORS.map(sector => (
            <div 
              key={sector.id}
              className={`nav-item ${activeSector === sector.id ? 'active' : ''}`}
              onClick={() => setActiveSector(sector.id)}
            >
              <span className="icon">{sector.icon}</span>
              <span className="label">{sector.label}</span>
              {stats?.sector_summary?.[`${sector.id}_alerts`] > 0 && (
                <span className="badge">{stats.sector_summary[`${sector.id}_alerts`]}</span>
              )}
            </div>
          ))}
        </nav>
        
        <nav className="nav-section">
          <h3>Quick Actions</h3>
          <div className="nav-item" onClick={() => window.open('/docs', '_blank')}>
            <span className="icon">📡</span>
            <span className="label">API Docs</span>
          </div>
          <div className="nav-item">
            <span className="icon">📊</span>
            <span className="label">Export Data</span>
          </div>
        </nav>
      </aside>
      
      {/* Main Content */}
      <main className="main-content">
        {/* Header */}
        <header className="header">
          <h2 className="header-title">
            {activeSector === 'all' ? 'National Overview' : SECTORS.find(s => s.id === activeSector)?.label + ' Sector'}
          </h2>
          <div className="header-actions">
            <div className="header-stat">
              📍 {stats?.total_pincodes?.toLocaleString()} Pincodes
            </div>
            <div className="header-stat critical">
              🚨 {stats?.risk_distribution?.critical} Critical
            </div>
          </div>
        </header>
        
        {/* Stats Grid */}
        <div className="stats-grid">
          <div className="stat-card education">
            <h4>Education Alerts</h4>
            <div className="value">{stats?.sector_summary?.education_alerts || 0}</div>
            <div className="change">School dropout risk areas</div>
          </div>
          <div className="stat-card hunger">
            <h4>Hunger Risk</h4>
            <div className="value">{stats?.sector_summary?.hunger_alerts || 0}</div>
            <div className="change">Migrant hunger zones</div>
          </div>
          <div className="stat-card electoral">
            <h4>Electoral Flags</h4>
            <div className="value">{stats?.sector_summary?.electoral_alerts || 0}</div>
            <div className="change">Voter discrepancies</div>
          </div>
          <div className="stat-card labor">
            <h4>Labor Migration</h4>
            <div className="value">{stats?.sector_summary?.labor_alerts || 0}</div>
            <div className="change">High movement areas</div>
          </div>
        </div>
        
        {/* Map Section */}
        <div className="map-section">
          <div className="map-container">
            <MapContainer
              center={[22.5937, 78.9629]}
              zoom={5}
              style={{ height: '100%', width: '100%' }}
            >
              <TileLayer
                url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png"
                attribution='&copy; <a href="https://carto.com/">CARTO</a>'
              />
              <MapController selectedPincode={selectedPincode} pincodes={pincodes} />
              
              {pincodes.map((pincode) => {
                const riskValue = getMetricValue(pincode);
                const color = getRiskColor(riskValue);
                
                return (
                  <CircleMarker
                    key={pincode.pincode}
                    center={[pincode.latitude, pincode.longitude]}
                    radius={Math.max(4, riskValue / 10)}
                    pathOptions={{
                      color: color,
                      fillColor: color,
                      fillOpacity: 0.7,
                      weight: selectedPincode === pincode.pincode ? 3 : 1
                    }}
                    eventHandlers={{
                      click: () => handlePincodeSelect(pincode.pincode)
                    }}
                  >
                    <Popup>
                      <div style={{ color: '#333' }}>
                        <strong>{pincode.pincode}</strong><br />
                        {pincode.district}, {pincode.state}<br />
                        Risk Score: {riskValue.toFixed(1)}
                      </div>
                    </Popup>
                  </CircleMarker>
                );
              })}
            </MapContainer>
          </div>
          
          {/* Action Panel */}
          <div className="action-panel">
            <div className="panel-header">
              <h2>🚨 Red Flag Alerts</h2>
              <p>Top 20 high-risk pincodes requiring immediate attention</p>
            </div>
            
            <div className="risk-table">
              {alerts.map((alert, index) => (
                <div 
                  key={index}
                  className={`risk-row ${alert.severity_score >= 70 ? 'critical' : alert.severity_score >= 50 ? 'high' : 'medium'}`}
                  onClick={() => handlePincodeSelect(alert.pincode)}
                >
                  <div className="risk-row-header">
                    <span className="risk-pincode">{alert.pincode}</span>
                    <span className={`risk-score ${alert.severity_score >= 70 ? 'critical' : 'high'}`}>
                      {alert.severity_score}
                    </span>
                  </div>
                  <div className="risk-location">{alert.district}, {alert.state}</div>
                  <span className="risk-type">{alert.anomaly_type}</span>
                </div>
              ))}
            </div>
            
            {/* Details Panel */}
            {pincodeDetails && (
              <div className="details-panel">
                <h3 className="details-title">
                  Sector Analysis - {selectedPincode}
                </h3>
                <div className="sector-scores">
                  {SECTORS.map(sector => {
                    const value = pincodeDetails.summary?.[sector.metric] || 0;
                    return (
                      <div key={sector.id} className="sector-score">
                        <span className="sector-label">{sector.icon} {sector.label}</span>
                        <div className="sector-bar">
                          <div 
                            className={`sector-fill ${sector.id}`}
                            style={{ width: `${value}%` }}
                          />
                        </div>
                        <span className="sector-value">{value.toFixed(0)}%</span>
                      </div>
                    );
                  })}
                </div>
              </div>
            )}
            
            {/* Action Buttons */}
            <div className="action-buttons">
              <button 
                className="action-btn primary"
                onClick={() => selectedPincode && generateReport(selectedPincode)}
                disabled={!selectedPincode}
              >
                📄 Generate Report
              </button>
              <button className="action-btn danger" disabled={!selectedPincode}>
                🚨 Notify DM
              </button>
              <button className="action-btn secondary" disabled={!selectedPincode}>
                💰 Release Funds
              </button>
              <button className="action-btn secondary">
                📥 Export All
              </button>
            </div>
          </div>
        </div>
      </main>
      
      {/* Report Modal */}
      {showReport && (
        <div className="modal-overlay" onClick={() => setShowReport(false)}>
          <div className="modal-content" onClick={e => e.stopPropagation()}>
            <div className="modal-header">
              <h2>📋 Official Governance Report</h2>
              <button className="modal-close" onClick={() => setShowReport(false)}>×</button>
            </div>
            <pre className="report-content">{reportContent}</pre>
            <div className="action-buttons" style={{ marginTop: 20 }}>
              <button className="action-btn primary" onClick={() => navigator.clipboard.writeText(reportContent)}>
                📋 Copy Report
              </button>
              <button className="action-btn secondary" onClick={() => setShowReport(false)}>
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default App;
