import pandas as pd
import streamlit as st

class DataProcessor:
    """Handles data loading and preprocessing"""
    
    def load_data(self, file_path_or_buffer) -> pd.DataFrame:
        """Load data from CSV and perform basic cleaning"""
        try:
            df = pd.read_csv(file_path_or_buffer)
            
            # Normalize column names
            df.columns = df.columns.str.lower().str.replace(' ', '_')
            
            # Ensure required columns exist (or map them)
            required_cols = ['amount', 'supplier', 'date']
            for col in required_cols:
                if col not in df.columns:
                    # Try to find a close match or create empty
                    # This is a basic fallback
                    st.warning(f"Column '{col}' not found. Some features may not work.")
            
            # Ensure amount is numeric
            if 'amount' in df.columns:
                df['amount'] = pd.to_numeric(df['amount'], errors='coerce').fillna(0)
                
            return df
        except Exception as e:
            st.error(f"Error loading data: {str(e)}")
            return pd.DataFrame()
