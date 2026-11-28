import React, { useEffect, useState } from 'react';
import { BarChart3, Shield, Brain, Database, AlertTriangle, RefreshCw } from 'lucide-react';
import { getAnalytics } from '../api';

const riskColors = {
  'LOW RISK': 'analytics-low',
  'SUSPICIOUS': 'analytics-mid',
  'HIGH RISK': 'analytics-high',
  'INSUFFICIENT EVIDENCE': 'analytics-neutral'
};

function Metric({icon:Icon,title,value,caption}){
  return <div className="analytics-metric"><div className="analytics-metric-icon"><Icon size={19}/></div><div><span>{title}</span><strong>{value}</strong><small>{caption}</small></div></div>;
}

function Bars({data, type='risk'}){
  const entries=Object.entries(data||{}); const max=Math.max(1,...entries.map(([,v])=>v));
  return <div className="analytics-bars">{entries.length===0?<p className="analytics-empty">No data yet. Run a few analyses to populate this dashboard.</p>:entries.map(([label,value])=><div className="analytics-bar-row" key={label}><div className="analytics-bar-label"><span>{label}</span><strong>{value}</strong></div><div className="analytics-track"><div className={`analytics-fill ${type==='risk'?riskColors[label]||'analytics-blue':'analytics-blue'}`} style={{width:`${Math.max(4,(value/max)*100)}%`}}/></div></div>)}</div>;
}

export default function AnalyticsDashboard(){
 const [data,setData]=useState(null); const [loading,setLoading]=useState(true); const [error,setError]=useState('');
 const load=async()=>{setLoading(true);setError('');try{setData(await getAnalytics())}catch(e){setError(e.response?.data?.error||'Unable to load analytics.')}finally{setLoading(false)}};
 useEffect(()=>{load()},[]);
 if(loading)return <section className="workspace-page"><div className="analytics-loading"><RefreshCw className="spin" size={28}/><h2>Loading analytics</h2><p>Preparing your verification insights...</p></div></section>;
 if(error)return <section className="workspace-page"><div className="error-banner-card"><AlertTriangle size={20}/><div><strong>Analytics unavailable</strong><p>{error}</p></div><button className="btn-action-outline" onClick={load}>Retry</button></div></section>;
 const d=data||{};
 return <section className="workspace-page analytics-page">
   <div className="page-heading"><div><span className="eyebrow"><BarChart3 size={14}/> Your intelligence dashboard</span><h2>Verification Analytics</h2><p>Aggregated insights from your saved JobShield AI analyses. This dashboard does not replace individual verification results.</p></div><button className="btn-action-outline" onClick={load}><RefreshCw size={15}/> Refresh</button></div>
   <div className="analytics-metrics">
    <Metric icon={Database} title="Analyses" value={d.total_analyses||0} caption="Saved screenings"/>
    <Metric icon={Shield} title="Average risk" value={`${d.average_risk_score||0}/100`} caption="Across saved analyses"/>
    <Metric icon={Brain} title="Average ML signal" value={`${d.average_ml_probability||0}%`} caption="Fraud-class model signal"/>
    <Metric icon={Shield} title="Evidence confidence" value={`${d.average_evidence_confidence||0}%`} caption="Average evidence quality"/>
   </div>
   <div className="analytics-grid-two">
    <div className="card analytics-card"><div className="card-title"><Shield size={19} className="text-primary"/> Risk distribution</div><Bars data={d.risk_distribution} type="risk"/></div>
    <div className="card analytics-card"><div className="card-title"><Database size={19} className="text-primary"/> Input sources</div><Bars data={d.source_distribution} type="source"/></div>
   </div>
   <div className="card analytics-card"><div className="card-title"><AlertTriangle size={19} className="text-primary"/> Most common risk categories</div><Bars data={d.risk_factor_distribution} type="source"/></div>
   <div className="card analytics-card"><div className="card-title"><BarChart3 size={19} className="text-primary"/> Recent screening activity</div>
    {(d.recent||[]).length===0?<p className="analytics-empty">No analyses yet.</p>:<div className="analytics-table"><div className="analytics-table-head"><span>Date</span><span>Source</span><span>Risk</span><span>Score</span></div>{d.recent.map((r,i)=><div className="analytics-table-row" key={`${r.created_at}-${i}`}><span>{r.created_at?new Date(r.created_at+'Z').toLocaleString():''}</span><span>{r.source||'Other'}</span><span className={`analytics-risk-chip ${riskColors[r.risk_level]||'analytics-neutral'}`}>{r.risk_level}</span><strong>{r.risk_score}/100</strong></div>)}</div>}
   </div>
   <div className="analytics-note"><strong>Reviewer note:</strong> Aggregated charts are descriptive. They should not be used as proof that a particular organization or opportunity is fraudulent.</div>
 </section>;
}
