from abc import ABC, abstractmethod
from typing import Dict, Any
import pandas as pd

class IAnalyzer(ABC):
    @abstractmethod
    def analyze_trends(self, df, context: Dict[str, Any]) -> str:
        pass
    
    @abstractmethod
    def generate_narrative(self, anomalies_df, summary_stats: Dict) -> str:
        pass
    
    @abstractmethod
    def suggest_investigations(self, df, top_anomalies: pd.DataFrame) -> list:
        pass