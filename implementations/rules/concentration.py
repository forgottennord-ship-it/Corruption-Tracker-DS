import pandas as pd

class ConcentrationDetector:
    """Detects supplier concentration risks"""
    
    def apply(self, df: pd.DataFrame) -> pd.DataFrame:
        """Flag suppliers that receive a disproportionate share of spend"""
        if 'supplier' in df.columns and 'amount' in df.columns:
            total_spend = df['amount'].sum()
            supplier_spend = df.groupby('supplier')['amount'].transform('sum')
            
            # Calculate share
            df['supplier_share'] = supplier_spend / total_spend
            
            # Flag if a single supplier has > 20% of total spend (example threshold)
            mask_concentration = df['supplier_share'] > 0.20
            
            df.loc[mask_concentration, 'anomaly_score'] += 0.4
            df.loc[mask_concentration, 'anomaly_flags'] += "High Concentration; "
            
        return df
