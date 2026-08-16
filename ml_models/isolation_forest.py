import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from .base_model import BaseAnomalyModel

class IsolationForestAnomalyDetector(BaseAnomalyModel):
    def __init__(self, contamination=0.1, random_state=42):
        self.model = IsolationForest(contamination=contamination, random_state=random_state)
        self.scaler = StandardScaler()
        self.features = None

    def _prepare_features(self, df: pd.DataFrame) -> pd.DataFrame:
        # Select numerical features for ML
        numerical_features = df.select_dtypes(include=['number']).columns.tolist()
        # We can also include some encoded categorical features if needed, but for now, let's use numerical.
        self.features = numerical_features
        return df[numerical_features]

    def fit(self, df: pd.DataFrame):
        X = self._prepare_features(df)
        X_scaled = self.scaler.fit_transform(X)
        self.model.fit(X_scaled)

    def predict(self, df: pd.DataFrame) -> pd.Series:
        X = self._prepare_features(df)
        X_scaled = self.scaler.transform(X)
        predictions = self.model.predict(X_scaled)
        # Convert to 0 (normal) and 1 (anomaly)
        return pd.Series([1 if x == -1 else 0 for x in predictions], index=df.index)

    def predict_proba(self, df: pd.DataFrame) -> pd.Series:
        # Isolation Forest doesn't give probabilities, so we use decision function and convert to probability-like score.
        X = self._prepare_features(df)
        X_scaled = self.scaler.transform(X)
        decision_scores = self.model.decision_function(X_scaled)
        # Convert to probability-like score (the more negative, the more anomalous)
        # We can use min-max scaling to [0,1] but note that the score is negative for anomalies.
        # Alternatively, we can use the following heuristic: 
        # prob = 1 / (1 + exp(-decision_scores)) but note that the decision_scores are already in [-0.5, 0.5] roughly.
        # Let's just use the decision_scores and invert the sign so that higher is more anomalous.
        proba_scores = -decision_scores
        # Normalize to [0,1]
        proba_scores = (proba_scores - proba_scores.min()) / (proba_scores.max() - proba_scores.min())
        return pd.Series(proba_scores, index=df.index)