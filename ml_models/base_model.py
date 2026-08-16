from abc import ABC, abstractmethod
import pandas as pd

class BaseAnomalyModel(ABC):
    @abstractmethod
    def fit(self, df: pd.DataFrame):
        pass

    @abstractmethod
    def predict(self, df: pd.DataFrame) -> pd.Series:
        pass

    @abstractmethod
    def predict_proba(self, df: pd.DataFrame) -> pd.Series:
        pass