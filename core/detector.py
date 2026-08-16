import pandas as pd
from typing import List, Dict, Any

class AnomalyDetectionEngine:
    """Core engine for orchestrating anomaly detection rules"""
    
    def __init__(self, rules: List[Any], config: Dict[str, Any]):
        self.rules = rules
        self.config = config
        
    def detect_anomalies(self, df: pd.DataFrame) -> pd.DataFrame:
        """Apply all registered detection rules to the dataframe"""
        # Create a copy to avoid modifying the original
        df_analyzed = df.copy()
        
        # Initialize scoring columns if they don't exist
        if 'anomaly_score' not in df_analyzed.columns:
            df_analyzed['anomaly_score'] = 0.0
        if 'anomaly_flags' not in df_analyzed.columns:
            df_analyzed['anomaly_flags'] = ""
        if 'risk_level' not in df_analyzed.columns:
            df_analyzed['risk_level'] = "low"
            
        # Apply each rule
        for rule in self.rules:
            df_analyzed = rule.apply(df_analyzed)
            
        # Calculate final risk levels
        self._calculate_risk_levels(df_analyzed)
        
        return df_analyzed
        
    def _calculate_risk_levels(self, df: pd.DataFrame):
        """Determine risk level based on cumulative anomaly score"""
        threshold = self.config.get('config', {}).get('risk_threshold', 1.0)
        
        # Simple logic: High risk if score > threshold * 3, Medium if > threshold
        df['risk_level'] = df['anomaly_score'].apply(
            lambda x: "high" if x >= threshold * 3 
            else "medium" if x >= threshold 
            else "low"
        )
