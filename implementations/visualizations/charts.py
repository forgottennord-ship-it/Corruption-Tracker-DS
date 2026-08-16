import pandas as pd
import streamlit as st
import altair as alt

class RiskChartVisualizer:
    """Visualizes risk distribution and trends"""
    
    def render(self, df: pd.DataFrame):
        """Render risk charts"""
        st.subheader("📊 Risk Analysis Charts")
        
        if 'risk_level' in df.columns:
            # Risk distribution bar chart
            risk_counts = df['risk_level'].value_counts().reset_index()
            risk_counts.columns = ['risk_level', 'count']
            
            chart = alt.Chart(risk_counts).mark_bar().encode(
                x='risk_level',
                y='count',
                color=alt.Color('risk_level', scale=alt.Scale(
                    domain=['low', 'medium', 'high'],
                    range=['green', 'orange', 'red']
                ))
            ).properties(title="Contracts by Risk Level")
            
            st.altair_chart(chart, use_container_width=True)
            
        if 'date' in df.columns and 'amount' in df.columns:
            # Time series of spending
            try:
                df['date'] = pd.to_datetime(df['date'])
                time_chart = alt.Chart(df).mark_line().encode(
                    x='date',
                    y='amount',
                    tooltip=['date', 'amount', 'supplier']
                ).properties(title="Spending Over Time")
                
                st.altair_chart(time_chart, use_container_width=True)
            except:
                pass
