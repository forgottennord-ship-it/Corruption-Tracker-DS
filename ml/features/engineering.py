# ml/features/engineering.py

import pandas as pd
import numpy as np
from typing import List, Optional

class FeatureEngineer:
    """Feature engineering for corruption/anomaly detection in public spending"""
    
    def __init__(self):
        self.numeric_columns: List[str] = []
        self.fitted = False
    
    def create_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create advanced features for ML models"""
        df = df.copy()
        
        # Get numeric columns
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        
        # === Statistical Features ===
        for col in numeric_cols:
            if df[col].std() > 0:
                # Z-score (how many std devs from mean)
                df[f'{col}_zscore'] = (df[col] - df[col].mean()) / df[col].std()
                
                # Percentile rank
                df[f'{col}_percentile'] = df[col].rank(pct=True)
        
        # === Amount-based features (if 'amount' column exists) ===
        amount_cols = [c for c in df.columns if 'amount' in c.lower() or 'value' in c.lower()]
        
        for col in amount_cols:
            if col in df.columns and df[col].dtype in [np.float64, np.int64]:
                # Log transform for skewed monetary data
                df[f'{col}_log'] = np.log1p(df[col].clip(lower=0))
                
                # Is round number (potential red flag)
                df[f'{col}_is_round'] = (df[col] % 1000 == 0).astype(int)
                
                # Just below threshold (e.g., just under £10k)
                df[f'{col}_near_threshold'] = (
                    (df[col] >= 9000) & (df[col] < 10000)
                ).astype(int)
        
        # === Date-based features (if date columns exist) ===
        date_cols = df.select_dtypes(include=['datetime64']).columns.tolist()
        
        for col in date_cols:
            df[f'{col}_month'] = df[col].dt.month
            df[f'{col}_quarter'] = df[col].dt.quarter
            df[f'{col}_year'] = df[col].dt.year
            df[f'{col}_dayofweek'] = df[col].dt.dayofweek
            df[f'{col}_is_weekend'] = (df[col].dt.dayofweek >= 5).astype(int)
            df[f'{col}_is_month_end'] = df[col].dt.is_month_end.astype(int)
        
        # === Categorical encoding (if needed) ===
        # Get only the numeric features for ML models
        feature_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        
        # Fill NaN values
        df[feature_cols] = df[feature_cols].fillna(0)
        
        self.fitted = True
        return df
    
    def get_feature_names(self, df: pd.DataFrame) -> List[str]:
        """Return list of feature column names"""
        return df.select_dtypes(include=[np.number]).columns.tolist()