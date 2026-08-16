import pandas as pd
import numpy as np

class AnomalyDetector:
    def __init__(self):
        self.single_source_keywords = [
            "direct award", "negotiated", "single source", "single-source",
            "without competition", "non-competitive"
        ]
        
        # Sample list of politically connected suppliers (in a real app, this would be external data)
        self.politically_connected_suppliers = [
            "party associated ltd", "minister relative co", "mp connections uk"
        ]
    
    def detect_anomalies(self, df):
        """
        Apply all anomaly detection rules to the dataframe
        """
        df_analyzed = df.copy()
        
        # Initialize anomaly tracking
        df_analyzed['anomaly_score'] = 0
        df_analyzed['anomaly_flags'] = ""
        df_analyzed['risk_level'] = "low"
        
        # Apply individual detection rules
        df_analyzed = self._detect_single_source(df_analyzed)
        df_analyzed = self._detect_high_value(df_analyzed)
        df_analyzed = self._detect_spend_concentration(df_analyzed)
        df_analyzed = self._detect_politically_connected(df_analyzed)
        
        # Calculate overall risk level
        df_analyzed['risk_level'] = df_analyzed['anomaly_score'].apply(
            lambda x: "high" if x >= 3 else "medium" if x >= 2 else "low"
        )
        
        return df_analyzed
    
    def _detect_single_source(self, df):
        """Rule 1: Single-source/non-competitive contracts"""
        mask = df['procurement_method'].str.contains(
            '|'.join(self.single_source_keywords), case=False, na=False
        )
        df.loc[mask, 'anomaly_score'] += 1
        df.loc[mask, 'anomaly_flags'] += "Single-source contract; "
        return df
    
    def _detect_high_value(self, df):
        """Rule 2: High-value contracts (top 5%)"""
        if 'contract_value' in df.columns:
            high_value_threshold = df['contract_value'].quantile(0.95)
            mask = df['contract_value'] > high_value_threshold
            df.loc[mask, 'anomaly_score'] += 1
            df.loc[mask, 'anomaly_flags'] += "High-value contract; "
        return df
    
    def _detect_spend_concentration(self, df):
        """Rule 3: Supplier receiving disproportionate funds"""
        if all(col in df.columns for col in ['supplier_name', 'contract_value', 'contracting_authority']):
            # Calculate supplier concentration within each authority
            authority_supplier_totals = df.groupby(['contracting_authority', 'supplier_name'])['contract_value'].sum().reset_index()
            authority_totals = df.groupby('contracting_authority')['contract_value'].sum().reset_index()
            
            # Merge to calculate percentage
            concentration_df = authority_supplier_totals.merge(
                authority_totals, on='contracting_authority', suffixes=('_supplier', '_authority')
            )
            concentration_df['percentage'] = (concentration_df['contract_value_supplier'] / concentration_df['contract_value_authority']) * 100
            
            # Flag suppliers with >30% of authority's spending
            high_concentration = concentration_df[concentration_df['percentage'] > 30]
            
            # Mark these in the original dataframe
            for _, row in high_concentration.iterrows():
                mask = (df['contracting_authority'] == row['contracting_authority']) & (df['supplier_name'] == row['supplier_name'])
                df.loc[mask, 'anomaly_score'] += 1
                df.loc[mask, 'anomaly_flags'] += "High spend concentration; "
        
        return df
    
    def _detect_politically_connected(self, df):
        """Rule 4: Politically connected suppliers"""
        for connected_supplier in self.politically_connected_suppliers:
            mask = df['supplier_name'].str.contains(connected_supplier, case=False, na=False)
            df.loc[mask, 'anomaly_score'] += 1
            df.loc[mask, 'anomaly_flags'] += "Politically connected supplier; "
        return df
    
    def get_anomaly_summary(self, df):
        """Generate summary statistics for anomalies"""
        total_contracts = len(df)
        flagged_contracts = len(df[df['anomaly_score'] > 0])
        high_risk_contracts = len(df[df['risk_level'] == 'high'])
        
        if 'contract_value' in df.columns:
            total_value = df['contract_value'].sum()
            flagged_value = df[df['anomaly_score'] > 0]['contract_value'].sum()
        else:
            total_value = 0
            flagged_value = 0
        
        return {
            'total_contracts': total_contracts,
            'flagged_contracts': flagged_contracts,
            'high_risk_contracts': high_risk_contracts,
            'total_value': total_value,
            'flagged_value': flagged_value,
            'flagged_percentage': (flagged_contracts / total_contracts * 100) if total_contracts > 0 else 0
        }