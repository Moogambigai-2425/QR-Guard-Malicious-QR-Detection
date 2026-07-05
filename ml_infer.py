import joblib
import pandas as pd
from features import extract_features

rf = joblib.load("rf_model.pkl")
scaler = joblib.load("scaler.pkl")

def predict_url(url):
    feats = extract_features(url)
    X = pd.DataFrame([feats])
    prob = rf.predict_proba(X)[0][1]
    return prob
