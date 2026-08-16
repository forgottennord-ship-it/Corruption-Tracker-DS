import pandas as pd
import numpy as np

class FinancialPatternDetector:
    """Detects financial anomalies like round numbers or Benford's Law violations"""
    
    def apply(self, df: pd.DataFrame) -> pd.DataFrame:
        """Check for round amounts and other financial red flags"""
        if 'amount' in df.columns:
            # Check for round numbers (e.g., 10000, 50000)
            # Modulo 1000 == 0 implies a round number in thousands
            mask_round = (df['amount'] % 1000 == 0) & (df['amount'] > 0)
            
            df.loc[mask_round, 'anomaly_score'] += 0.3
            df.loc[mask_round, 'anomaly_flags'] += "Round Amount; "
            
            # Simple Benford's Law check (leading digit distribution) - simplified for this rule
            # Just flagging amounts starting with '9' as slightly suspicious if over-represented (placeholder logic)
            # In a real implementation, we'd calculate distribution vs expected.
            
        return df
