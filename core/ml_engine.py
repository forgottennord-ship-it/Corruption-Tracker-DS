import pandas as pd
import numpy as np
from typing import Dict, Any, List
from interfaces.iml_engine import IMLEngine
from ml.models.isolation_forest import IsolationForestAnomalyDetector
from ml.models.xgboost_anomaly import XGBoostAnomalyDetector
from ml.models.autoencoder import AutoencoderAnomalyDetector
from ml.features.engineering import FeatureEngineer

class MLEngine(IMLEngine):
    """Machine Learning engine for advanced anomaly detection"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.feature_engineer = FeatureEngineer()
        self.models = {
            'isolation_forest': IsolationForestAnomalyDetector(),
            'xgboost': XGBoostAnomalyDetector(),
            'autoencoder': AutoencoderAnomalyDetector()
        }
        self.trained_models = {}
    
    def engineer_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create advanced features for ML models"""
        return self.feature_engineer.create_features(df)
    
    def train_models(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Train all ML models on the data"""
        # Engineer features
        features_df = self.engineer_features(df)
        
        # Train each model
        for name, model in self.models.items():
            self.trained_models[name] = model.train(features_df)
        
        return self.trained_models
    
    def predict_anomalies(self, df: pd.DataFrame) -> pd.DataFrame:
        """Predict anomalies using ensemble of ML models"""
        features_df = self.engineer_features(df)
        
        predictions = {}
        for name, model in self.trained_models.items():
            predictions[name] = model.predict(features_df)
        
        # Ensemble predictions
        df_with_predictions = self._ensemble_predictions(df, predictions)
        return df_with_predictions
    
    def _ensemble_predictions(self, df: pd.DataFrame, predictions: Dict) -> pd.DataFrame:
        """Combine predictions from multiple models"""
        df_result = df.copy()
        
        # Average predictions (you can use more sophisticated ensemble methods)
        ensemble_scores = np.mean(list(predictions.values()), axis=0)
        df_result['ml_anomaly_score'] = ensemble_scores
        df_result['ml_risk_level'] = np.where(
            ensemble_scores > 0.7, 'high',
            np.where(ensemble_scores > 0.3, 'medium', 'low')
        )
        
        return df_result