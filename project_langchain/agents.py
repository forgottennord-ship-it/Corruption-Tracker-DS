import pandas as pd
try:
    from langchain.agents import create_pandas_dataframe_agent
except ImportError:
    from langchain_experimental.agents import create_pandas_dataframe_agent

try:
    from langchain_core.tools import Tool
except ImportError:
    from langchain.tools import Tool

from langchain.agents.agent_types import AgentType
from langchain.schema import SystemMessage

class CorruptionAnalysisAgent:
    def __init__(self, llm, df):
        self.llm = llm
        self.df = df
        self.agent = create_pandas_dataframe_agent(
            llm,
            df,
            agent_type=AgentType.OPENAI_FUNCTIONS,
            verbose=True,
            handle_parsing_errors=True
        )
    
    def analyze_spending_patterns(self):
        """Use LLM to analyze spending patterns and identify risks"""
        prompt = f"""
        Analyze this public spending data for potential corruption risks:
        - Identify unusual spending patterns
        - Flag potential conflicts of interest
        - Highlight statistical outliers
        - Suggest areas for investigation
        
        Data overview:
        {self.df.describe()}
        
        Focus on UK public procurement best practices and common corruption indicators.
        """
        
        return self.agent.run(prompt)
    
    def generate_risk_report(self, anomalies_df):
        """Generate a narrative risk report"""
        prompt = f"""
        Generate a corruption risk assessment report based on these anomalies:
        
        Anomalies detected: {len(anomalies_df)}
        Total contracts: {len(self.df)}
        High-risk contracts: {len(anomalies_df[anomalies_df['risk_level'] == 'high'])}
        
        Key anomalies to highlight:
        {anomalies_df[['supplier', 'amount', 'anomaly_flags']].head(10).to_string()}
        
        Write a concise report for auditors and investigators.
        """
        
        return self.agent.run(prompt)