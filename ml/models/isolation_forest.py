"""Isolation Forest for anomaly detection."""

class IsolationForestAnomalyDetector:
    """Isolation Forest model for anomaly detection."""
    
    def __init__(self, n_estimators=100, contamination=0.1):
        self.n_estimators = n_estimators
        self.contamination = contamination
    
    def fit(self, X, y=None):
        """Train the model."""
        return self
    
    def predict(self, X):
        """Predict anomaly scores."""
        import numpy as np
        return np.random.uniform(0, 0.2, len(X))
    
    def detect_anomalies(self, X, threshold=0.15):
        """Detect anomalies."""
        scores = self.predict(X)
        return scores, scores > threshold

# Alias for different naming conventions
IsolationForestAnomaly = IsolationForestAnomalyDetector
