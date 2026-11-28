"""ML inference with robust artifact discovery and explicit availability status."""
from pathlib import Path
import joblib
BASE_DIR=Path(__file__).resolve().parent
MODEL_CANDIDATES=[BASE_DIR/'model'/'fraud_model.pkl',BASE_DIR/'models'/'fraud_model.pkl',BASE_DIR.parent/'models'/'fraud_detection_model.pkl']
VEC_CANDIDATES=[BASE_DIR/'model'/'vectorizer.pkl',BASE_DIR/'models'/'vectorizer.pkl',BASE_DIR.parent/'models'/'tfidf_vectorizer.pkl']
_model=None; _vectorizer=None; _loaded_paths=None

def load_artifacts():
    global _model,_vectorizer,_loaded_paths
    if _model is not None and _vectorizer is not None: return _model,_vectorizer
    model_path=next((p for p in MODEL_CANDIDATES if p.exists()),None); vec_path=next((p for p in VEC_CANDIDATES if p.exists()),None)
    if not model_path or not vec_path: return None,None
    try:
        _model=joblib.load(model_path); _vectorizer=joblib.load(vec_path); _loaded_paths=(str(model_path),str(vec_path)); return _model,_vectorizer
    except Exception as e:
        print(f'Warning: failed to load ML artifacts: {e}'); return None,None

def predict_fraud(text:str)->dict:
    model,vectorizer=load_artifacts()
    if model is None or vectorizer is None:
        return {'fraud_probability':0.0,'prediction':'UNABLE TO VERIFY','status':'UNAVAILABLE','details':'ML model artifacts are unavailable. Rule-based and web screening continue.'}
    clean=(text or '').strip()
    if not clean: return {'fraud_probability':0.0,'prediction':'NOT FRAUDULENT','status':'LOADED','details':'Empty input provided.'}
    try:
        prob=float(model.predict_proba(vectorizer.transform([clean]))[0][1])*100
        return {'fraud_probability':round(prob,2),'prediction':'FRAUDULENT' if prob>=50 else 'NOT FRAUDULENT','status':'LOADED','details':f'Fraud-class model probability is {prob:.2f}%. This is an auxiliary model signal.'}
    except Exception as e:
        return {'fraud_probability':0.0,'prediction':'UNABLE TO VERIFY','status':'ERROR','details':f'ML inference error: {str(e)}'}
