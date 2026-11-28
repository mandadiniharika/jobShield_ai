import React from 'react';
import { Cpu, AlertCircle, CheckCircle, BarChart3, Database, ShieldCheck } from 'lucide-react';

export default function MLPanel({ ml = {} }) {
  const prob = typeof ml.fraud_probability === 'number' ? ml.fraud_probability : 0.0;
  const prediction = ml.prediction || 'UNABLE TO VERIFY';
  const unavailable = ml.status && ml.status !== 'LOADED';
  const isHighFraudProb = !unavailable && prob >= 50.0;

  return (
    <div className="card">
      <div className="card-title">
        <Cpu size={20} className="text-primary" />
        <span>Machine Learning Fraud-Content Analysis</span>
      </div>

      <div className="ml-card-body">
        {/* Top Metric Header */}
        <div className="ml-stat-header">
          <div>
            <span className="ml-stat-label">Model Classification Signal</span>
            <div className="ml-prob-number">
              <span className="prob-value">{unavailable ? '—' : `${prob.toFixed(2)}%`}</span>
              <span className="prob-unit">{unavailable ? 'ML signal unavailable; rule/web checks continue' : 'Fraud-Class Model Probability'}</span>
            </div>
          </div>

          <div className={`ml-prediction-badge ${isHighFraudProb ? 'pred-fraud' : 'pred-safe'}`}>
            <span>{unavailable ? 'MODEL UNAVAILABLE' : prediction}</span>
          </div>
        </div>

        {/* Visual Probability Bar */}
        <div className="ml-meter-bar-container">
          <div
            className="ml-meter-bar-fill"
            style={{
              width: `${unavailable ? 3 : Math.min(100, Math.max(3, prob))}%`,
              background: isHighFraudProb
                ? 'linear-gradient(90deg, #f59e0b 0%, #ef4444 100%)'
                : 'linear-gradient(90deg, #10b981 0%, #3b82f6 100%)'
            }}
          ></div>
        </div>

        {/* Technical Architecture Specs */}
        <div className="ml-specs-grid">
          <div className="ml-spec-item">
            <span className="spec-label">Model Architecture</span>
            <strong className="spec-val">Logistic Regression (Balanced)</strong>
          </div>
          <div className="ml-spec-item">
            <span className="spec-label">Feature Extraction</span>
            <strong className="spec-val">TF-IDF (50,000 N-Grams 1-2)</strong>
          </div>
          <div className="ml-spec-item">
            <span className="spec-label">Dataset Benchmark</span>
            <strong className="spec-val">12,000+ Labeled Job Postings</strong>
          </div>
          <div className="ml-spec-item">
            <span className="spec-label">Model Validation ROC-AUC</span>
            <strong className="spec-val text-success">97.73% (Accuracy: 98.29%)</strong>
          </div>
        </div>

        {/* Mandatory Model Probability Clarification Notice */}
        <div className="ml-disclaimer-box">
          <AlertCircle size={17} className="ml-disclaimer-icon" />
          <div className="ml-disclaimer-text">
            <strong>Mandatory Model Specification:</strong> This metric represents the statistical <em>Fraud-class model probability</em>. It is an auxiliary text-similarity signal reflecting vocabulary patterns found in fraudulent job circulars. It should never be described as a mathematical probability of a scam.
          </div>
        </div>
      </div>
    </div>
  );
}
