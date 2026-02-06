import pandas as pd
from datetime import datetime, timedelta
from app.models import TrafficLog
from app import db
import numpy as np

class FeatureExtractor:
    def __init__(self):
        pass

    def extract_features(self, ip_address, window_seconds=60):
        """
        Extracts features for a specific IP based on traffic in the last `window_seconds`.
        Features:
        - request_count: Total requests in window
        - avg_payload_size: Average payload size
        - payload_variance: Variance of payload size
        - unique_endpoints: Count of unique endpoints accessed
        - error_rate: (Simulated) ratio of error codes if we had them, using method variance for now
        """
        since_time = datetime.utcnow() - timedelta(seconds=window_seconds)
        
        # Query logs from DB
        logs = TrafficLog.query.filter(
            TrafficLog.ip_address == ip_address, 
            TrafficLog.timestamp >= since_time
        ).all()
        
        if not logs:
            return None

        df = pd.DataFrame([{
            'timestamp': l.timestamp,
            'endpoint': l.endpoint,
            'method': l.method,
            'payload_size': l.payload_size
        } for l in logs])
        
        features = {
            'request_count': len(df),
            'avg_payload_size': df['payload_size'].mean(),
            'payload_variance': df['payload_size'].var() if len(df) > 1 else 0,
            'unique_endpoints': df['endpoint'].nunique(),
            'method_count': df['method'].nunique()
        }
        
        # Fill NaNs
        for k, v in features.items():
            if pd.isna(v):
                features[k] = 0.0
                
        return features

    def extract_features_batch(self, window_seconds=60):
        """
        Extract features for ALL active IPs in the window. 
        Useful for background training data generation.
        """
        since_time = datetime.utcnow() - timedelta(seconds=window_seconds)
        logs = TrafficLog.query.filter(TrafficLog.timestamp >= since_time).all()
        
        if not logs:
            return pd.DataFrame()
            
        data = [{
            'ip_address': l.ip_address,
            'endpoint': l.endpoint,
            'method': l.method,
            'payload_size': l.payload_size
        } for l in logs]
        
        df = pd.DataFrame(data)
        
        # Group by IP and aggregate
        features_df = df.groupby('ip_address').agg({
            'payload_size': ['count', 'mean', 'var'],
            'endpoint': 'nunique',
            'method': 'nunique'
        })
        
        # Flatten columns
        features_df.columns = ['request_count', 'avg_payload_size', 'payload_variance', 'unique_endpoints', 'method_count']
        features_df = features_df.fillna(0)
        
        return features_df
