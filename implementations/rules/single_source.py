import pandas as pd

class SingleSourceDetector:
    """Detects potential single-source tendering risks"""
    
    def apply(self, df: pd.DataFrame) -> pd.DataFrame:
        """Flag contracts that appear to be direct awards without competition"""
        if 'procurement_method' in df.columns:
            # Flag 'Direct Award', 'Single Tender', etc.
            mask = df['procurement_method'].str.contains('Direct|Single|Negotiated', case=False, na=False)
            
            # Add to anomaly score (e.g., +0.5 for direct award)
            df.loc[mask, 'anomaly_score'] += 0.5
            
            # Add flag description
            df.loc[mask, 'anomaly_flags'] += "Single Source; "
            
        return df
