import os
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, IsolationForest
from sklearn.model_selection import train_test_split
from app.features import FeatureExtractor

MODEL_DIR = os.path.join(os.path.dirname(__file__), 'saved_models')
if not os.path.exists(MODEL_DIR):
    os.makedirs(MODEL_DIR)

class MLEngine:
    def __init__(self):
        self.rf_model = None
        self.iso_model = None
        self.rf_path = os.path.join(MODEL_DIR, 'rf_model.pkl')
        self.iso_path = os.path.join(MODEL_DIR, 'iso_model.pkl')
        self.load_models()

    def load_models(self):
        if os.path.exists(self.rf_path):
            self.rf_model = joblib.load(self.rf_path)
        if os.path.exists(self.iso_path):
            self.iso_model = joblib.load(self.iso_path)

    def train_models(self):
        """
        Generates synthetic training data and trains models.
        """
        print("Generating synthetic training data...")
        # Normal Traffic
        # - Low request count (10-100 per min)
        # - Low payload variance
        # - High unique endpoints (browsing around)
        normal_data = []
        for _ in range(1000):
            normal_data.append([
                np.random.randint(10, 100),       # request_count
                np.random.normal(500, 200),       # avg_payload_size
                np.random.normal(1000, 500),      # payload_variance
                np.random.randint(3, 10),         # unique_endpoints
                np.random.randint(1, 4)           # method_count
            ])
        
        # DDoS Attack Traffic
        # - High request count (500-5000 per min)
        # - Low unique endpoints (spamming one URL)
        # - Variance can be low (same packet repeated)
        attack_data = []
        for _ in range(500):
            attack_data.append([
                np.random.randint(500, 5000),     # request_count
                np.random.normal(200, 50),        # avg_payload_size
                np.random.normal(100, 50),        # payload_variance
                np.random.randint(1, 2),          # unique_endpoints
                np.random.randint(1, 2)           # method_count (usually just GET or POST)
            ])
            
        X = np.array(normal_data + attack_data)
        # 0 = Normal, 1 = Attack
        y = np.array([0] * 1000 + [1] * 500)
        
        # Ensure no negative values
        X = np.maximum(X, 0)

        print("Training RandomForest Classifier...")
        self.rf_model = RandomForestClassifier(n_estimators=100)
        self.rf_model.fit(X, y)
        joblib.dump(self.rf_model, self.rf_path)
        
        print("Training IsolationForest (Anomaly Detection)...")
        # Contamination is approx ratio of outliers
        self.iso_model = IsolationForest(contamination=0.3) 
        self.iso_model.fit(X)
        joblib.dump(self.iso_model, self.iso_path)
        
        print("Models trained and saved.")

    def predict(self, features_dict):
        """
        Predicts attack probability given a dictionary of features.
        """
        if not self.rf_model:
            print("Models not found, training new ones...")
            self.train_models()
            
        features = np.array([[
            features_dict['request_count'],
            features_dict['avg_payload_size'],
            features_dict['payload_variance'],
            features_dict['unique_endpoints'],
            features_dict['method_count']
        ]])
        
        # 1. Classification (DDoS or Normal)
        prob_attack = self.rf_model.predict_proba(features)[0][1] # Probability of class 1 (Attack)
        
        # 2. Anomaly Detection
        # IsolationForest returns -1 for anomaly, 1 for normal
        anomaly_score = self.iso_model.decision_function(features)[0] 
        is_anomaly = self.iso_model.predict(features)[0] == -1
        
        return {
            'attack_probability': prob_attack,
            'is_ddos': prob_attack > 0.7,
            'anomaly_score': anomaly_score,
            'is_anomaly': is_anomaly
        }

ml_engine = MLEngine()
